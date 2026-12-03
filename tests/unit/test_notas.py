import re

import pytest

from orquesta.archivos import leer_texto
from orquesta.notas.boveda import Boveda
from orquesta.notas.markdown import Markdown
from orquesta.notas.texto import frontmatter, lineas_md, reescribir_enlaces, seccion


@pytest.fixture
def boveda(vault):
    b = Boveda(str(vault))
    b.i = b.escanear()
    return b


def texto_de(boveda, rel):
    html = Markdown(boveda, rel).documento(leer_texto(boveda.ruta(rel)))
    return html, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def test_indice_resuelve_como_obsidian(boveda):
    assert boveda.i.resolver("alfa") == "proyectos/alfa/alfa.md"
    assert boveda.i.resolver("Plan", "proyectos/beta/Plan.md") == "proyectos/beta/Plan.md"   # el más cercano
    assert boveda.i.resolver("Plan", "proyectos/alfa/alfa.md") == "proyectos/alfa/Plan.md"
    assert boveda.i.resolver("Home") == "Inicio.md"                                         # por alias
    assert sorted(boveda.i.entrantes["proyectos/alfa/alfa.md"]) == ["proyectos/alfa/td/TD-001.md",
                                                                       "proyectos/alfa/td/TD-002.md"]


def test_markdown_basico(boveda):
    html, texto = texto_de(boveda, "Inicio.md")
    assert "<strong>negrita</strong>" in html or "<b>negrita</b>" in html
    assert 'class="wiki falta"' in html                       # enlace a una nota que no existe
    assert 'class="callout' in html and "Cuidado" in texto
    assert 'class="tarea hecha"' in html


def test_dataview_tabla_tareas_y_lista(boveda):
    _, texto = texto_de(boveda, "proyectos/alfa/alfa.md")
    assert "TD-001 alta pendiente" in texto and "TD-002 media resuelta TD-001" in texto     # TABLE con this.file.link
    assert "sacar la key del log" in texto and "subir el timeout" in texto                 # TASK agrupado
    assert "Notas que me nombran TD-001 TD-002" in texto                                    # LIST FROM [[alfa]]


def test_dataview_explica_los_errores(boveda):
    html, texto = texto_de(boveda, "dashboards/panel.md")
    assert 'class="dv-error"' in html and "la consulta se corta antes de tiempo" in texto
    assert "Grupo (1)" in texto                                                             # GROUP BY sigue andando


def test_reescribir_enlaces_respeta_el_codigo():
    texto = "Ver [[viejo]] y [[viejo|alias]], [md](viejo.md) y `[[viejo]]` en código.\n```\n[[viejo]]\n```\n"
    nuevo, n = reescribir_enlaces(texto, lambda destino, es_md: ("nuevo.md" if es_md else "nuevo") if "viejo" in destino else None)
    assert n == 3
    assert "[[nuevo]]" in nuevo and "[[nuevo|alias]]" in nuevo and "[md](nuevo.md)" in nuevo
    assert "`[[viejo]]`" in nuevo and "```\n[[viejo]]\n```" in nuevo


def test_frontmatter_y_secciones():
    lineas = lineas_md("---\ntipo: nota\ntags: [a, b]\n---\n# Título\ntexto\n## Parte\nadentro\n## Otra\nfuera\n")
    props, inicio = frontmatter(lineas)
    assert dict(props) == {"tipo": "nota", "tags": ["a", "b"]} and inicio == 4     # en orden, como en el archivo
    assert [t for _, t in seccion(lineas, "Parte")] == ["## Parte", "adentro"]       # hasta el próximo título igual
