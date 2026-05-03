# Changelog — thesis-reviewer

## v1.1 (2026-05-03)

### Fix
- Rename filename: `thesis-reviever.md` → `thesis-reviewer/SKILL.md` (corregido typo, faltaba una `w`)

### Feat
- `scripts/source_validator.py` — validación automática de referencias bibliográficas:
  DOI resolution + CrossRef metadata match (rapidfuzz ≥85) + Unpaywall OA check + PMC fallback + Retraction Watch cache 7d.
  ~250 LOC. Dependencias: requests, pyyaml, rapidfuzz.
- `scripts/originality_check.py` — detección de copia textual no marcada:
  n-gramas ≥7 palabras, gating por full_text_path disponible, skipped_no_full_text explícito.
  ~120 LOC. Dependencias: stdlib pura.
- `references/university_guidelines_template.md` — plantilla editable de directrices universitarias con defaults conservadores para cuando el centro no las proporciona.
- `references/pdf_ingestion_sop.md` — SOP ingesta de TFMs en PDF (pandoc canónico → markitdown fallback → OCR solo si escaneado); incluye caso concreto del TFM ETE.
- `references/track_changes_design.md` — especificación técnica para implementación futura de track_changes.py (python-docx + lxml, estrategia de anchoring, formato de input desde audit_trail.md).
- `_test/refs_sample.yaml`, `sources_sample.json`, `doc_with_copy.md` — fixtures para smoke tests reproducibles.

### Chore
- CORTEX instalado como dependencia (skill + 4 subagentes): `~/.claude/skills/cortex/SKILL.md` + `cortex-adversary`, `cortex-calibrator`, `cortex-archaeologist`, `cortex-bridgemaker` en `~/.claude/agents/`.

### Docs
- Añadido gating en Agente 7 (Originality Auditor): solo procesa fuentes con full text accesible. Refs paywall sin OA → `NO_AUDITABLE_ORIGINALIDAD`. El silencio opaco se convierte en flag declarado.
- Referencias a CORTEX desambiguadas a subagentes específicos: `cortex-adversary` en Agentes 3 y 9; `cortex-archaeologist` en Agente 8.
- Añadida tabla "Scripts de soporte" en SKILL.md con estado por script.
- Añadida nota en Pre-requisitos para PDF: remite a `references/pdf_ingestion_sop.md`.
- Output actualizado: default `.md` (5 artefactos sin .docx hasta implementar track_changes.py).
- `references/documentacion-v1.pdf` — documentación original del proyecto copiada desde el cwd.

### Defer
- `scripts/track_changes.py` — stub con NotImplementedError. Output `.md` elegido por el usuario. Implementar si se migra a `.docx` con track changes nativo (ver `references/track_changes_design.md`).

---

## v1.0 (original — sin fecha)

Versión inicial en `~/Projects/thesis-reviewer/thesis-reviever.md` (typo en filename).
- 16 agentes especificados.
- Scripts de soporte referenciados pero inexistentes.
- Dependencia CORTEX declarada pero no instalada.
