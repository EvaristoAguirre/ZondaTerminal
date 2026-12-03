#!/usr/bin/env bash
# Instala Orquesta (la app) y orq (el comando) en tu usuario. No necesita sudo.
#   el paquete  → ~/.local/share/orquesta/orquesta
#   los comandos → ~/.local/bin/orquesta y ~/.local/bin/orq
set -euo pipefail
ORIGEN="$(cd "$(dirname "$0")" && pwd)"
DESTINO="$HOME/.local/share/orquesta"

rm -rf "$DESTINO/orquesta.nuevo"
mkdir -p "$DESTINO"
cp -r "$ORIGEN/src/orquesta" "$DESTINO/orquesta.nuevo"
find "$DESTINO/orquesta.nuevo" -name __pycache__ -prune -exec rm -rf {} +
rm -rf "$DESTINO/orquesta"
mv "$DESTINO/orquesta.nuevo" "$DESTINO/orquesta"   # se reemplaza de una vez: los hooks nunca ven medio paquete
install -Dm755 "$ORIGEN/bin/orquesta" "$HOME/.local/bin/orquesta"
install -Dm755 "$ORIGEN/bin/orq" "$HOME/.local/bin/orq"

APPS="$HOME/.local/share/applications"
mkdir -p "$APPS"
rm -f "$APPS/orquesta.desktop"   # versión vieja que abría Terminator
cat > "$APPS/ar.orquesta.App.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Orquesta
Comment=Tus proyectos con sus terminales y su agente (Claude Code, Codex o Gemini), siempre como los dejaste
Exec=$HOME/.local/bin/orquesta
Icon=utilities-terminal
Terminal=false
Categories=Development;
StartupWMClass=ar.orquesta.App
DESKTOP
update-desktop-database "$APPS" 2>/dev/null || true
echo "Listo: busca «Orquesta» en tus aplicaciones o ejecuta: orquesta"
