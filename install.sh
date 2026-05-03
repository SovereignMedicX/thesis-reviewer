#!/usr/bin/env bash
#
# install.sh — Instalador del bundle thesis-reviewer + cortex
#
# Copia ambas skills a ~/.claude/skills/ donde Claude Code las descubre.
# Si ya existen, hace backup con sufijo .bak-YYYYMMDD-HHMMSS antes de sobreescribir.
#
# Uso:
#   bash install.sh           # instalación normal
#   bash install.sh --force   # sobreescribe sin backup (úsalo solo si sabes lo que haces)
#

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"
SKILLS_DEST="$HOME/.claude/skills"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
FORCE="${1:-}"

if [[ ! -d "$SKILLS_SRC" ]]; then
  echo "ERROR: no se encuentra $SKILLS_SRC. ¿Estás ejecutando esto desde el repo clonado?" >&2
  exit 1
fi

mkdir -p "$SKILLS_DEST"

install_skill() {
  local name="$1"
  local src="$SKILLS_SRC/$name"
  local dest="$SKILLS_DEST/$name"

  if [[ ! -d "$src" ]]; then
    echo "ERROR: skill $name no existe en $src" >&2
    return 1
  fi

  if [[ -e "$dest" || -L "$dest" ]]; then
    if [[ "$FORCE" == "--force" ]]; then
      echo "  [$name] sobreescribiendo (--force)…"
      rm -rf "$dest"
    else
      local backup="${dest}.bak-${TIMESTAMP}"
      echo "  [$name] ya existe. Backup en $backup"
      mv "$dest" "$backup"
    fi
  fi

  cp -R "$src" "$dest"
  echo "  [$name] instalada en $dest"
}

echo "Instalando bundle thesis-reviewer + cortex…"
install_skill "thesis-reviewer"
install_skill "cortex"

echo ""
echo "✓ Bundle instalado correctamente."
echo ""
echo "Reinicia Claude Code para que descubra las skills."
echo "Verifica con:  ls $SKILLS_DEST | grep -E 'thesis-reviewer|cortex'"
