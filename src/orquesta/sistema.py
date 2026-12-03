"""El entorno de tus terminales, los procesos de cada panel y los avisos del escritorio."""

import os
import subprocess

SHELL = os.environ.get("SHELL") or "/bin/bash"


def avisar(titulo, texto):
    try:
        subprocess.Popen(
            ["notify-send", "-a", "Orquesta", "-i", "utilities-terminal", titulo, texto],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError:
        pass


def limpiar_entorno():
    """Si Orquesta se abrió desde dentro de otro Claude Code, no hay que pasarles sus variables a los paneles."""
    if "CLAUDECODE" not in os.environ:
        return
    for clave in list(os.environ):
        if clave == "CLAUDECODE" or clave.startswith(("CLAUDE_", "MCP_")) or clave == "ANTHROPIC_BASE_URL":
            del os.environ[clave]


def procesos_de_sesion(sid):
    """Todos los procesos que arrancaron en la terminal de un panel (VTE le da su propia sesión)."""
    pids = []
    for entrada in os.listdir("/proc"):
        if not entrada.isdigit():
            continue
        try:
            with open(f"/proc/{entrada}/stat") as f:
                stat = f.read()
            if int(stat[stat.rfind(")") + 2 :].split()[3]) == sid:
                pids.append(int(entrada))
        except (OSError, ValueError, IndexError):
            pass
    return pids


_ENTORNO = None


def entorno_interactivo():
    """El entorno de tus terminales (PATH con nvm, ~/.local/bin, etc.) para git y claude lanzados desde la app.
    Así funcionan los hooks de git (husky, npx) igual que en una terminal."""
    global _ENTORNO
    if _ENTORNO is None:
        entorno = dict(os.environ)
        try:
            r = subprocess.run(
                [SHELL, "-ic", 'printf "\\n__ORQUESTA_PATH__%s\\n" "$PATH"'],
                capture_output=True,
                text=True,
                timeout=20,
                stdin=subprocess.DEVNULL,
            )
            for linea in r.stdout.splitlines():
                if linea.startswith("__ORQUESTA_PATH__") and len(linea) > 17:
                    entorno["PATH"] = linea[17:]
        except (OSError, subprocess.TimeoutExpired):
            pass
        _ENTORNO = entorno
    return _ENTORNO
