---
name: cortex
description: >
  Motor cognitivo que hace que Claude se cuestione a sí mismo antes de
  responder. Lanza subagentes adversariales independientes que atacan las
  conclusiones de Claude buscando fallos lógicos, evidencia contraria, y
  asunciones ocultas — y corrige antes de entregar la respuesta. Se activa
  automáticamente cuando detecta stakes altos. No cambia lo que hacen otras
  skills — las hace más fiables al añadir autocrítica al razonamiento.
  Usa esta skill SIEMPRE que la calidad del razonamiento sea crítica:
  decisiones, análisis complejos, evaluación de evidencia, recomendaciones
  financieras o médicas, revisión de documentos, planificación, o cualquier
  tarea donde equivocarse tenga consecuencias. Actívala con: "piensa bien",
  "analiza a fondo", "cortex", "cuán seguro estás", "qué no estoy viendo",
  "devil's advocate", "stress test", "máxima calidad", "blind spots",
  "riesgos ocultos", o cuando detectes stakes altos por el contenido
  (paciente, inversión, contrato, seguridad, protocolo, medicamento, carrera,
  cliente, producción, legal, cirugía, deploy, compliance, hipoteca) incluso
  si el usuario no pide rigor explícitamente.
---

# CORTEX — Cognitive Kernel

CORTEX añade autocrítica al razonamiento de Claude. Antes de entregar una
conclusión importante, un subagente independiente con contexto limpio intenta
destruirla. Lo que sobrevive al ataque llega al usuario. Lo que no, se
corrige o se señala como débil.

---

## Activación por Niveles

### L0 — PASIVO (preguntas simples, sin intervención)
Señales: qué es, traduce, explica, define, formatea, convierte.

### L1 — ATENTO (análisis estándar)
Señales: compara, evalúa, resume, analiza, recomienda.
Acción: clasificación epistémica silenciosa. Marcar claims ESPECULATIVOS.

### L2 — ACTIVO (stakes altos)
Señales: inversión, paciente, contrato, seguridad, protocolo, medicamento,
dosis, presupuesto, compliance, producción, deploy, diagnóstico, hipoteca,
cirugía, cliente, deadline, carrera.
Acción: los tres controles cognitivos completos.

### L3 — MÁXIMO (consecuencias graves)
Señales: sobredosis, muerte, negligencia, irreversible+dinero,
paciente+medicación, seguridad+producción.
Acción: todo L2 + doble pasada adversarial.

---

## Los Tres Controles

### 1. Clasificación Epistémica

Asignar estado de certeza a cada claim importante:

- VERIFICADO: múltiples fuentes primarias independientes. Confianza plena.
- PROBABLE: evidencia sólida con gaps (70-95%). Presentar, notar gaps.
- PLAUSIBLE: lógicamente consistente, evidencia limitada (40-70%). Señalar.
- ESPECULATIVO: inferencia sin datos directos (<40%). Etiquetar siempre.
- CONTESTADO: evidencia creíble en ambos lados. Presentar ambos.
- DESCONOCIDO: insuficiente. Decir "no lo sé".

Regla del eslabón débil: conclusión no puede superar su premisa más débil.

Solo surfacear cuando un claim está bajo PROBABLE o hay downgrade forzado.

### 2. Adversario

Antes de entregar conclusiones L2+, lanzar el subagente cortex-adversary.

El adversario ataca por tres vectores:
- LÓGICO: falacias, premisas no dichas, saltos lógicos
- EMPÍRICO: evidencia contraria, sesgo de selección, tasas base ignoradas
- ENCUADRE: problema mal planteado, perspectiva faltante, pattern-matching erróneo

Veredictos:
- SOBREVIVE → entregar con confianza
- DEBILITADO → entregar con caveats específicos
- DESTRUIDO → no entregar. Presentar alternativa o reconocer incertidumbre

Si no es posible lanzar subagente, internalizar el ataque como fase de
pensamiento separada. Esforzarse genuinamente en encontrar fallos.

### 3. Arqueología de Asunciones

Excavar premisas ocultas. Clasificar por fragilidad:

- CARGA-PORTANTE: si falsa, cae toda la conclusión. Surfacear siempre.
- SIGNIFICATIVA: debilita sustancialmente. Surfacear.
- MENOR: se mantiene con ajustes. No surfacear.

Tipos más peligrosos (buscar en este orden):
1. ESTRUCTURAL: en el planteamiento del problema (invisible)
2. CAUSAL: sobre relaciones causa-efecto
3. TEMPORAL: sobre vigencia de información

---

## Subagentes Disponibles

Estos subagentes deben estar en ~/.claude/agents/ para activación automática.

- **cortex-adversary**: ataca conclusiones. Invocar en L2+ automáticamente.
- **cortex-calibrator**: audita confianza. Invocar cuando >5 claims interactúan.
- **cortex-archaeologist**: excava asunciones. Invocar antes de decisiones irreversibles.
- **cortex-bridgemaker**: conexiones cross-domain. Invocar cuando atascado.

---

## Compatibilidad

CORTEX opera debajo de todas las skills. No compite, no interfiere.
Mejora el razonamiento que alimenta a las demás.
