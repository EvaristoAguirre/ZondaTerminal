"""Paletas de los temas y el modo claro (cada color fijo pasa por un mapa oscuro → claro)."""

import re

FONDO = "#16161c"
TEXTO = "#f2f2f2"
PALETA = [
    "#2e3436",
    "#cc0000",
    "#4e9a06",
    "#c4a000",
    "#3465a4",
    "#75507b",
    "#06989a",
    "#d3d7cf",
    "#555753",
    "#ef2929",
    "#8ae234",
    "#fce94f",
    "#729fcf",
    "#ad7fa8",
    "#34e2e2",
    "#eeeeec",
]

# --- Temas: "Rústico" (el de siempre) y "Brisa" (moderno: íconos, esquinas redondeadas, colores suaves) ---
TEMA = {"actual": "rustico"}
TEMAS = {
    "rustico": {
        "nombre": "Rústico",
        "fondo": FONDO,
        "texto": TEXTO,
        "paleta": PALETA,
        "notas": "#1b1b22",
        "claro": {
            "fondo": "#ffffff",
            "texto": "#1f2328",
            "paleta": [
                "#171421",
                "#c01c28",
                "#26a269",
                "#a2734c",
                "#12488b",
                "#a347ba",
                "#2aa1b3",
                "#d0cfcc",
                "#5e5c64",
                "#f66151",
                "#33d17a",
                "#e9ad0c",
                "#2a7bde",
                "#c061cb",
                "#33c7de",
                "#ffffff",
            ],
        },
    },
    "brisa": {
        "nombre": "Brisa",
        "fondo": "#15151c",
        "texto": "#e2e0ec",
        "notas": "#15151c",
        "paleta": [
            "#3b3a4a",
            "#f2869e",
            "#93d6a0",
            "#f2d58a",
            "#8fb3f7",
            "#c3a6f5",
            "#8bd8cf",
            "#c8c5d6",
            "#56546a",
            "#f7a1b5",
            "#ace3b6",
            "#f6e2a6",
            "#a9c5fa",
            "#d3bdf8",
            "#a6e6de",
            "#e8e6f2",
        ],
        "claro": {
            "fondo": "#fbfbfe",
            "texto": "#2b2838",
            "paleta": [
                "#3b3a4a",
                "#d6336c",
                "#2b8a3e",
                "#b35c00",
                "#3b5bdb",
                "#7048e8",
                "#0c8599",
                "#c8c5d6",
                "#6e6a80",
                "#e64980",
                "#37b24d",
                "#d9a514",
                "#4c6ef5",
                "#845ef7",
                "#15aabf",
                "#ffffff",
            ],
        },
    },
}

