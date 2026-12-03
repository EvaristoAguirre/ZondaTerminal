"""Rutas de los datos de Orquesta, lectura y escritura de JSON y textos chicos."""

import json
import os
import re
import sys
from pathlib import Path

HOME = Path.home()
DIR = Path(os.environ.get("ORQUESTA_DIR") or HOME / ".config" / "orquesta")
PROYECTOS = DIR / "proyectos.json"
SESION = DIR / "sesion.json"
EVENTOS = DIR / "eventos"
SCROLL = DIR / "scroll"
HOOKS = DIR / "claude-hooks.json"
GEMINI_SETTINGS = DIR / "gemini-settings.json"
TAREAS = Path(os.environ.get("ORQUESTA_TAREAS") or HOME / "orquesta-tareas")
# El ejecutable de Orquesta (lo usan los hooks y el autoarranque). Lo fija orquesta.cli al arrancar.
SCRIPT = Path(sys.argv[0]).resolve()
AUTOSTART = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config") / "autostart" / "orquesta.desktop"

NOMBRE_VALIDO = re.compile(r"^[\w.-]+$")
LINEAS_GUARDADAS = 3000
PREPARACION = [  # si el proyecto tiene este archivo, se sugiere este comando para preparar cada tarea
    ("pnpm-lock.yaml", "pnpm install"),
    ("yarn.lock", "yarn install"),
    ("bun.lock", "bun install"),
    ("bun.lockb", "bun install"),
    ("package-lock.json", "npm install"),
    ("uv.lock", "uv sync"),
    ("poetry.lock", "poetry install"),
    ("requirements.txt", "python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"),
]


def leer_json(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return defecto


def escribir_json(ruta, datos):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(f".{ruta.name}.tmp")
    tmp.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(ruta)


def sugerir_preparacion(ruta):
    for archivo, cmd in PREPARACION:
        if (Path(ruta) / archivo).exists():
            return cmd
    return ""
