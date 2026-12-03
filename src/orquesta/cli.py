"""Punto de entrada. `orquesta --hook …` lo llaman los agentes en cada evento: responde rápido, sin cargar GTK."""

import sys
from pathlib import Path


def main(argv=None):
    argv = sys.argv if argv is None else argv
    from orquesta import registro

    registro.preparar()
    if argv[1:2] == ["--hook"]:
        from orquesta.hooks import modo_hook

        modo_hook()
        return 0
    from orquesta import config

    config.SCRIPT = Path(argv[0]).resolve()  # los hooks y el autoarranque vuelven a llamar a este ejecutable
    from orquesta.app import Orquesta

    return Orquesta().run([argv[0]])


if __name__ == "__main__":
    sys.exit(main())
