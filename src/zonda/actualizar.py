"""Actualizaciones: Zonda se fija si en GitHub hay una versión nueva y, si quieres, la instala.

Una versión es un tag vX.Y.Z del repo (se crean al pasar develop a main). Se consulta con `git ls-remote`, el mismo
protocolo que usa git para un fetch: no pasa por la API de GitHub, que limita las consultas, y no hace falta cuenta.
Se consulta al rato de abrir Zonda y después cada 6 horas.

Instalar es lo mismo que hiciste a mano: se baja ese tag (git clone --depth 1) a la caché y se corre su
instalar.sh. Antes se comprueba que el tag traiga de verdad esa versión. La versión nueva se usa al reiniciar Zonda.

Si corres Zonda desde su repo (desarrollando), no se instala nada encima: te avisa y actualizas con git.
"""

import logging
import os
import re
import shutil
import subprocess
from pathlib import Path

from zonda import __version__
from zonda.config import HOME

log = logging.getLogger(__name__)

REPO = os.environ.get("ZONDA_REPO_ACTUALIZACIONES") or "https://github.com/NikozV/ZondaTerminal.git"
PAGINA = "https://github.com/NikozV/ZondaTerminal"
CADA = 6 * 3600  # segundos entre consultas
INSTALADA_EN = HOME / ".local" / "share" / "zonda"  # donde la deja instalar.sh
RE_TAG = re.compile(r"^refs/tags/v(\d+)\.(\d+)\.(\d+)$")


def tupla(version):
    """ "0.10.0" o "v0.10.0" → (0, 10, 0); None si no es una versión."""
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", (version or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def ultima(salida_ls_remote):
    """La versión más nueva ("0.10.0") entre los tags que listó git ls-remote, o None si no hay ninguna."""
    versiones = []
    for linea in salida_ls_remote.splitlines():
        partes = linea.split("\t")
        m = RE_TAG.match(partes[-1].strip()) if len(partes) == 2 else None
        if m:
            versiones.append(tuple(int(x) for x in m.groups()))
    return ".".join(map(str, max(versiones))) if versiones else None


def es_nueva(version, actual=__version__):
    a, b = tupla(version), tupla(actual)
    return bool(a and b and a > b)


def consultar_habilitado():
    """Con una carpeta de datos elegida a mano (las pruebas, las capturas del manual) no se consulta GitHub, salvo
    que también se haya elegido de dónde (las pruebas de las actualizaciones)."""
    return not os.environ.get("ZONDA_DIR") or bool(os.environ.get("ZONDA_REPO_ACTUALIZACIONES"))


def _entorno():
    # Que nunca se quede esperando un usuario o una clave: el repo es público
    return dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="/bin/true", LC_ALL="C")


def buscar(tope=20):
    """La versión más nueva publicada ("0.10.0"). Lanza OSError si no se pudo consultar (sin red, por ejemplo)."""
    try:
        r = subprocess.run(
            ["git", "ls-remote", "--tags", "--refs", "--", REPO],
            capture_output=True,
            text=True,
            timeout=tope,
            env=_entorno(),
        )
    except subprocess.TimeoutExpired as e:
        raise OSError("GitHub no respondió a tiempo") from e
    if r.returncode:
        raise OSError((r.stderr or r.stdout).strip() or "git ls-remote falló")
    return ultima(r.stdout)


def instalada():
    """¿Esta Zonda es la instalada (la que deja instalar.sh), y no la del repo?"""
    import zonda

    return Path(zonda.__file__).resolve().parent.parent == INSTALADA_EN.resolve()


def carpeta_descarga():
    return Path(os.environ.get("XDG_CACHE_HOME") or HOME / ".cache") / "zonda" / "actualizacion"


def instalar(version, entorno=None):
    """Baja el tag vX.Y.Z y corre su instalar.sh. Devuelve (ok, mensaje). Tarda: correrla fuera del hilo de GTK."""
    carpeta = carpeta_descarga()
    shutil.rmtree(carpeta, ignore_errors=True)
    carpeta.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run(
            ["git", "clone", "--quiet", "--depth", "1", "--single-branch", "--branch", f"v{version}", "--", REPO, str(carpeta)],
            capture_output=True,
            text=True,
            timeout=300,
            env=_entorno(),
        )
        if r.returncode:
            return False, f"No se pudo bajar la versión {version}:\n{(r.stderr or r.stdout).strip()}"
        init = carpeta / "src" / "zonda" / "__init__.py"
        trae = re.search(r'__version__ = "([^"]+)"', init.read_text(encoding="utf-8")) if init.is_file() else None
        if not trae or trae.group(1) != version or not (carpeta / "instalar.sh").is_file():
            return False, f"El tag v{version} no trae la versión {version} de Zonda: no se instaló nada."
        r = subprocess.run(
            ["bash", str(carpeta / "instalar.sh")],
            cwd=carpeta,
            capture_output=True,
            text=True,
            timeout=300,
            env=entorno,
        )
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, f"No se pudo instalar la versión {version}: {e}"
    if r.returncode:
        return False, f"El instalador de la versión {version} falló:\n{(r.stdout + r.stderr).strip()}"
    log.info("instalada la versión %s", version)
    return True, r.stdout.strip()


def comando_reinicio(pid, lanzador):
    """Lo que vuelve a abrir Zonda cuando esta se cierre: espera a que termine este proceso (si no, la nueva solo le
    pasaría el foco a esta, porque Zonda es una sola por sesión) y la abre de nuevo."""
    return [
        "sh",
        "-c",
        'while kill -0 "$1" 2>/dev/null; do sleep 0.2; done; exec "$2"',
        "zonda-reinicio",
        str(pid),
        str(lanzador),
    ]
