"""El entorno de tus terminales, los procesos de cada panel y los avisos del escritorio."""

import os
import subprocess

from zonda import ICONO, ID_APP, NOMBRE, config

SHELL = os.environ.get("SHELL") or "/bin/bash"
MARCA_PATH = "__ZONDA_PATH__"  # antes del PATH, para encontrarlo entre lo que imprima tu .bashrc


def valor_exec(ruta):
    """El programa para la línea Exec= de un .desktop, entre comillas: así anda aunque la ruta tenga espacios.
    Dentro de las comillas, \\, ", ` y $ van escapados, y la barra se duplica otra vez porque el archivo ya trata
    las barras como escape (lo pide así la especificación de los .desktop)."""
    texto = str(ruta).replace("\\", "\\\\\\\\")
    for c in '"`$':
        texto = texto.replace(c, "\\\\" + c)
    return f'"{texto}"'


def escribir_autoarranque():
    """El acceso que abre la app al iniciar sesión (☰ → Abrir … al iniciar sesión)."""
    config.AUTOSTART.parent.mkdir(parents=True, exist_ok=True)
    config.AUTOSTART.write_text(
        f"[Desktop Entry]\nType=Application\nName={NOMBRE}\nExec={valor_exec(config.SCRIPT)}\nIcon={ID_APP}\n"
        "X-GNOME-Autostart-enabled=true\n",
        encoding="utf-8",
    )


def avisar(titulo, texto):
    try:
        subprocess.Popen(
            ["notify-send", "-a", NOMBRE, "-i", str(ICONO), titulo, texto],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError:
        pass


def limpiar_entorno():
    """Si Zonda se abrió desde dentro de otro Claude Code, no hay que pasarles sus variables a los paneles."""
    if "CLAUDECODE" not in os.environ:
        return
    for clave in list(os.environ):
        if clave == "CLAUDE_CONFIG_DIR":
            continue  # es tu configuración (dónde guarda Claude sus datos), no de la sesión de afuera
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
                [SHELL, "-ic", f'printf "\\n{MARCA_PATH}%s\\n" "$PATH"'],
                capture_output=True,
                text=True,
                timeout=20,
                stdin=subprocess.DEVNULL,
            )
            for linea in r.stdout.splitlines():
                if linea.startswith(MARCA_PATH) and len(linea) > len(MARCA_PATH):
                    entorno["PATH"] = linea[len(MARCA_PATH) :]
        except (OSError, subprocess.TimeoutExpired):
            pass
        _ENTORNO = entorno
    return _ENTORNO
