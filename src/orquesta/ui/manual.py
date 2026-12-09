"""El manual de uso dentro de la app (☰ → Manual de uso, o F1).

Es el Markdown de orquesta/manual/manual.md, dibujado con el mismo motor que las notas del Vault, con el tema y el
modo (claro u oscuro) de la app. El mismo archivo se lee bien en GitHub.
"""

import logging
from pathlib import Path

from orquesta.archivos import leer_texto
from orquesta.colores import MODO, color_notas, tono_css
from orquesta.notas.boveda import Boveda
from orquesta.notas.markdown import CSS_NOTA, Markdown
from orquesta.ui.gtk import Gdk, Gtk, WebKit2

log = logging.getLogger(__name__)

CARPETA = Path(__file__).resolve().parent.parent / "manual"
ARCHIVO = CARPETA / "manual.md"
CSS_MANUAL = """
article { max-width: 920px; }
article img { display:block; max-width:100%; margin:14px auto 6px auto; }  /* las capturas ya traen su sombra */
article img + em, article img + br + em { display:block; text-align:center; color:var(--tenue); font-size:.9em; }
kbd { font-family:MONO, monospace; font-size:.85em; padding:1px 6px; border:1px solid var(--borde);
      border-bottom-width:2px; background:var(--caja); }
"""


def html_manual():
    """El manual como página HTML completa."""
    boveda = Boveda(str(CARPETA))
    boveda.i = boveda.escanear()
    cuerpo = Markdown(boveda, ARCHIVO.name).documento(leer_texto(ARCHIVO))
    estilo = (CSS_NOTA + CSS_MANUAL).replace("MONO", "monospace").replace("--fondo:#1b1b22", "--fondo:" + color_notas())
    return (
        f'<!doctype html><html data-modo="{MODO["actual"]}"><head><meta charset="utf-8">'
        f"<style>{tono_css(estilo)}</style></head><body><article>{cuerpo}</article></body></html>"
    )


class VentanaManual:
    def __init__(self, app):
        self.app = app
        w = self.win = Gtk.Window(title="Manual de Orquesta", transient_for=app.win, default_width=1020, default_height=800)
        w.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        w.connect("destroy", lambda *_: setattr(app, "ventana_manual", None))
        if WebKit2 is None:
            aviso = Gtk.Label(label=f"Para ver el manual acá hace falta WebKitGTK.\nEstá en:\n{ARCHIVO}", selectable=True)
            w.add(aviso)
        else:
            self.web = WebKit2.WebView()
            self.web.connect("decide-policy", self._politica)
            w.add(self.web)
            self.mostrar()
        w.show_all()

    def mostrar(self):
        """Vuelve a dibujar el manual (por ejemplo, si cambiaste el tema o el modo)."""
        if WebKit2 is None:
            return
        fondo = Gdk.RGBA()
        fondo.parse(color_notas())
        self.web.set_background_color(fondo)
        self.web.load_html(html_manual(), CARPETA.as_uri() + "/")

    def _politica(self, web, decision, tipo):
        """Los links de afuera (http, mailto) se abren en tu navegador; los de adentro (#sección) los maneja la página."""
        if tipo != WebKit2.PolicyDecisionType.NAVIGATION_ACTION:
            return False
        uri = decision.get_navigation_action().get_request().get_uri() or ""
        if uri.startswith(("http://", "https://", "mailto:")):
            decision.ignore()
            try:
                Gtk.show_uri_on_window(self.win, uri, Gtk.get_current_event_time())
            except Exception:  # sin navegador configurado: no hay nada más que hacer
                log.warning("no pude abrir %s", uri, exc_info=True)
            return True
        return False
