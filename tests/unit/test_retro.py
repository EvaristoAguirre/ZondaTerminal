"""Temas retro: su CSS sale completo y todo lo que tiene texto se lee."""

import re

import pytest

from zonda.colores import TEMAS, luminancia
from zonda.ui.retro import TEMAS_RETRO, css_retro, variables

COMBINACIONES = [(n, m) for n in TEMAS_RETRO for m in ("claro", "oscuro")]
# (texto, fondo) de cada cosa que se lee
PARES = [
    ("texto", "fondo"),
    ("tenue", "fondo"),
    ("lista_texto", "lista"),
    ("tenue", "lista"),
    ("sel_texto", "sel"),
    ("boton_texto", "boton"),
    ("plano_texto", "fondo"),
    ("marcado_texto", "marcado"),
    ("menu_texto", "menu"),
    ("menu_sel_texto", "menu_sel"),
    ("entrada_texto", "entrada"),
    ("terminal_texto", "terminal"),
    ("titulo_texto", "titulo"),
    ("activo_texto", "activo"),
    ("cabecera_texto", "cabecera"),
    ("principal_texto", "principal"),
    ("tooltip_texto", "tooltip"),
]


def contraste(a, b):
    la, lb = sorted((luminancia(a), luminancia(b)))
    return (lb + 0.05) / (la + 0.05)


def test_son_los_temas_marcados_como_retro():
    assert set(TEMAS_RETRO) == {k for k, t in TEMAS.items() if t.get("retro")} == {"solaris", "fosforo", "ambar", "turbo"}


@pytest.mark.parametrize(("nombre", "modo"), COMBINACIONES)
def test_el_css_sale_completo(nombre, modo):
    css = css_retro(nombre, modo).decode()
    assert "$" not in css  # no quedó ninguna variable sin reemplazar
    assert css.count("{") == css.count("}")
    v = variables(nombre, modo)
    assert v["fondo"] in css and v["sel"] in css


@pytest.mark.parametrize(("nombre", "modo"), COMBINACIONES)
def test_todo_se_lee(nombre, modo):
    v = variables(nombre, modo)
    for texto, fondo in PARES:
        assert re.fullmatch(r"#[0-9a-f]{6}", v[texto]) and re.fullmatch(r"#[0-9a-f]{6}", v[fondo]), (texto, fondo)
        assert contraste(v[texto], v[fondo]) >= 4.5, (texto, fondo, round(contraste(v[texto], v[fondo]), 2))


@pytest.mark.parametrize(("nombre", "modo"), COMBINACIONES)
def test_la_terminal_y_las_notas_combinan_con_el_resto(nombre, modo):
    t = TEMAS[nombre] if modo == "oscuro" else TEMAS[nombre]["claro"]
    v = variables(nombre, modo)
    assert v["terminal"] == t["fondo"] == t["notas"]  # diffs, notas y terminales sobre el mismo fondo
    assert (luminancia(v["fondo"]) > 0.4) == (modo == "claro")  # claro es claro y oscuro es oscuro


def test_el_panel_activo_no_cambia_de_tamano():
    """Al cambiar de panel activo solo cambia el color del borde: si cambiara el ancho, las terminales se
    redimensionarían."""
    for nombre, modo in COMBINACIONES:
        css = css_retro(nombre, modo).decode()
        regla = re.search(r"\.panel\.activo \{([^}]*)\}", css).group(1)
        assert regla.strip().startswith("border-color:") and regla.count(";") == 1, nombre
