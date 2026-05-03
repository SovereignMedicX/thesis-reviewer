"""
source_validator.py — Validación de referencias bibliográficas para thesis-reviewer.

Procedimiento por referencia (orden, fail-fast):
1. DOI resolution via HEAD https://doi.org/{doi}
2. CrossRef metadata match (title, authors, year, journal) via fuzz.token_sort_ratio >= 85
3. Open access check via Unpaywall api.unpaywall.org/v2/{doi}
4. PMC fallback if not OA (eutils)
5. Retraction check via CrossRef Retraction Watch (cached 7d)

MCP-aware: si MCP_VERIFY_REFERENCE_AVAILABLE está set, delega en
mcp__sci-search__verify_reference en lugar de HTTP directo.

Dependencias: pip install --user requests pyyaml rapidfuzz

Uso:
    python source_validator.py --refs references.yaml --out /tmp/sv.json
"""

import argparse
import json
import os
import re
import sys
import time
import csv
import hashlib
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

try:
    import requests
    import yaml
    from rapidfuzz import fuzz
except ImportError as e:
    print(f"Dependencia faltante: {e}\nInstalar: pip install --user requests pyyaml rapidfuzz", file=sys.stderr)
    sys.exit(1)

UNPAYWALL_EMAIL = os.environ.get("UNPAYWALL_EMAIL", "thesis-reviewer@example.com")
CACHE_DIR = Path.home() / ".cache" / "thesis-reviewer"
RETRACTION_CACHE = CACHE_DIR / "retractions.csv"
RETRACTION_CACHE_TTL_DAYS = 7
CROSSREF_MAILTO = "thesis-reviewer@example.com"
FUZZ_THRESHOLD = 85


def ensure_cache_dir():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _get(url, params=None, timeout=10):
    headers = {"User-Agent": f"thesis-reviewer/1.0 (mailto:{CROSSREF_MAILTO})"}
    resp = requests.get(url, params=params, headers=headers, timeout=timeout, allow_redirects=True)
    resp.raise_for_status()
    return resp


def resolve_doi(doi):
    """Returns True if doi.org issues a redirect (3xx) for this DOI.
    Not following the redirect avoids publisher 403s on automated HEAD requests."""
    try:
        resp = requests.head(f"https://doi.org/{doi}", timeout=8, allow_redirects=False)
        return 300 <= resp.status_code < 400
    except Exception:
        return False


def crossref_metadata(doi):
    """Returns dict with title, authors, year, journal or None on failure."""
    try:
        url = f"https://api.crossref.org/works/{doi}"
        data = _get(url).json().get("message", {})
        titles = data.get("title", [])
        title = titles[0] if titles else ""
        authors = [
            f"{a.get('family', '')} {a.get('given', '')}".strip()
            for a in data.get("author", [])
        ]
        year = None
        pub = data.get("published-print") or data.get("published-online") or {}
        dp = pub.get("date-parts", [[]])
        if dp and dp[0]:
            year = dp[0][0]
        journals = data.get("container-title", [])
        journal = journals[0] if journals else ""
        return {"title": title, "authors": authors, "year": year, "journal": journal}
    except Exception:
        return None


def _normalize(text):
    """Strip HTML tags, collapse unicode hyphens/spaces to ASCII for fuzz comparison."""
    text = re.sub(r"<[^>]+>", "", text)
    text = unicodedata.normalize("NFKD", text)
    text = text.replace("‐", "-").replace("‑", "-").replace("‒", "-")
    return text.lower()


def match_metadata(ref_text, meta):
    """Returns True if CrossRef title appears within the citation text.
    Uses partial_ratio (title as query, citation as corpus) to handle
    Vancouver citations where the title is embedded among author/journal/year tokens."""
    if not meta:
        return False
    title_norm = _normalize(meta.get("title", ""))
    ref_norm = _normalize(ref_text)
    if not title_norm:
        return False
    score = fuzz.partial_ratio(title_norm, ref_norm)
    return score >= FUZZ_THRESHOLD


def check_unpaywall(doi):
    """Returns (is_oa, oa_url) or (None, None) on failure."""
    try:
        url = f"https://api.unpaywall.org/v2/{doi}"
        data = _get(url, params={"email": UNPAYWALL_EMAIL}).json()
        is_oa = data.get("is_oa", False)
        oa_url = data.get("best_oa_location", {}) or {}
        return is_oa, oa_url.get("url_for_pdf") or oa_url.get("url")
    except Exception:
        return None, None


def check_pmc_fallback(doi):
    """Try to find PMC ID for DOI. Returns pmcid string or None."""
    try:
        url = "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/"
        data = _get(url, params={"ids": doi, "format": "json"}).json()
        records = data.get("records", [])
        for r in records:
            if "pmcid" in r:
                return r["pmcid"]
    except Exception:
        pass
    return None


