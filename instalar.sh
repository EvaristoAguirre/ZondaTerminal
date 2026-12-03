#!/usr/bin/env bash
# Instala Orquesta (la app) y orq (el comando) en tu usuario. No necesita sudo.
set -euo pipefail
ORIGEN="$(cd "$(dirname "$0")" && pwd)"

install -Dm755 "$ORIGEN/orquesta" "$HOME/.local/bin/orquesta"
install -Dm755 "$ORIGEN/orq" "$HOME/.local/bin/orq"

APPS="$HOME/.local/share/applications"
mkdir -p "$APPS"
rm -f "$APPS/orquesta.desktop"   # versión vieja que abría Terminator
cat > "$APPS/ar.orquesta.App.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Orquesta
Comment=Tus proyectos con sus terminales y su agente (Claude Code, Codex o Gemini), siempre como los dejaste
Exec=$HOME/.local/bin/orquesta
Icon=utilities-terminal
Terminal=false
Categories=Development;
StartupWMClass=ar.orquesta.App
EOF
update-desktop-database "$APPS" 2>/dev/null || true
echo "Listo: busca «Orquesta» en tus aplicaciones o ejecuta: orquesta"
