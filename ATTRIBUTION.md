# Attribution

Este bundle incluye dos skills, cada una con su propia autoría:

## thesis-reviewer

- **Autor**: Daniel Romero ([@SovereignMedicX](https://github.com/SovereignMedicX))
- **Licencia**: MIT — ver [LICENSE](LICENSE)
- **Ubicación**: [`skills/thesis-reviewer/`](skills/thesis-reviewer/)

Orquestador de revisión de trabajos académicos finales (TFG, TFM, tesis doctoral) con verificación rigurosa de fuentes, auditoría cita ↔ claim y generación de `.docx` con control de cambios.

## cortex

- **Autora**: Pepper
- **Licencia**: MIT (con permiso explícito de la autora para incluirla en este bundle y licenciarla bajo MIT)
- **Ubicación**: [`skills/cortex/`](skills/cortex/)

Motor cognitivo que añade autocrítica adversarial al razonamiento de Claude. Lanza subagentes independientes que atacan las conclusiones antes de entregarlas, identificando fallos lógicos, evidencia contraria y asunciones ocultas.

`thesis-reviewer` invoca a `cortex` en tres puntos del flujo:

1. **Agente 3 (Content Enricher)** — auditoría adversarial de cada ampliación bibliográfica.
2. **Agente 8 (Context Analyzer)** — recuperación de asunciones ocultas en el documento original.
3. **Agente 9 (Truth Auditor)** — pasada adversarial final antes de generar el `.docx`.

Sin `cortex`, el pilar "cero alucinación" de `thesis-reviewer` se debilita y la skill se ejecuta en modo degradado.

### Permiso de redistribución

Pepper concedió permiso explícito a Daniel Romero para redistribuir `cortex` como parte del bundle `thesis-reviewer`, bajo licencia MIT. Cualquier uso, modificación o redistribución posterior queda regido por los términos de la licencia MIT (ver [LICENSE](LICENSE)).

Si quieres contactar a Pepper directamente sobre `cortex`, escribe al mantenedor de este repo y se establecerá el contacto.
