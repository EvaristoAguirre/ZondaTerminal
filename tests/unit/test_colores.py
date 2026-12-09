import re

import pytest

from zonda import colores as c


@pytest.fixture
def claro():
    c.MODO["actual"] = "claro"
    yield
    c.MODO["actual"] = "oscuro"


def test_en_oscuro_los_colores_quedan_igual():
    assert c.tono("#163521") == "#163521"
    assert c.tono_css("a { color: #e7e5f0; }") == "a { color: #e7e5f0; }"


def test_en_claro_se_mapean(claro):
    assert c.tono("#163521") == "#dafbe1"  # fondo de línea agregada en un diff
    assert c.tono("#E7E5F0") == "#24212e"  # sin importar mayúsculas
    assert c.tono("#123456") == "#123456"  # los que no están en el mapa no cambian


def test_css_en_claro(claro):
    css = b"window { background: #121218; } x { color: alpha(#ffffff, 0.1); } y { color: #abcdef12; }"
    salida = c.tono_css(css)
    assert b"#f4f3f8" in salida and b"alpha(#000000, 0.1)" in salida
    assert b"#abcdef12" in salida  # colores de 8 dígitos no se tocan


def test_colores_de_terminal_por_tema_y_modo(claro):
    c.TEMA["actual"] = "brisa"
    texto, fondo, paleta = c.colores_terminal()
    assert fondo == "#fbfbfe" and len(paleta) == 16
    c.TEMA["actual"] = "rustico"


@pytest.fixture
def tema():
    """Elige un tema para la prueba y al final vuelve a Rústico en oscuro."""

    def elegir(nombre, modo="oscuro"):
        c.TEMA["actual"], c.MODO["actual"] = nombre, modo

    yield elegir
    c.TEMA["actual"], c.MODO["actual"] = "rustico", "oscuro"


def test_todos_los_temas_tienen_terminal_completa():
    for clave, t in c.TEMAS.items():
        for datos in (t, t["claro"]):
            assert len(datos["paleta"]) == 16, clave
            assert all(re.fullmatch(r"#[0-9a-f]{6}", x) for x in [datos["fondo"], datos["texto"], *datos["paleta"]]), clave


def test_el_texto_de_la_terminal_se_lee_en_todos_los_temas():
    def contraste(a, b):
        la, lb = sorted((c.luminancia(a), c.luminancia(b)))
        return (lb + 0.05) / (la + 0.05)

    for clave, t in c.TEMAS.items():
        for datos in (t, t["claro"]):
            assert contraste(datos["texto"], datos["fondo"]) >= 7, clave  # WCAG AAA


def test_la_rampa_va_de_un_extremo_al_otro():
    puntos = c.RAMPAS["fosforo"]["oscuro"]
    assert c.rampa("#000000", puntos) == puntos[0][1]
    assert c.rampa("#ffffff", puntos) == puntos[-1][1]
    grises = [c.rampa(f"#{v:02x}{v:02x}{v:02x}", puntos) for v in range(0, 256, 15)]
    brillos = [c.luminancia(g) for g in grises]
    assert brillos == sorted(brillos)  # más claro entra, más claro sale
    assert c.rampa("rojo", puntos) == "rojo"  # lo que no es #rrggbb queda igual


def test_fosforo_pinta_todo_de_verde(tema):
    tema("fosforo")
    for color in ("#e5534b", "#539bf5", "#a6e3a1", "#f9e2af", "#e7e5f0"):
        r, g, b = c._rgb(c.tono(color))
        assert g > r and g > b, color
    # las líneas agregadas y borradas de un diff se siguen distinguiendo
    assert c.tono("#163521") != c.tono("#3a1b20")
    assert "#e5534b" not in c.tono_css("a { color: #e5534b; }")


def test_ambar_en_claro_es_papel(tema):
    tema("ambar", "claro")
    fondo = c.tono("#16161c")  # el fondo oscuro pasa a claro (mapa) y después a la rampa: papel
    texto = c.tono("#e7e5f0")
    assert c.luminancia(fondo) > 0.8 > 0.1 > c.luminancia(texto)
    r, g, b = c._rgb(texto)
    assert r > g > b  # tinta marrón


def test_las_notas_de_un_tema_retro_tienen_su_fondo_en_cada_modo(tema):
    tema("solaris", "claro")
    assert c.color_notas() == "#f0f0e6"
    assert "#f0f0e6" in c.tono_css(":root{--fondo:#1c1f27}")
    tema("solaris")
    assert c.color_notas() == "#1c1f27"
    tema("rustico", "claro")
    assert c.color_notas() == "#ffffff"


def test_solaris_y_turbo_no_cambian_los_colores(tema):
    tema("turbo")
    assert c.tono("#e5534b") == "#e5534b"
    tema("solaris", "claro")
    assert c.tono("#163521") == "#dafbe1"  # como cualquier tema en claro
