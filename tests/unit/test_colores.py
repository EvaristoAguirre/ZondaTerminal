import pytest

from orquesta import colores as c


@pytest.fixture
def claro():
    c.MODO["actual"] = "claro"
    yield
    c.MODO["actual"] = "oscuro"


def test_en_oscuro_los_colores_quedan_igual():
    assert c.tono("#163521") == "#163521"
    assert c.tono_css("a { color: #e7e5f0; }") == "a { color: #e7e5f0; }"


def test_en_claro_se_mapean(claro):
    assert c.tono("#163521") == "#dafbe1"                # fondo de línea agregada en un diff
    assert c.tono("#E7E5F0") == "#24212e"                # sin importar mayúsculas
    assert c.tono("#123456") == "#123456"                # los que no están en el mapa no cambian


def test_css_en_claro(claro):
    css = b"window { background: #121218; } x { color: alpha(#ffffff, 0.1); } y { color: #abcdef12; }"
    salida = c.tono_css(css)
    assert b"#f4f3f8" in salida and b"alpha(#000000, 0.1)" in salida
    assert b"#abcdef12" in salida                        # colores de 8 dígitos no se tocan


def test_colores_de_terminal_por_tema_y_modo(claro):
    c.TEMA["actual"] = "brisa"
    texto, fondo, paleta = c.colores_terminal()
    assert fondo == "#fbfbfe" and len(paleta) == 16
    c.TEMA["actual"] = "rustico"
