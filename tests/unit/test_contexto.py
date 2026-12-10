"""El anillo del contexto: qué se lee de Claude Code y de Codex, y cómo se cuenta."""

import io
import json
import sys

import pytest

from zonda import contexto, hooks

ESTADO = {
    "model": {"id": "claude-opus-5-5", "display_name": "Opus 5.5"},
    "cost": {"total_cost_usd": 3.2},
    "context_window": {
        "context_window_size": 1_000_000,
        "current_usage": {"input_tokens": 4, "cache_creation_input_tokens": 146, "cache_read_input_tokens": 419_850},
        "used_percentage": 42,
    },
    "transcript_path": "/no/existe.jsonl",
}


def test_lo_que_informa_claude_code():
    info = contexto.desde_estado(ESTADO)
    assert info == {"porcentaje": 42.0, "usados": 420_000, "ventana": 1_000_000, "costo": 3.2, "modelo": "Opus 5.5"}
    assert contexto.valido(info)


def test_antes_del_primer_mensaje_es_cero():
    # Lo que manda Claude Code al abrir (visto en la 2.1.341): la ventana, pero el uso en null
    datos = {"context_window": {"context_window_size": 1_000_000, "current_usage": None, "used_percentage": None}}
    info = contexto.desde_estado(datos)
    assert info["porcentaje"] == 0 and info["usados"] == 0 and info["ventana"] == 1_000_000


@pytest.mark.parametrize("datos", [None, [], {}, {"context_window": "x"}, {"context_window": {"context_window_size": 0}}])
def test_sin_ventana_no_hay_dato(datos):
    assert contexto.desde_estado(datos) is None


def test_el_ultimo_mensaje_de_una_conversacion_de_claude():
    def fila(tipo, leidos, lateral=False):
        uso = {"input_tokens": 2, "cache_creation_input_tokens": 8, "cache_read_input_tokens": leidos, "output_tokens": 50}
        return json.dumps({"type": tipo, "isSidechain": lateral, "message": {"usage": uso}})

    texto = "\n".join([fila("assistant", 1000), fila("user", 0), fila("assistant", 5000), fila("assistant", 90, lateral=True)])
    assert contexto.ultimo_uso_claude(texto) == 5010  # el último del agente principal, sin los subagentes
    assert contexto.ultimo_uso_claude("no es json\n") == 0


def test_lo_que_anota_codex():
    evento = {
        "type": "event_msg",
        "payload": {
            "type": "token_count",
            "info": {"last_token_usage": {"total_tokens": 68_000}, "model_context_window": 272_000},
        },
    }
    texto = "\n".join(['{"type": "otra"}', json.dumps(evento), "{roto"])
    info = contexto.desde_codex(texto)
    assert info["porcentaje"] == 25.0 and info["ventana"] == 272_000 and info["usados"] == 68_000
    assert contexto.desde_codex('{"type": "otra"}') is None


def test_cantidades_y_detalle():
    assert contexto.cantidad(420_000) == "420 mil"
    assert contexto.cantidad(1_000_000) == "1 millón"
    assert contexto.cantidad(1_200_000) == "1,2 millones"
    assert contexto.cantidad(950) == "950"
    texto = contexto.descripcion({"porcentaje": 85.0, "usados": 850_000, "ventana": 1_000_000, "costo": 12.5})
    assert "85 %" in texto and "850 mil de 1 millón" in texto and "Casi lleno" in texto and "US$ 12,50" in texto


def test_tu_barra_de_estado_se_respeta(tmp_path):
    settings = tmp_path / "settings.json"
    settings.write_text(json.dumps({"statusLine": {"type": "command", "command": "mi-barra --corta", "padding": 1}}))
    assert contexto.statusline_propia(settings)["command"] == "mi-barra --corta"
    settings.write_text(json.dumps({"statusLine": {"type": "command", "command": "python zonda --hook estado"}}))
    assert contexto.statusline_propia(settings) is None  # la de Zonda no cuenta: se llamaría a sí misma
    settings.write_text("{roto")
    assert contexto.statusline_propia(settings) is None


def test_el_hook_anota_el_contexto_y_muestra_tu_barra(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(hooks, "EVENTOS", tmp_path / "eventos")
    monkeypatch.setenv("ZONDA_PANE", "abcdef123456")
    monkeypatch.setattr(hooks, "statusline_propia", lambda: {"command": "cat > /dev/null; echo mi-barra"})
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(ESTADO)))
    hooks.modo_estado()
    assert capsys.readouterr().out.strip() == "mi-barra"  # tu barra se sigue viendo en Claude
    anotado = json.loads((tmp_path / "eventos" / "abcdef123456.contexto.json").read_text())
    assert anotado["porcentaje"] == 42.0


def test_al_retomar_sale_del_ultimo_mensaje(tmp_path, monkeypatch):
    transcript = tmp_path / "t.jsonl"
    uso = {"input_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 250_000}
    transcript.write_text(json.dumps({"type": "assistant", "message": {"usage": uso}}) + "\n")
    datos = {"context_window": {"context_window_size": 1_000_000, "used_percentage": None}, "transcript_path": str(transcript)}
    monkeypatch.setattr(hooks, "EVENTOS", tmp_path / "eventos")
    monkeypatch.setenv("ZONDA_PANE", "abcdef123456")
    monkeypatch.setattr(hooks, "statusline_propia", lambda: None)
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(datos)))
    hooks.modo_estado()
    anotado = json.loads((tmp_path / "eventos" / "abcdef123456.contexto.json").read_text())
    assert anotado["usados"] == 250_000 and anotado["porcentaje"] == 25.0