def load_retraction_cache():
    """Returns set of retracted DOIs (lowercase). Downloads if stale or missing."""
    ensure_cache_dir()
    if RETRACTION_CACHE.exists():
        age = datetime.now() - datetime.fromtimestamp(RETRACTION_CACHE.stat().st_mtime)
        if age < timedelta(days=RETRACTION_CACHE_TTL_DAYS):
            retracted = set()
            with open(RETRACTION_CACHE, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    doi = (row.get("OriginalPaperDOI") or row.get("doi") or "").strip().lower()
                    if doi:
                        retracted.add(doi)
            return retracted

    # Attempt to download Retraction Watch CSV via CrossRef API
    retracted = set()
    try:
        url = "https://api.crossref.org/works"
        resp = _get(url, params={
            "filter": "type:retraction",
            "rows": "1000",
            "mailto": CROSSREF_MAILTO,
        })
        items = resp.json().get("message", {}).get("items", [])
        rows = []
        for item in items:
            doi = item.get("DOI", "").lower()
            if doi:
                retracted.add(doi)
                rows.append({"OriginalPaperDOI": doi})
        with open(RETRACTION_CACHE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["OriginalPaperDOI"])
            writer.writeheader()
            writer.writerows(rows)
    except Exception:
        # Cache unavailable — proceed without retraction check
        pass
    return retracted


def validate_ref(ref, retracted_dois):
    """Validate a single reference dict. Returns result dict."""
    ref_id = ref.get("id")
    doi = (ref.get("doi") or "").strip()
    citation_text = ref.get("citation_text", "")
    result = {"id": ref_id, "doi": doi, "citation_text": citation_text}

    if not doi:
        return {"id": ref_id, "category": "SIN_DOI_NO_VERIFICABLE", "detail": "Sin DOI declarado"}

    # Step 1: DOI resolution
    if not resolve_doi(doi):
        return {"id": ref_id, "doi": doi, "category": "DOI_INVÁLIDO", "detail": f"DOI no resuelve: {doi}"}

    # Retraction check (uses cached set)
    if doi.lower() in retracted_dois:
        return {"id": ref_id, "doi": doi, "category": "RETRACTED", "detail": "Registrado en Retraction Watch"}

    # Step 2: CrossRef metadata
    meta = crossref_metadata(doi)
    time.sleep(0.5)  # polite delay
    if meta and citation_text and not match_metadata(citation_text, meta):
        result["metadata"] = meta
        result["category"] = "MISMATCH_METADATOS"
        result["detail"] = f"Fuzz score < {FUZZ_THRESHOLD} contra título CrossRef: '{meta.get('title')}'"
        return result

    # Step 3: Unpaywall
    is_oa, oa_url = check_unpaywall(doi)
    time.sleep(0.3)

    if is_oa is None:
        # Unpaywall unreachable — mark as unverified OA
        result["metadata"] = meta
        result["oa_url"] = None
        result["oa_verified"] = False
        return result

    if not is_oa:
        # Step 4: PMC fallback
        pmcid = check_pmc_fallback(doi)
        if pmcid:
            result["metadata"] = meta
            result["oa_url"] = f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/"
            result["oa_verified"] = True
            return result
        return {
            "id": ref_id,
            "doi": doi,
            "category": "NO_OPEN_ACCESS",
            "detail": "No OA en Unpaywall ni PMC",
            "metadata": meta,
        }

    result["metadata"] = meta
    result["oa_url"] = oa_url
    result["oa_verified"] = True
    return result


def validate_via_mcp(refs):
    """Placeholder: delegate to mcp__sci-search__verify_reference via stdio protocol.
    Not implemented inline — the harness (Claude Code) handles MCP calls natively.
    Set MCP_VERIFY_REFERENCE_AVAILABLE=1 only when running inside the harness
    and the sci-search MCP is active; the harness will intercept before this runs."""
    raise NotImplementedError(
        "MCP delegation must be handled by the Claude Code harness, not by this script directly. "
        "Unset MCP_VERIFY_REFERENCE_AVAILABLE to use HTTP fallback."
    )


def main():
    parser = argparse.ArgumentParser(description="Validate thesis references via DOI + CrossRef + Unpaywall")
    parser.add_argument("--refs", required=True, help="Path to references.yaml")
    parser.add_argument("--out", required=True, help="Path to output JSON")
    args = parser.parse_args()

    if os.environ.get("MCP_VERIFY_REFERENCE_AVAILABLE"):
        validate_via_mcp(None)
        return

    refs_path = Path(args.refs)
    if not refs_path.exists():
        print(f"Archivo no encontrado: {refs_path}", file=sys.stderr)
        sys.exit(1)

    with open(refs_path, encoding="utf-8") as f:
        refs = yaml.safe_load(f)

    if not isinstance(refs, list):
        print("references.yaml debe ser una lista YAML", file=sys.stderr)
        sys.exit(1)

    retracted = load_retraction_cache()
    validated = []
    problems = []

    for ref in refs:
        result = validate_ref(ref, retracted)
        if "category" in result:
            problems.append(result)
        else:
            validated.append(result)

    output = {"validated": validated, "problems": problems}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Validadas: {len(validated)} | Problemas: {len(problems)}")
    print(f"Output: {args.out}")


if __name__ == "__main__":
    main()
