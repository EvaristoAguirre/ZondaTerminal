"""Modo hook: lo ejecutan los agentes en cada evento. No carga GTK, para ser rápido."""

import json
import logging
import os
import re
import subprocess
import sys
import time

from zonda.config import EVENTOS

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Modo hook: lo ejecuta el agente en cada evento. Rápido y sin imprimir nada
# (lo que imprime un hook de SessionStart/UserPromptSubmit le llega a Claude).
#   zonda --hook            Claude Code (hooks, JSON por stdin)
#   zonda --hook gemini     Gemini CLI (hooks, JSON por stdin; espera JSON en la salida)
#   zonda --hook codex JSON Codex (notify: el JSON llega como último argumento)
# ---------------------------------------------------------------------------


def modo_hook():
    agente = sys.argv[2] if len(sys.argv) > 2 else "claude"
    try:
        panel = os.environ.get("ZONDA_PANE", "")
        if not re.fullmatch(r"[0-9a-f]{8,32}", panel):
            return
        if agente == "codex":
            crudo = sys.argv[3] if len(sys.argv) > 3 else "{}"
            datos = json.loads(crudo)
            reenviar = os.environ.get("ZONDA_NOTIFY_CODEX")
            if reenviar:  # el notify que ya tenías en ~/.codex/config.toml sigue funcionando
                try:
                    subprocess.Popen(
                        json.loads(reenviar) + [crudo],
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        start_new_session=True,
                    )
                except (OSError, ValueError, TypeError):
                    pass
            info = {
                "evento": datos.get("type"),
                "session_id": datos.get("thread-id"),
                "transcript": None,
                "mensaje": None,
                "tipo": None,
            }
        else:
            datos = json.load(sys.stdin)
            info = {
                "evento": datos.get("hook_event_name"),
                "session_id": datos.get("session_id"),
                "transcript": datos.get("transcript_path"),
                "mensaje": datos.get("message"),
                "tipo": datos.get("notification_type"),
            }
        info.update(agente=agente, t=time.time())
        EVENTOS.mkdir(parents=True, exist_ok=True)
        tmp = EVENTOS / f".{panel}.tmp"
        tmp.write_text(json.dumps(info))
        tmp.replace(EVENTOS / f"{panel}.json")
    except Exception:  # un hook nunca puede cortar al agente: el problema queda en el registro
        log.exception("hook de %s", agente)
    finally:
        if agente == "gemini":
            print("{}")  # Gemini lee la salida de sus hooks como JSON


def evento_valido(info):
    """El evento que dejó un hook, solo si tiene la forma esperada: un objeto con textos (o nada) en cada campo.
    Si no, None. Los archivos de eventos los escribe un hook, pero cualquier programa tuyo podría dejar uno roto."""
    if not isinstance(info, dict):
        return None
    for clave in ("agente", "evento", "session_id", "transcript", "mensaje", "tipo"):
        if info.get(clave) is not None and not isinstance(info[clave], str):
            return None
    return info
