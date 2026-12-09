"""Temas Rústico y Brisa, modo claro / oscuro, el botón «Agregar proyecto», el manual y «Acerca de»."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apoyo import Escenario  # noqa: E402

import orquesta  # noqa: E402
from orquesta import colores, config  # noqa: E402
from orquesta.ui.gtk import Gdk, Gtk  # noqa: E402


def hexa(rgba):
    return "#" + "".join(f"{round(x * 255):02x}" for x in (rgba.red, rgba.green, rgba.blue))


def pasos(e):
    app = e.app
    p = app.proyectos[0]
    app.lista.select_row(p.fila)
    e.esperar(lambda: p.paneles and p.paneles[0].pid, "abre la terminal del proyecto")
    panel = p.paneles[0]
    ajustes = Gtk.Settings.get_default()

    e.seccion("Agregar proyecto")
    e.verificar(app.boton_agregar.get_visible(), "«Agregar proyecto» está al final de la lista")
    e.verificar(app.boton_agregar.get_parent() is app.lista.get_parent(), "en la misma columna que los proyectos")

    e.seccion("Temas")
    app.aplicar_tema("brisa")
    e.bombear(0.3)
    e.verificar(app.win.get_style_context().has_class("brisa"), "Brisa marca la ventana")
    e.verificar(hexa(panel.term.get_color_background_for_draw()) == "#15151c", "terminal con el fondo de Brisa")
    app.aplicar_tema("rustico")
    e.bombear(0.3)
    e.verificar(not app.win.get_style_context().has_class("brisa"), "Rústico la desmarca")

    e.seccion("Modo claro / oscuro")
    tema_sistema = ajustes.get_property("gtk-theme-name")
    app.alternar_modo()
    e.bombear(0.3)
    e.verificar(
        colores.MODO["actual"] == "claro" and not ajustes.get_property("gtk-application-prefer-dark-theme"), "pasa a claro"
    )
    e.verificar(
        not ajustes.get_property("gtk-theme-name").lower().endswith("-dark"),
        "usa la variante clara del tema de GTK",
        ajustes.get_property("gtk-theme-name"),
    )
    e.verificar(hexa(panel.term.get_color_background_for_draw()) == "#ffffff", "terminal clara")
    e.verificar(app.boton_modo.get_tooltip_text() == "Pasar a modo oscuro", "el botón ofrece volver")
    app.aplicar_tema("brisa")
    e.bombear(0.3)
    e.verificar(hexa(panel.term.get_color_background_for_draw()) == "#fbfbfe", "Brisa claro")
    app.guardar()
    ventana = config.leer_json(config.SESION, {})["ventana"]
    e.verificar((ventana.get("modo"), ventana.get("tema")) == ("claro", "brisa"), "se guarda en la sesión")
    app.alternar_modo()
    e.bombear(0.3)
    e.verificar(
        ajustes.get_property("gtk-theme-name") == tema_sistema and ajustes.get_property("gtk-application-prefer-dark-theme"),
        "en oscuro vuelve tu tema de GTK",
    )
    e.verificar(hexa(panel.term.get_color_background_for_draw()) == "#15151c", "terminal oscura de nuevo")
    app.aplicar_tema("rustico")

    e.seccion("Manual y «Acerca de»")
    menu = next(b for b in app.cabecera.get_children() if isinstance(b, Gtk.MenuButton)).get_popup()
    textos = [i.get_label() for i in menu.get_children() if isinstance(i, Gtk.MenuItem) and i.get_label()]
    e.verificar("Manual de uso   (F1)" in textos and "Acerca de Orquesta" in textos, "están en el menú ☰", textos[-2:])
    tecla = Gdk.Event.new(Gdk.EventType.KEY_PRESS)
    tecla.keyval, tecla.state, tecla.window = Gdk.KEY_F1, 0, app.win.get_window()
    app.win.emit("key-press-event", tecla)
    e.bombear(0.3)
    manual = getattr(app, "ventana_manual", None)
    e.verificar(manual is not None and manual.win.get_visible(), "F1 abre el manual")
    if manual and getattr(manual, "web", None):
        e.esperar(lambda: not manual.web.is_loading(), "el manual termina de cargar")
        e.verificar((manual.web.get_uri() or "").startswith("file://"), "carga desde su carpeta (así se ven las capturas)")
    e.verificar(app.abrir_manual() is manual, "F1 otra vez no abre otra ventana: trae la misma")
    manual.win.destroy()
    e.bombear(0.2)
    e.verificar(app.ventana_manual is None, "al cerrarlo se olvida")
    acerca = app.acerca_de()
    e.esperar(lambda: "buscando" not in acerca.texto(), "las versiones de los agentes")
    e.verificar(f"Orquesta: {orquesta.__version__}" in acerca.texto(), "«Acerca de» dice la versión", orquesta.__version__)
    acerca.d.destroy()


sys.exit(Escenario().correr(pasos))
