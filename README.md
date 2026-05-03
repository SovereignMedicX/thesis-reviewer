# thesis-reviewer

Skill para Claude Code, Claude.ai y Codex (OpenAI) que orquesta la **revisión y mejora de trabajos académicos finales** (TFG, TFM, tesis doctoral) con cero tolerancia a la alucinación.

No escribe trabajos desde cero. Recibe un documento ya redactado y coordina dieciséis sub-agentes especializados para verificar fuentes, auditar cita ↔ claim, detectar plagio, controlar coherencia metodológica, ampliar contenido solo con respaldo bibliográfico, pulir estilo académico, organizar bibliografía (APA o Vancouver), anticipar preguntas de tribunal y generar el documento final en `.docx` con control de cambios nativo más un audit trail trazable.

## Qué hace

- **Verificación de fuentes**: DOI + open access + retracciones (PubMed, CrossRef, OpenAlex, Unpaywall).
- **Auditoría cita ↔ claim**: cada afirmación se traza a la fuente que la respalda.
- **Detección de plagio**: comparación contra fuentes locales y heurísticas de auto-plagio.
- **Coherencia metodológica**: alineación entre objetivos, diseño, análisis y conclusiones.
- **Ampliación con respaldo**: solo añade contenido cuando hay evidencia bibliográfica verificada.
- **Bibliografía**: ordenada y formateada en APA 7 o Vancouver (ICMJE/NLM).
- **Defensa**: anticipa preguntas de tribunal con respuestas ancladas al documento.
- **Entrega**: `.docx` con `track changes` nativo + audit trail Markdown reproducible.

## Activación

Llama a la skill cuando subas un TFG/TFM/tesis ya redactado y pidas revisarlo. Frases típicas:

- "revisa mi TFG / TFM / tesis"
- "verifica las citas de mi trabajo final"
- "amplía mi tesis con evidencia"
- "comprueba la metodología de mi TFG"
- "ordena la bibliografía de mi tesis"
- "preparar TFG para entrega" / "preparar defensa de tesis"
- "review my thesis" / "thesis defense preparation"

## Prerrequisitos

`thesis-reviewer` invoca otras dos skills durante el flujo de revisión y **no funcionará completa sin ellas**:

| Skill | Rol en thesis-reviewer | Cómo obtenerla |
|-------|------------------------|----------------|
| **`cortex`** | Auditoría adversarial de ampliaciones (Agente 3), recuperación de asunciones ocultas (Agente 8) y pasada adversarial final (Agente 9). Sin cortex, el pilar "cero alucinación" se debilita. | Skill creada por otra autora; no se distribuye en GitHub. Si no la tienes instalada, contacta al autor de este repo. |
| **`sci-search`** | Búsqueda y verificación de fuentes vía PubMed/CrossRef/OpenAlex (Agente 1). | [github.com/SovereignMedicX/sci-search](https://github.com/SovereignMedicX/sci-search) *(si está publicada)* |

Opcionales pero recomendadas: `humanizer`, `avoid-ai-writing`, `veritas-engine`.

Antes de ejecutar la skill, verifica que existan:

```bash
ls ~/.claude/skills/cortex ~/.claude/skills/sci-search
```

Si falta alguna, `thesis-reviewer` se ejecutará en modo degradado (saltará los pasos adversariales) y lo indicará en el `audit_trail.md` final.

## Instalación

### Claude Code

```bash
git clone https://github.com/SovereignMedicX/thesis-reviewer.git ~/.claude/skills/thesis-reviewer
```

Reinicia Claude Code y la skill quedará disponible automáticamente.

### Claude.ai

Empaqueta el repo como archivo `.skill` (un ZIP renombrado) y súbelo desde `Settings → Capabilities → Skills`:

```bash
cd ~/Projects
zip -r thesis-reviewer.skill thesis-reviewer -x "*.git*"
```

### Codex (OpenAI)

Compatible vía el plugin `codex` de Claude Code o directamente como referencia de prompt; usa `SKILL.md` como system prompt base.

## Estructura

```
thesis-reviewer/
├── SKILL.md                          # Prompt maestro y orquestación
├── _changelog.md                     # Historial de versiones
├── references/
│   ├── pdf_ingestion_sop.md          # SOP para ingestar TFM en PDF
│   ├── track_changes_design.md       # Diseño del control de cambios .docx
│   ├── university_guidelines_template.md
│   └── documentacion-v1.pdf          # Documentación extendida
├── scripts/
│   ├── source_validator.py           # Verifica DOI + open access + retracciones
│   ├── originality_check.py          # Detección de plagio / auto-plagio
│   └── track_changes.py              # Genera .docx con track changes
└── _test/                            # Fixtures para testing
    ├── doc_with_copy.md
    ├── refs_sample.yaml
    ├── sources_sample.json
    └── _fixture_source_*.txt
```

## Dependencias

Los scripts de Python requieren:

```bash
pip install requests pyyaml python-docx
```

Adicionalmente, `source_validator.py` consulta APIs públicas (CrossRef, OpenAlex, Unpaywall) — no requiere keys.

## Skills relacionadas

- [`sci-search`](https://github.com/SovereignMedicX/sci-search) — búsqueda sistemática de literatura científica con verificación.
- [`protocol-reviewer`](https://github.com/SovereignMedicX/protocol-reviewer) — revisión de protocolos médicos con citas Vancouver.
- [`causal-audit`](https://github.com/SovereignMedicX/causal-audit) — auditoría adversarial de cadenas causales.

## NO usar para

- Escribir trabajos desde cero — usa `scientific-writing`.
- Buscar papers — usa `sci-search`.
- Revisar protocolos clínicos puros — usa `protocol-reviewer`.
- Informes ejecutivos no académicos.

## Licencia

MIT — ver [LICENSE](LICENSE).

## Autor

[@SovereignMedicX](https://github.com/SovereignMedicX) · Anestesiólogo cardiotorácico construyendo herramientas de razonamiento médico-académico riguroso.
