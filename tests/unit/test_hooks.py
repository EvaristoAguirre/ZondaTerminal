"""El modo hook, como lo llaman de verdad los agentes: el lanzador con --hook, en otro proceso."""

import json
import subprocess
import sys

from conftest import REPO

PANEL = "0123456789ab"


def hook(tmp_path, *args, entrada=""):
    r = subprocess.run(
        [sys.executable, str(REPO / "bin" / "orquesta"), "--hook", *args],
        input=entrada,
        text=True,
        capture_output=True,
        timeout=20,
        env={"ORQUESTA_DIR": str(tmp_path), "ORQUESTA_PANE": PANEL, "PATH": "/usr/bin:/bin"},
    )
    evento = tmp_path / "eventos" / f"{PANEL}.json"
    return r, (json.loads(evento.read_text()) if evento.exists() else None)


def test_claude(tmp_path):
    r, ev = hook(tmp_path, entrada=json.dumps({"hook_event_name": "Stop", "session_id": "s-1", "transcript_path": "/t"}))
    assert r.stdout == ""  # lo que imprima un hook de Claude le llega a Claude
    assert (ev["agente"], ev["evento"], ev["session_id"], ev["transcript"]) == ("claude", "Stop", "s-1", "/t")


def test_gemini_responde_json(tmp_path):
    r, ev = hook(tmp_path, "gemini", entrada=json.dumps({"hook_event_name": "AfterAgent", "session_id": "g-1"}))
    assert json.loads(r.stdout) == {}
    assert (ev["agente"], ev["evento"]) == ("gemini", "AfterAgent")


def test_codex_por_argumento(tmp_path):
    _, ev = hook(tmp_path, "codex", json.dumps({"type": "agent-turn-complete", "thread-id": "c-9"}))
    assert (ev["agente"], ev["evento"], ev["session_id"]) == ("codex", "agent-turn-complete", "c-9")


def test_panel_invalido_no_escribe(tmp_path):
    r = subprocess.run(
        [sys.executable, str(REPO / "bin" / "orquesta"), "--hook"],
        input="{}",
        text=True,
        capture_output=True,
        env={"ORQUESTA_DIR": str(tmp_path), "ORQUESTA_PANE": "../../x"},
    )
    assert r.returncode == 0 and not (tmp_path / "eventos").exists()


def test_el_hook_no_carga_gtk():
    codigo = "import sys; sys.path.insert(0, 'src'); import orquesta.hooks; print('gi' in sys.modules)"
    salida = subprocess.run([sys.executable, "-c", codigo], cwd=REPO, capture_output=True, text=True).stdout.strip()
    assert salida == "False"


def test_un_error_no_corta_al_agente_y_queda_registrado(tmp_path):
    r, ev = hook(tmp_path, entrada='{"hook_event_name": "Stop"')        # JSON cortado
    assert r.returncode == 0 and ev is None
    assert "JSONDecodeError" in (tmp_path / "orquesta.log").read_text()
