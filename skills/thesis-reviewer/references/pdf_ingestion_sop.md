# SOP — Ingesta de TFMs/TFGs en PDF

Pipeline canónico para convertir un TFM/TFG en PDF a markdown antes de
ejecutar el pipeline thesis-reviewer. Aplica también al TFM de caso de
estudio (`05 ETE_Ed4 TFM Ejemplo 2 trabajo terminado.pdf`).

---

## Pipeline canónico (en orden)

### Paso 1 — pandoc (preferido)

```bash
pandoc "documento.pdf" -o documento.md --wrap=none
```

Funciona correctamente con PDFs nativos (no escaneados). Respeta párrafos,
títulos y listas básicas.

**Cuándo falla**: PDFs con columnas múltiples, PDFs con texto incrustado como
imagen, PDFs con seguridad DRM. Pasar a Paso 2.

### Paso 2 — markitdown (fallback)

```bash
pip install --user markitdown
markitdown "documento.pdf" > documento.md
```

Más robusto con layouts complejos. Fallback primario cuando pandoc produce
markdown con saltos de página embebidos o texto mezclado.

### Paso 3 — OCR (solo si PDF escaneado)

Solo si los pasos 1 y 2 producen texto vacío o ilegible:

```bash
# Instalar Tesseract + pytesseract
brew install tesseract
pip install --user pytesseract pdf2image pillow

python - <<'EOF'
from pdf2image import convert_from_path
import pytesseract, pathlib
pages = convert_from_path("documento.pdf", dpi=300)
text = "\n\n".join(pytesseract.image_to_string(p, lang="spa") for p in pages)
pathlib.Path("documento_ocr.md").write_text(text)
EOF
```

OCR introduce errores de reconocimiento. Requiere revisión manual antes de
continuar con el pipeline.

---

## Verificación manual de fidelidad (obligatoria)

Tras cualquier conversión, verificar en el markdown resultante:

### 1. Citas bibliográficas — formato Vancouver

El TFM de ETE usa formato Vancouver con **paréntesis** `(n)` en lugar de
corchetes `[n]`. pandoc puede interpretar `(1)` como lista numerada o como
cita. Verificar visualmente en las primeras 10 citas:

```bash
grep -n "(1)\|(2)\|(3)" documento.md | head -20
```

Si aparecen como listas en lugar de inline citations, corregir manualmente
o con sed:

```bash
# Ejemplo: convertir "\n1. " al inicio de línea → restaurar inline
# Requiere revisión caso a caso
```

### 2. Tablas

pandoc convierte tablas PDF a markdown con alineación variable. Verificar
que las tablas tienen el número correcto de columnas:

```bash
grep -c "^|" documento.md
```

Revisar visualmente las 2-3 tablas principales del TFM.

### 3. Acrónimos en primera aparición

Buscar acrónimos en mayúsculas y verificar que la primera aparición incluye
la definición entre paréntesis:

```bash
grep -oP '\b[A-Z]{2,}\b' documento.md | sort -u | head -30
```

### 4. Títulos y jerarquía

```bash
grep "^#" documento.md
```

Verificar que refleja la estructura de secciones del PDF original.

### 5. Notas a pie de página

pandoc convierte footnotes a `[^n]`. Verificar que están presentes y
que su contenido es correcto.

---

## Caso concreto — TFM ETE (05 ETE_Ed4 TFM Ejemplo 2 trabajo terminado.pdf)

Ubicación: `~/Projects/thesis-reviewer/05 ETE_Ed4 TFM Ejemplo 2 trabajo terminado.pdf`

Comandos exactos para Sprint B:

```bash
# Conversión
pandoc "~/Projects/thesis-reviewer/05 ETE_Ed4 TFM Ejemplo 2 trabajo terminado.pdf" \
    -o ~/Projects/thesis-reviewer/tfm_ete.md \
    --wrap=none

# Verificación rápida de citas
grep -c "(1)\b\|(2)\b\|(3)\b" ~/Projects/thesis-reviewer/tfm_ete.md

# Verificación de estructura
grep "^#" ~/Projects/thesis-reviewer/tfm_ete.md
```

Si pandoc falla: usar markitdown como fallback inmediato.

---

## Extracción de la lista de referencias

Tras la conversión, extraer la sección bibliográfica en `references.yaml`
para el Agente 1 (Source Validator):

```bash
# Localizar inicio de la bibliografía
grep -n "^## Bibliografía\|^## Referencias\|^## Bibliography" \
    ~/Projects/thesis-reviewer/tfm_ete.md
```

Formato `references.yaml` esperado por `scripts/source_validator.py`:

```yaml
- id: 1
  citation_text: "Autor A, Autor B. Título del artículo. Revista. 2020;15(3):100-110."
  doi: "10.xxxx/yyyyy"   # dejar vacío si no hay DOI
- id: 2
  citation_text: "..."
  doi: ""
```

El TFM de ETE tiene ~30 referencias Vancouver. Numerarlas por orden de
aparición (Vancouver: el id = número de cita).
