"""El registro de Orquesta: errores que no deben cortar la app pero conviene poder ver después.

Va a ~/.config/orquesta/orquesta.log (o $ORQUESTA_DIR), y rota solo al llegar a 1 MB.
Cada módulo usa su propio logger: logging.getLogger(__name__).
"""

import logging
from logging.handlers import RotatingFileHandler

from orquesta.config import DIR

_ESTADO = {"listo": False}


def preparar(nivel=logging.INFO):
    if _ESTADO["listo"]:
        return
    _ESTADO["listo"] = True
    raiz = logging.getLogger("orquesta")
    raiz.setLevel(nivel)
    try:
        DIR.mkdir(parents=True, exist_ok=True)
        manejador = RotatingFileHandler(DIR / "orquesta.log", maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    except OSError:
        return
    manejador.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    raiz.addHandler(manejador)
