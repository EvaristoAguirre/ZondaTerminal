"""Ayudas para mostrar texto: rutas cortas, plurales y links."""

from orquesta.config import HOME


URL = r"https?://[^\s<>\"'`]*[^\s<>\"'`.,;:)\]]"


def bonita(ruta):
    ruta, h = str(ruta), str(HOME)
    return "~" + ruta[len(h):] if ruta == h or ruta.startswith(h + "/") else ruta


def plural(n, palabra):
    return f"{n} {palabra}" + ("" if n == 1 else "s")
