"""El manual de uso (☰ → Manual de uso) y «Acerca de»."""

import re

import orquesta
from orquesta.ui.acerca import componentes
from orquesta.ui.manual import ARCHIVO, CARPETA, html_manual

TEXTO = ARCHIVO.read_text(encoding="utf-8")


def test_cada_imagen_del_manual_existe_y_cada_captura_se_usa():
    usadas = re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", TEXTO)
    assert usadas, "el manual tiene capturas"
    assert [i for i in usadas if not (CARPETA / i).is_file()] == []
    sueltas = sorted(p.name for p in (CARPETA / "img").glob("*.png") if f"img/{p.name}" not in usadas)
    assert sueltas == [], "capturas que el manual no muestra (¿sobran o falta nombrarlas?)"


def test_los_enlaces_internos_llevan_a_un_titulo():
    ids = set(re.findall(r'id="([^"]+)"', html_manual()))
    anclas = re.findall(r"\]\(#([^)]+)\)", TEXTO)
    assert anclas, "el índice del principio enlaza a las secciones"
    assert [a for a in anclas if a not in ids] == []


def test_el_manual_se_dibuja_con_sus_capturas_y_los_avisos():
    html = html_manual()
    assert html.startswith("<!doctype html>") and 'data-modo="' in html
    assert html.count("<img") == TEXTO.count("![")
    assert "<kbd>F1</kbd>" in html
    for aviso in ("necesita tu permiso", "Claude te espera", "Claude trabajando…", "hay salida nueva"):
        assert aviso in html, aviso


def test_los_parrafos_van_en_una_sola_linea():
    """Un salto de línea dentro de un párrafo se ve como salto en la app (como en Obsidian), no como espacio."""
    bloques = re.split(r"\n\s*\n", re.sub(r"```.*?```", "", TEXTO, flags=re.S))
    cortados = [
        b.splitlines()[0]
        for b in bloques
        if len(b.splitlines()) > 1 and not re.match(r"\s*([-*|>]|\d+\.|!\[)", b.splitlines()[1])
    ]
    assert cortados == []


def test_acerca_de_empieza_por_la_version_de_orquesta():
    filas = componentes()
    assert filas[0] == ("Orquesta", orquesta.__version__)
    assert [nombre for nombre, _ in filas] == ["Orquesta", "Python", "GTK", "VTE", "WebKitGTK", "git"]
    assert all(version for _, version in filas)
