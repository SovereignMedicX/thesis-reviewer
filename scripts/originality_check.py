"""
originality_check.py — Detección de copia textual no marcada para thesis-reviewer.

Compara n-gramas (≥7 palabras consecutivas) del documento contra fuentes con
full text disponible localmente. Refs paywall sin full text → skipped_no_full_text.

Dependencias: stdlib pura. Sin numpy/sklearn — corpus pequeño (~30 refs, 1 TFM).

Uso:
    python originality_check.py \
        --doc documento.md \
        --sources sources.json \
        --out /tmp/oc.json

Formato sources.json:
    [
      {"id": 1, "full_text_path": "/path/to/source1.txt"},
      {"id": 2, "full_text_path": ""},
      {"id": 3, "full_text_path": null}
    ]

Salida JSON:
    {
      "audited": [1],
      "skipped_no_full_text": [2, 3],
      "findings": [
        {
          "paragraph_id": 4,
          "category": "COPIA_TEXTUAL_NO_MARCADA",
          "matched_source_id": 1,
          "ngram": "siete palabras que coinciden exactamente en ambos textos",
          "similarity_chars": 52
        }
      ]
    }
"""

import argparse
import json
import re
import sys
from pathlib import Path

NGRAM_SIZE = 7


def tokenize(text):
    """Lowercase, keep only alphanumeric tokens."""
    return re.findall(r"[a-záéíóúüñA-ZÁÉÍÓÚÜÑ0-9]+", text.lower())


def build_ngram_set(tokens, n=NGRAM_SIZE):
    """Returns a dict mapping ngram tuple → char offset approximation."""
    ngrams = {}
    for i in range(len(tokens) - n + 1):
        gram = tuple(tokens[i:i + n])
        if gram not in ngrams:
            ngrams[gram] = i
    return ngrams


def split_paragraphs(text):
    """Split markdown text into (paragraph_id, text) pairs. Ignores empty lines."""
    paragraphs = []
    pid = 0
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if block:
            paragraphs.append((pid, block))
            pid += 1
    return paragraphs


def load_text(path):
    path = Path(path)
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8", errors="replace")


def check_paragraph(para_tokens, source_ngrams, source_id):
    """Find all matching ngrams between paragraph and source. Returns list of findings."""
    para_ngrams = build_ngram_set(para_tokens)
    findings = []
    seen = set()
    for gram, _ in para_ngrams.items():
        if gram in source_ngrams and gram not in seen:
            seen.add(gram)
            ngram_text = " ".join(gram)
            findings.append({
                "matched_source_id": source_id,
                "ngram": ngram_text,
                "similarity_chars": len(ngram_text),
            })
    return findings


def main():
    parser = argparse.ArgumentParser(
        description="N-gram originality check: document vs local source full texts"
    )
    parser.add_argument("--doc", required=True, help="Path to document (.md or .txt)")
    parser.add_argument("--sources", required=True, help="Path to sources.json")
    parser.add_argument("--out", required=True, help="Output JSON path")
    parser.add_argument("--ngram-size", type=int, default=NGRAM_SIZE,
                        help=f"Minimum n-gram size (default: {NGRAM_SIZE})")
    args = parser.parse_args()

    ngram_n = args.ngram_size

    # Load document
    doc_path = Path(args.doc)
    if not doc_path.exists():
        print(f"Documento no encontrado: {doc_path}", file=sys.stderr)
        sys.exit(1)
    doc_text = doc_path.read_text(encoding="utf-8", errors="replace")

    # Load sources
    sources_path = Path(args.sources)
    if not sources_path.exists():
        print(f"sources.json no encontrado: {sources_path}", file=sys.stderr)
        sys.exit(1)
    with open(sources_path, encoding="utf-8") as f:
        sources = json.load(f)

    # Gating: split sources by full_text_path availability
    audited_ids = []
    skipped_ids = []
    source_ngrams_map = {}  # source_id -> ngram set

    for src in sources:
        src_id = src.get("id")
        ftp = src.get("full_text_path") or ""
        if not ftp:
            skipped_ids.append(src_id)
            continue
        text = load_text(ftp)
        if text is None:
            skipped_ids.append(src_id)
            continue
        tokens = tokenize(text)
        source_ngrams_map[src_id] = build_ngram_set(tokens, ngram_n)
        audited_ids.append(src_id)

    # Process document paragraphs
    paragraphs = split_paragraphs(doc_text)
    findings = []

    for para_id, para_text in paragraphs:
        para_tokens = tokenize(para_text)
        if len(para_tokens) < ngram_n:
            continue
        for src_id, src_ngrams in source_ngrams_map.items():
            para_findings = check_paragraph(para_tokens, src_ngrams, src_id)
            for f in para_findings:
                findings.append({
                    "paragraph_id": para_id,
                    "category": "COPIA_TEXTUAL_NO_MARCADA",
                    **f,
                })

    output = {
        "audited": audited_ids,
        "skipped_no_full_text": skipped_ids,
        "findings": findings,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Auditadas: {len(audited_ids)} | Omitidas (sin full text): {len(skipped_ids)} | Findings: {len(findings)}")
    print(f"Output: {out_path}")


if __name__ == "__main__":
    main()