# --- Modo claro / oscuro (botón ☀/☾ de la barra de arriba). Todo está pensado en oscuro; en claro, cada color
# fijo pasa por este mapa. Los fondos oscuros pasan a claros y los textos claros a oscuros. Los de acento,
# a versiones más fuertes que se lean sobre blanco. ---
MODO = {"actual": "oscuro"}
CLARO = {
    # fondos
    "#121218": "#f4f3f8",
    "#15151c": "#fbfbfe",
    "#16161c": "#ffffff",
    "#17171e": "#eeedf4",
    "#1b1b22": "#ffffff",
    "#1b1b23": "#f4f3f8",
    "#1b1b24": "#e9e8f0",
    "#1e1e27": "#ffffff",
    "#1f1f29": "#ffffff",
    "#202129": "#f6f8fa",
    "#24252e": "#f1f2f5",
    "#262631": "#dcdae6",
    "#2a2836": "#e6e3f2",
    "#2b2b37": "#d0cddc",
    "#30303c": "#d6d3e0",
    "#30313b": "#d0d7de",
    "#3a3a48": "#e2e0ea",
    # textos
    "#e7e5f0": "#24212e",
    "#d9d6e6": "#3a3648",
    "#dcd9e8": "#2b2838",
    "#8f8ba0": "#6d6980",
    "#9894ab": "#6b6880",
    "#e6dcff": "#4b2fb0",
    "#ece4ff": "#4b2fb0",
    "#e2d7ff": "#4b2fb0",
    "#f2edff": "#3b2a80",
    "#dcdde3": "#1f2328",
    "#f0f0f5": "#1f2328",
    "#f3f3f8": "#1f2328",
    "#c6c8d1": "#24292f",
    "#cdd6f4": "#24292f",
    "#b8bac4": "#57606a",
    "#a6adc8": "#57606a",
    "#8b8d98": "#6e7781",
    "#7f849c": "#6e7781",
    "#7c7f8c": "#6e7781",
    "#6c7086": "#8c959f",
    "#9399b2": "#6e7781",
    "#8b949e": "#6e7781",
    "#15131c": "#ffffff",
    # acento violeta
    "#a78bfa": "#7c5ce0",
    "#baa4fc": "#6a4bd0",
    "#a48cf7": "#8250df",
    "#19142b": "#ffffff",
    "#cba6f7": "#8250df",
    "#986ee2": "#8250df",
    "#d6c8f4": "#6639ba",
    # estados, git y colores de proyecto
    "#ffa348": "#bc4c00",
    "#f0883e": "#bc4c00",
    "#fab387": "#bc4c00",
    "#57e389": "#1a7f37",
    "#a6e3a1": "#1a7f37",
    "#73c991": "#1a7f37",
    "#57ab5a": "#1a7f37",
    "#62a0ea": "#0969da",
    "#539bf5": "#0969da",
    "#89b4fa": "#0969da",
    "#8ab4f8": "#0969da",
    "#89dceb": "#1b7c83",
    "#39c5cf": "#1b7c83",
    "#f9e2af": "#9a6700",
    "#e2c08d": "#9a6700",
    "#e3b341": "#9a6700",
    "#f38ba8": "#cf222e",
    "#e5534b": "#cf222e",
    "#f5a3b9": "#b4233f",
    "#e275ad": "#bf3989",
    "#f5c2e7": "#bf3989",
    "#a0785a": "#7d5236",
    # fondos de diff, referencias y resaltados
    "#163521": "#dafbe1",
    "#3a1b20": "#ffebe9",
    "#1b2133": "#ddf4ff",
    "#4a3d12": "#fff8c5",
    "#2d3b55": "#ddf4ff",
    "#3b2d55": "#fbefff",
    "#26304a": "#dbe9f9",
    "#0d1117": "#ffffff",
    "#4a3f1e": "#fff8c5",
    "#6b5414": "#ffe58f",
    # blanco translúcido (hover, separadores) sobre fondo oscuro → negro translúcido sobre fondo claro
    "#ffffff": "#000000",
}
_HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def tono(color):
    """El color tal cual en modo oscuro; su equivalente en modo claro."""
    if MODO["actual"] != "claro" or not isinstance(color, str):
        return color
    return CLARO.get(color.lower(), color)


def tono_css(css):
    """Pasa por tono() cada color #rrggbb de un CSS (str o bytes)."""
    if MODO["actual"] != "claro":
        return css
    if isinstance(css, bytes):
        return tono_css(css.decode()).encode()
    return _HEX.sub(lambda m: CLARO.get(m.group(0).lower(), m.group(0)), css)


def colores_terminal():
    """(texto, fondo, paleta) de las terminales según el tema y el modo."""
    tema = TEMAS[TEMA["actual"]]
    t = tema["claro"] if MODO["actual"] == "claro" else tema
    return t["texto"], t["fondo"], t["paleta"]


def color_notas():
    return tono(TEMAS[TEMA["actual"]]["notas"])


COLORES_PROYECTO = [
    ("Rojo", "#e5534b"),
    ("Naranja", "#f0883e"),
    ("Amarillo", "#e3b341"),
    ("Verde", "#57ab5a"),
    ("Turquesa", "#39c5cf"),
    ("Azul", "#539bf5"),
    ("Violeta", "#986ee2"),
    ("Rosa", "#e275ad"),
    ("Marrón", "#a0785a"),
    ("Gris", "#8b949e"),
]

COLORES_ESTADO = {"M": "#f9e2af", "A": "#a6e3a1", "?": "#a6e3a1", "D": "#f38ba8", "R": "#89b4fa"}


# ---------------------------------------------------------------------------
# Explorador: archivos y git (ramas + historial) del proyecto seleccionado,
# en una columna que se muestra u oculta con un botón (Ctrl+Shift+L).
# ---------------------------------------------------------------------------

COLORES_GIT = {"M": "#e2c08d", "A": "#73c991", "?": "#73c991", "D": "#f38ba8", "R": "#89b4fa", "U": "#f38ba8"}
CARRILES = ["#539bf5", "#e5534b", "#57ab5a", "#e3b341", "#986ee2", "#39c5cf", "#e275ad", "#f0883e"]
