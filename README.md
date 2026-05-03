# thesis-reviewer (bundle)

Bundle de Claude Code, Claude.ai y Codex (OpenAI) para la **revisión y mejora de trabajos académicos finales** (TFG, TFM, tesis doctoral) con cero tolerancia a la alucinación.

Incluye dos skills que se complementan:

| Skill | Rol | Autoría |
|-------|-----|---------|
| **`thesis-reviewer`** | Orquestador de la revisión: 16 sub-agentes que verifican fuentes, auditan cita ↔ claim, detectan plagio, controlan coherencia metodológica, amplían con respaldo bibliográfico, organizan bibliografía y generan `.docx` con `track changes`. | Daniel Romero ([@SovereignMedicX](https://github.com/SovereignMedicX)) |
| **`cortex`** | Motor cognitivo de autocrítica adversarial. Lanza subagentes independientes que atacan las conclusiones antes de entregarlas, identificando fallos lógicos y asunciones ocultas. | Pepper *(incluida con permiso explícito — ver [ATTRIBUTION.md](ATTRIBUTION.md))* |

`thesis-reviewer` invoca a `cortex` en tres puntos del flujo (Agentes 3, 8 y 9) para garantizar el pilar "cero alucinación". Por eso van juntas.

## Qué hace `thesis-reviewer`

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

## Instalación

### Claude Code (recomendado: instalador automático)

```bash
git clone https://github.com/SovereignMedicX/thesis-reviewer.git ~/Downloads/thesis-reviewer-bundle
cd ~/Downloads/thesis-reviewer-bundle
bash install.sh
```

El script copia ambas skills a `~/.claude/skills/thesis-reviewer/` y `~/.claude/skills/cortex/`. Si ya existen, hace backup con timestamp antes de sobreescribir. Reinicia Claude Code y ambas skills estarán disponibles.

#### Instalación manual

```bash
git clone https://github.com/SovereignMedicX/thesis-reviewer.git
cp -R thesis-reviewer/skills/thesis-reviewer ~/.claude/skills/
cp -R thesis-reviewer/skills/cortex ~/.claude/skills/
```

### Claude.ai

Empaqueta cada skill como archivo `.skill` separado y súbelas desde `Settings → Capabilities → Skills`:

```bash
cd skills
zip -r ../thesis-reviewer.skill thesis-reviewer
zip -r ../cortex.skill cortex
```

Sube **ambos** archivos `.skill`. `thesis-reviewer` necesita encontrar a `cortex` instalada para el flujo completo.

### Codex (OpenAI)

Compatible vía el plugin `codex` de Claude Code o como referencia de prompt; usa `skills/thesis-reviewer/SKILL.md` como system prompt base.

## Skills opcionales recomendadas

`thesis-reviewer` también puede invocar (si están instaladas):

- [`sci-search`](https://github.com/SovereignMedicX/sci-search) *(si está publicada)* — búsqueda sistemática de literatura científica con verificación PubMed/CrossRef.
- `humanizer` — elimina patrones de escritura tipo IA del resultado final.
- `avoid-ai-writing` — auditoría adicional de estilo.
- `veritas-engine` — calibración epistémica.

Si no están, `thesis-reviewer` se ejecuta en modo degradado y lo indica en `audit_trail.md`.

## Estructura del bundle

```
thesis-reviewer/                       # repo
├── README.md                          # este archivo
├── LICENSE                            # MIT
├── ATTRIBUTION.md                     # créditos a Pepper (cortex)
├── install.sh                         # instalador automatizado
├── .gitignore
└── skills/
    ├── thesis-reviewer/
    │   ├── SKILL.md                   # prompt maestro y orquestación
    │   ├── _changelog.md
    │   ├── references/
    │   │   ├── pdf_ingestion_sop.md
    │   │   ├── track_changes_design.md
    │   │   ├── university_guidelines_template.md
    │   │   └── documentacion-v1.pdf
    │   ├── scripts/
    │   │   ├── source_validator.py    # verifica DOI + OA + retracciones
    │   │   ├── originality_check.py   # detección de plagio
    │   │   └── track_changes.py       # genera .docx con track changes
    │   └── _test/                     # fixtures
    └── cortex/
        ├── SKILL.md                   # motor cognitivo adversarial
        └── INSTALL.md
```

## Dependencias Python

Los scripts de `thesis-reviewer` requieren:

```bash
pip install requests pyyaml python-docx
```

Las APIs públicas (CrossRef, OpenAlex, Unpaywall, PubMed E-utilities) no requieren keys.

## NO usar para

- Escribir trabajos desde cero — usa `scientific-writing`.
- Buscar papers — usa `sci-search`.
- Revisar protocolos clínicos puros — usa `protocol-reviewer`.
- Informes ejecutivos no académicos.

## Licencia

MIT — ver [LICENSE](LICENSE). Aplica a ambas skills (`thesis-reviewer` y `cortex`) con permiso explícito de los respectivos autores. Detalle de autoría en [ATTRIBUTION.md](ATTRIBUTION.md).

## Autor del bundle

[@SovereignMedicX](https://github.com/SovereignMedicX) — Anestesiólogo cardiotorácico construyendo herramientas de razonamiento médico-académico riguroso.

`cortex` es obra original de **Pepper**, incluida en este bundle con su permiso explícito.
