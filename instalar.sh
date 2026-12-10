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

if [ "$(uname)" = "Darwin" ]; then
  # --- Mac (en prueba): los comandos con el Python de Homebrew y «Zonda Terminal.app» en tus Aplicaciones ---
  # El Python de Apple no trae GTK ni VTE: se busca uno que sí (el de Homebrew).
  PY=""
  for candidato in "$(command -v python3 || true)" /opt/homebrew/bin/python3 /usr/local/bin/python3; do
    if [ -n "$candidato" ] && [ -x "$candidato" ] && "$candidato" -c \
      'import gi; gi.require_version("Gtk", "3.0"); gi.require_version("Vte", "2.91"); from gi.repository import Gtk, Vte' \
      2>/dev/null; then
      PY="$candidato"
      break
    fi
  done
  if [ -z "$PY" ]; then
    echo "Falta GTK 3 o VTE. Instálalos con Homebrew:  brew install gtk+3 vte3 pygobject3 adwaita-icon-theme librsvg" >&2
    exit 1
  fi
  mkdir -p "$HOME/.local/bin"
  for programa in zonda zt; do   # los mismos lanzadores, con la primera línea apuntando a ese Python
    { printf '#!%s\n' "$PY"; tail -n +2 "$ORIGEN/bin/$programa"; } > "$HOME/.local/bin/$programa"
    chmod 755 "$HOME/.local/bin/$programa"
  done
  APP="$HOME/Applications/Zonda Terminal.app"
  VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$ORIGEN/src/zonda/__init__.py")"
  rm -rf "$APP"
  mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
  printf '#!/bin/bash\nexec %q "$@"\n' "$HOME/.local/bin/zonda" > "$APP/Contents/MacOS/zonda"
  chmod 755 "$APP/Contents/MacOS/zonda"
  cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key><string>Zonda Terminal</string>
  <key>CFBundleDisplayName</key><string>Zonda Terminal</string>
  <key>CFBundleIdentifier</key><string>$ID</string>
  <key>CFBundleExecutable</key><string>zonda</string>
  <key>CFBundleIconFile</key><string>zonda</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$VERSION</string>
  <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST
  # El ícono: del SVG a .icns, si están rsvg-convert (librsvg) e iconutil (viene con macOS)
  if command -v rsvg-convert >/dev/null && command -v iconutil >/dev/null; then
    {
      SET="$(mktemp -d)/zonda.iconset"
      mkdir -p "$SET"
      for t in 16 32 128 256 512; do
        rsvg-convert -w "$t" -h "$t" "$ORIGEN/src/zonda/icono/zonda.svg" -o "$SET/icon_${t}x${t}.png"
        rsvg-convert -w $((t * 2)) -h $((t * 2)) "$ORIGEN/src/zonda/icono/zonda.svg" -o "$SET/icon_${t}x${t}@2x.png"
      done
      iconutil -c icns "$SET" -o "$APP/Contents/Resources/zonda.icns"
    } || echo "(no se pudo armar el ícono: la app anda igual)"
  fi
  touch "$APP"
  echo "Listo: abre «Zonda Terminal» desde tus Aplicaciones (o con Spotlight), o ejecuta: zonda"
  exit 0
fi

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
