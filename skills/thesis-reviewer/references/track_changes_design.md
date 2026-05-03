# Especificación — track_changes.py (diferido)

Diseño técnico para la implementación futura de `scripts/track_changes.py`.
No implementado en v1.1 porque el usuario eligió output `.md`.
Implementar si se migra a output `.docx` con control de cambios nativo.

---

## Objetivo

Generar un archivo `.docx` a partir del documento original con:
- Inserciones marcadas como `<w:ins>` (Agente 3, 4)
- Eliminaciones marcadas como `<w:del>` (Agente 5)
- Comentarios al margen como `<w:comment>` (Agentes 2, 7, 8, 10, 11, 13, 14)

El archivo resultante debe abrirse en Word/LibreOffice y permitir que el autor
acepte o rechace cada cambio individualmente.

---

## Dependencias

```bash
pip install --user python-docx lxml
```

- `python-docx`: leer/escribir `.docx` como ZIP con XML interno
- `lxml`: manipulación XML directa de `word/document.xml` para insertar
  elementos `<w:ins>`, `<w:del>`, `<w:comment>`, `<w:commentRangeStart>`, etc.

---

## Arquitectura esperada del script

```
track_changes.py
├── load_docx(path) → Document
├── apply_insertion(doc, anchor_text, new_text, author, date) → None
│     Localiza anchor_text en el run, divide el run en el punto de inserción,
│     inserta nuevo run envuelto en <w:ins rPrChange>
├── apply_deletion(doc, target_text, author, date) → None
│     Localiza target_text, envuelve el run en <w:del>
├── apply_comment(doc, anchor_text, comment_text, author) → None
│     Inserta <w:commentRangeStart>/<w:commentRangeEnd> + <w:comment> en
│     word/comments.xml con el ID correspondiente
├── save_docx(doc, path) → None
└── main() → None
      Lee el audit_trail.md generado por thesis-reviewer y aplica
      cada change sobre el .docx original
```

---

## Estrategia de anchoring

El problema principal es localizar el texto objetivo en el documento cuando
el mismo string aparece más de una vez.

**Estrategia recomendada**:
1. Buscar la primera ocurrencia del string exacto (sin normalizar).
2. Si hay múltiples ocurrencias, usar contexto: `{preceding_sentence} + {target} + {following_sentence}`.
3. Si el contexto no resuelve la ambigüedad, marcar como `UNRESOLVED_ANCHOR`
   en el audit trail y continuar sin aplicar el cambio.

No usar offsets de carácter puros — los runs en `.docx` se fragmentan en
múltiples elementos XML aunque el texto sea continuo en pantalla.

---

## Formato del input desde audit_trail.md

El script espera que `audit_trail.md` incluya una sección `## Changes` con
bloques en este formato:

```markdown
### INS-001
- anchor: "texto exacto que precede la inserción"
- new_text: "texto a insertar"
- agent: 3
- source: "doi o clave bib"

### DEL-001
- anchor: "texto exacto a eliminar"
- agent: 5
- reason: "registro coloquial"

### COM-001
- anchor: "texto al que aplica el comentario"
- comment: "COPIA_TEXTUAL_NO_MARCADA: coincidencia con fuente id=4"
- agent: 7
```

---

## Limitaciones conocidas

- Los runs fragmentados en python-docx pueden hacer que `paragraph.text !=
  "".join(run.text for run in paragraph.runs)` — siempre iterar sobre runs.
- LibreOffice y Word interpretan ligeramente diferente los atributos de `<w:ins>`.
  Probar en ambos antes de dar por válida la implementación.
- Los comentarios requieren sincronizar los IDs entre `word/document.xml` y
  `word/comments.xml` — llevar un contador global.

---

## Sprint sugerido para implementación

1. Smoke test con un `.docx` simple (3 párrafos, 1 inserción, 1 eliminación, 1 comentario).
2. Ampliar a casos con runs fragmentados.
3. Integrar con el output de `audit_trail.md` del pipeline completo.
4. Test en Word para Mac + LibreOffice antes de liberar.
