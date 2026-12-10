#!/usr/bin/env bash
# Instala Zonda Terminal (la app) y zt (el comando) en tu usuario. No necesita sudo.
#   el paquete   → ~/.local/share/zonda/zonda
#   los comandos → ~/.local/bin/zonda y ~/.local/bin/zt
#   el ícono y el acceso en el menú de aplicaciones
# Si tenías Orquesta (el nombre anterior), no se toca mientras esté abierta: la primera vez que abras Zonda Terminal
# se pasan tus proyectos y sesiones, y se borra la instalación vieja.
set -euo pipefail
ORIGEN="$(cd "$(dirname "$0")" && pwd)"
DESTINO="$HOME/.local/share/zonda"
ID="ar.zonda.Terminal"

rm -rf "$DESTINO/zonda.nuevo"
mkdir -p "$DESTINO"
cp -r "$ORIGEN/src/zonda" "$DESTINO/zonda.nuevo"
find "$DESTINO/zonda.nuevo" -name __pycache__ -prune -exec rm -rf {} +
rm -rf "$DESTINO/zonda"
mv "$DESTINO/zonda.nuevo" "$DESTINO/zonda"   # se reemplaza de una vez: los hooks nunca ven medio paquete
install -Dm755 "$ORIGEN/bin/zonda" "$HOME/.local/bin/zonda"
install -Dm755 "$ORIGEN/bin/zt" "$HOME/.local/bin/zt"

ICONOS="$HOME/.local/share/icons/hicolor"
install -Dm644 "$ORIGEN/src/zonda/icono/zonda.svg" "$ICONOS/scalable/apps/$ID.svg"
gtk-update-icon-cache -q -t "$ICONOS" 2>/dev/null || true

APPS="$HOME/.local/share/applications"
mkdir -p "$APPS"
rm -f "$APPS/orquesta.desktop" "$APPS/ar.orquesta.App.desktop"   # los accesos de Orquesta, el nombre anterior
# Exec va entre comillas (si no, se rompe con una carpeta personal con espacios). Dentro de las comillas, la
# especificación de los .desktop pide \\\\ para una barra y \\ delante de " ` $.
EXEC_ZONDA="\"$(printf '%s' "$HOME/.local/bin/zonda" | sed -e 's/\\/\\\\\\\\/g' -e 's/["`$]/\\\\&/g')\""
cat > "$APPS/$ID.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Zonda Terminal
GenericName=Terminales y agentes de código
Comment=Tus proyectos con sus terminales y su agente (Claude Code, Codex o Gemini), siempre como los dejaste
Keywords=terminal;claude;codex;gemini;agente;git;orquesta;
Exec=$EXEC_ZONDA
Icon=$ID
Terminal=false
Categories=Development;TerminalEmulator;
StartupWMClass=$ID
DESKTOP
update-desktop-database "$APPS" 2>/dev/null || true
echo "Listo: busca «Zonda Terminal» en tus aplicaciones o ejecuta: zonda"
if [ -d "$HOME/.config/orquesta" ]; then
  echo "Tenías Orquesta: ciérrala y abre Zonda Terminal; ahí se pasan tus proyectos, sesiones y conversaciones."
fi
