"""Leer y escribir texto sin cambiar los saltos de línea ni dejar archivos a medias."""

import os
import shutil


def leer_texto(ruta):
    """El texto de un archivo tal cual (sin convertir los saltos de línea, para no cambiarlos al guardar)."""
    with open(ruta, encoding="utf-8", errors="replace", newline="") as f:
        return f.read()


def escribir_texto(ruta, texto):
    """Escribe sin dejar el archivo a medias si algo falla en el medio."""
    tmp = os.path.join(os.path.dirname(ruta), f".{os.path.basename(ruta)}.orquesta-tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(texto)
    try:
        shutil.copymode(ruta, tmp)
    except OSError:
        pass
    os.replace(tmp, ruta)
