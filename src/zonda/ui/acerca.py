"""«Acerca de Zonda»: la versión, con qué está hecha, qué agentes encontró y dónde están tus datos.

«Copiar información» deja todo en el portapapeles: es lo que sirve pegar al reportar un problema.
"""

import platform
import subprocess
import threading

import zonda
from zonda import ICONO, NOMBRE
from zonda.agentes import AGENTES, ruta_agente
from zonda.config import DIR
from zonda.textos import bonita
from zonda.ui.gtk import Gdk, GdkPixbuf, GLib, Gtk, Vte, WebKit2


def version_de(argv):
    """La primera línea de `programa --version`, o None si no está o no contesta."""
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=8, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None
    lineas = (r.stdout or r.stderr).strip().splitlines()
    return lineas[0].strip() if r.returncode == 0 and lineas else None


def componentes():
    """Lo que usa Zonda, con su versión (los agentes van aparte: tardan en contestar)."""

    def v(lib):
        return f"{lib.get_major_version()}.{lib.get_minor_version()}.{lib.get_micro_version()}"

    git = version_de(["git", "--version"])
    return [
        (NOMBRE, zonda.__version__),
        ("Python", platform.python_version()),
        ("GTK", v(Gtk)),
        ("VTE", v(Vte)),
        ("WebKitGTK", v(WebKit2) if WebKit2 else "no está (las notas se abren para editar)"),
        ("git", git.replace("git version ", "") if git else "no está"),
    ]


class VentanaAcerca:
    def __init__(self, app):
        self.app = app
        d = self.d = Gtk.Dialog(title=f"Acerca de {NOMBRE}", transient_for=app.win, modal=True)
        d.set_default_size(460, -1)
        caja = d.get_content_area()
        caja.set_spacing(6)
        caja.set_border_width(18)
        icono = Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size(str(ICONO), 96, 96))
        icono.set_pixel_size(72)
        nombre = Gtk.Label()
        nombre.set_markup(f"<span size='xx-large' weight='bold'>{NOMBRE}</span>")
        version = Gtk.Label(label=f"Versión {zonda.__version__}")
        version.get_style_context().add_class("info-git")
        descripcion = Gtk.Label(
            label="Tus proyectos, cada uno con sus terminales y su agente de código\n"
            "(Claude Code, Codex o Gemini CLI), siempre como los dejaste.",
            justify=Gtk.Justification.CENTER,
            wrap=True,
            margin_top=6,
            margin_bottom=10,
        )
        for w in (icono, nombre, version, descripcion):
            caja.pack_start(w, False, False, 0)

        self.grilla = Gtk.Grid(row_spacing=4, column_spacing=16, halign=Gtk.Align.CENTER, margin_bottom=6)
        self.filas = []
        for titulo, valor in componentes():
            self._fila(titulo, valor)
        self.agentes = {}
        for clave, a in AGENTES.items():
            self.agentes[clave] = self._fila(a["largo"], "buscando…" if ruta_agente(clave) else "no instalado")
        self._fila("Tus datos", bonita(DIR))
        self._fila("Registro", bonita(DIR / "zonda.log"))
        caja.pack_start(Gtk.Separator(margin_bottom=6), False, False, 0)
        caja.pack_start(self.grilla, False, False, 0)

        copiar = d.add_button("Copiar información", 1)
        copiar.set_tooltip_text("Copia todo esto: sirve pegarlo si reportas un problema")
        d.add_button("Manual de uso", 2)
        d.add_button("Cerrar", Gtk.ResponseType.CLOSE)
        d.connect("response", self._respuesta)
        d.show_all()
        threading.Thread(target=self._versiones_agentes, daemon=True).start()

    def _fila(self, titulo, valor):
        i = len(self.filas)
        izq = Gtk.Label(label=titulo, xalign=1)
        izq.get_style_context().add_class("info-git")
        der = Gtk.Label(label=valor, xalign=0, selectable=True)
        self.grilla.attach(izq, 0, i, 1, 1)
        self.grilla.attach(der, 1, i, 1, 1)
        self.filas.append((titulo, der))
        return der

    def _versiones_agentes(self):
        for clave in AGENTES:
            ruta = ruta_agente(clave)
            if ruta:
                version = version_de([ruta, "--version"]) or "instalado (no dijo su versión)"
                GLib.idle_add(self.agentes[clave].set_text, version)

    def texto(self):
        return "\n".join(f"{titulo}: {etiqueta.get_text()}" for titulo, etiqueta in self.filas)

    def _respuesta(self, d, respuesta):
        if respuesta == 1:
            Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(self.texto(), -1)
            return
        d.destroy()
        if respuesta == 2:
            self.app.abrir_manual()
