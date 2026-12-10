"""Lo que llevas hoy en Claude Code: precios, cada respuesta una sola vez, solo lo de hoy, y leer solo lo nuevo."""

import json
from datetime import UTC, date, datetime, timedelta

import pytest

from zonda import costo

HOY = date(2026, 12, 10)


def marca(dia=HOY, hora=15):
    """Una marca de tiempo UTC que cae en `dia` a la hora local `hora`."""
    local = datetime(dia.year, dia.month, dia.day, hora).astimezone()
    return local.astimezone(UTC).isoformat().replace("+00:00", "Z")


def respuesta(id_, modelo="claude-opus-5-5", dia=HOY, **uso):
    datos = {"input_tokens": 10, "output_tokens": 1000, "cache_read_input_tokens": 100_000, **uso}
    return json.dumps(
        {
            "type": "assistant",
            "requestId": f"req_{id_}",
            "timestamp": marca(dia),
            "message": {"id": f"msg_{id_}", "model": modelo, "usage": datos},
        }
    )


@pytest.fixture
def carpeta(tmp_path):
    (tmp_path / "proyecto").mkdir()
    return tmp_path


def uso_de(carpeta, *lineas, nombre="proyecto/s.jsonl"):
    archivo = carpeta / nombre
    archivo.parent.mkdir(parents=True, exist_ok=True)
    with open(archivo, "a") as f:
        f.write("".join(linea + "\n" for linea in lineas))
    return costo.UsoDelDia(carpeta, hoy=lambda: HOY).actualizar()


def test_precio_de_una_respuesta():
    # Opus 5.5: entrada 4, salida 20, lectura de caché 0,20; escritura 5 min 1,25× y 1 h 2×
    assert costo.costo("claude-opus-5-5", 1_000_000, 0, 0, 0, 0) == pytest.approx(4.0)
    assert costo.costo("claude-opus-5-5", 0, 1_000_000, 0, 0, 0) == pytest.approx(20.0)
    assert costo.costo("claude-opus-5-5", 0, 0, 1_000_000, 0, 0) == pytest.approx(5.0)
    assert costo.costo("claude-opus-5-5", 0, 0, 0, 1_000_000, 0) == pytest.approx(8.0)
    assert costo.costo("claude-opus-5-5", 0, 0, 0, 0, 1_000_000) == pytest.approx(0.20)
    assert costo.costo("claude-opus-5-5", 0, 1_000_000, 0, 0, 0, rapido=True) == pytest.approx(40.0)
    # Haiku 5.5 cambia de precio con más de 100 mil tokens de entrada
    assert costo.costo("claude-haiku-5-5", 50_000, 0, 0, 0, 0) == pytest.approx(0.005)
    assert costo.costo("claude-haiku-5-5", 200_000, 0, 0, 0, 0) == pytest.approx(0.10)


def test_modelos():
    assert costo.modelo_base("claude-opus-5-5") == "claude-opus-5-5"
    assert costo.modelo_base("claude-opus-5") == "claude-opus-5"  # no lo confunde con el 5.5
    assert costo.modelo_base("claude-sonnet-4-6-20260101") == "claude-sonnet-4-6"
    assert costo.modelo_base("anthropic.claude-opus-5-5") == "claude-opus-5-5"
    assert costo.modelo_base("gpt-5") is None
    assert costo.nombre_modelo("claude-opus-5-5") == "Opus 5.5"
    assert costo.dinero(1234.5) == "US$ 1.234,50"


def test_cada_respuesta_una_sola_vez(carpeta):
    # Claude Code escribe una respuesta en varias líneas con el mismo id y el mismo uso
    u = uso_de(carpeta, respuesta(1), respuesta(1), respuesta(1), respuesta(2))
    assert u.modelos["claude-opus-5-5"]["respuestas"] == 2
    esperado = 2 * costo.costo("claude-opus-5-5", 10, 1000, 0, 0, 100_000)
    assert u.total() == pytest.approx(esperado)


def test_solo_lo_de_hoy_y_lo_que_tiene_precio(carpeta):
    u = uso_de(
        carpeta,
        respuesta(1),
        respuesta(2, dia=HOY - timedelta(days=1)),  # de ayer
        respuesta(3, modelo="<synthetic>"),  # la arma Claude Code, sin la API
        respuesta(4, modelo="modelo-nuevo"),  # sin precio conocido: se cuenta aparte
        '{"type": "user", "message": {"content": "hola"}}',
        "no es json",
    )
    assert u.modelos["claude-opus-5-5"]["respuestas"] == 1
    assert u.modelos["modelo-nuevo"]["con_precio"] is False
    nombres = [n for n, _, _ in u.resumen()]
    assert nombres == ["Opus 5.5", "modelo-nuevo"]  # los sin precio, al final


def test_escrituras_de_cache_por_duracion(carpeta):
    linea = respuesta(
        1, cache_creation_input_tokens=3000, cache_creation={"ephemeral_5m_input_tokens": 1000, "ephemeral_1h_input_tokens": 2000}
    )
    m = uso_de(carpeta, linea).modelos["claude-opus-5-5"]
    assert (m["cache_5m"], m["cache_1h"]) == (1000, 2000)


def test_lee_solo_lo_nuevo_y_espera_las_lineas_a_medias(carpeta):
    archivo = carpeta / "proyecto" / "s.jsonl"
    archivo.write_text(respuesta(1) + "\n" + respuesta(2)[:40])  # la segunda la está escribiendo Claude
    u = costo.UsoDelDia(carpeta, hoy=lambda: HOY).actualizar()
    assert u.modelos["claude-opus-5-5"]["respuestas"] == 1
    with open(archivo, "a") as f:
        f.write(respuesta(2)[40:] + "\n")
    u.actualizar()
    assert u.modelos["claude-opus-5-5"]["respuestas"] == 2


def test_a_la_medianoche_empieza_de_cero(carpeta):
    dia = {"hoy": HOY}
    archivo = carpeta / "proyecto" / "s.jsonl"
    archivo.write_text(respuesta(1) + "\n")
    u = costo.UsoDelDia(carpeta, hoy=lambda: dia["hoy"]).actualizar()
    assert u.total() > 0
    dia["hoy"] = HOY + timedelta(days=1)
    u.actualizar()
    assert u.total() == 0 and not u.modelos


def test_en_las_pruebas_no_lee_tus_conversaciones(monkeypatch):
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    assert not costo.habilitado()  # conftest elige una carpeta de datos a mano
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "/una/carpeta/de/prueba")
    assert costo.habilitado()
