"""La pantalla invisible (broadwayd) de las capturas y del PDF.

broadwayd (GTK 3.24) se cae con SIGABRT cuando una app se desconecta, y Ubuntu lo muestra como «error interno».
Para evitarlo, la app, al terminar, cierra broadwayd con SIGKILL mientras sigue conectada (eso no deja informe de
error) y sale sin volver a tocar la pantalla.
"""

import contextlib
import os
import signal
import sys

VARIABLE = "ZONDA_BROADWAYD_PID"


def terminar(codigo=0):
    """Cierra el broadwayd de esta app (si lo hay) y sale con `codigo`, sin limpiar nada más."""
    sys.stdout.flush()
    sys.stderr.flush()
    pid = os.environ.get(VARIABLE)
    if pid:
        with contextlib.suppress(OSError, ValueError):
            os.kill(int(pid), signal.SIGKILL)
    os._exit(codigo)


def correr_y_terminar(funcion, *args):
    """Corre funcion(*args) y termina como terminar(); un sys.exit("mensaje") adentro se respeta."""
    codigo = 0
    try:
        funcion(*args)
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
        codigo = e.code if isinstance(e.code, int) else (1 if e.code else 0)
    except Exception:
        import traceback

        traceback.print_exc()
        codigo = 1
    terminar(codigo)
