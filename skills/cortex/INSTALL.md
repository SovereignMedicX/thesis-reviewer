# CORTEX — Guía de Instalación

CORTEX hace que Claude se cuestione a sí mismo antes de responderte.
Un subagente independiente intenta encontrarle fallos a cada conclusión
importante antes de que te llegue.

---

## Instalación en Claude Code

### Paso 1: Copiar la skill

Copia la carpeta `skill/` a tu directorio de skills:

```bash
cp -r skill/ ~/.claude/skills/cortex/
```

Esto hace que Claude conozca el protocolo cognitivo y lo active
automáticamente cuando detecte que una respuesta importa.

### Paso 2: Copiar los subagentes

Copia los cuatro archivos de `agents/` a tu directorio de agentes:

```bash
cp agents/cortex-*.md ~/.claude/agents/
```

Esto registra los cuatro subagentes cognitivos. Claude los descubre
automáticamente por su descripción y los invoca cuando los necesita.

### Verificar instalación

Abre Claude Code y ejecuta:

```
/agents
```

Deberías ver los cuatro agentes listados:
- cortex-adversary
- cortex-calibrator
- cortex-archaeologist
- cortex-bridgemaker

### Uso

No necesitas hacer nada. CORTEX se activa solo cuando detecta stakes
altos en lo que preguntas. Si quieres forzarlo manualmente:

```
Use the cortex-adversary agent to attack my conclusion about X
```

---

## Instalación en Claude.ai

### Paso 1: Ir a Configuración

En claude.ai, ve a Settings (esquina superior derecha) → Profile → Skills

### Paso 2: Subir la skill

Sube la carpeta `claude-ai-skill/` como skill personalizada.
El archivo SKILL.md contiene todo lo necesario — en Claude.ai no hay
subagentes reales, así que el protocolo se internaliza como fases
de pensamiento dentro de la misma conversación.

### Uso

Automático — cuando Claude detecta que la respuesta importa.
O manual: di "cortex", "piensa bien", o "¿qué no estoy viendo?".

---

## Qué contiene cada carpeta

```
cortex-final/
├── README.md                  ← Este archivo
├── claude-code/
│   ├── skill/
│   │   └── SKILL.md           ← El protocolo cognitivo (para ~/.claude/skills/cortex/)
│   └── agents/
│       ├── cortex-adversary.md     ← Destruye conclusiones
│       ├── cortex-calibrator.md    ← Audita confianza
│       ├── cortex-archaeologist.md ← Excava asunciones
│       └── cortex-bridgemaker.md   ← Conexiones cross-domain
└── claude-ai/
    └── SKILL.md               ← Versión adaptada para Claude.ai (sin subagentes)
```
