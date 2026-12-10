"""☰ → Opciones: un comando restaurado que espera un Enter, y dejar de guardar lo que muestra cada terminal."""

import os
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apoyo import Escenario  # noqa: E402

from zonda.config import OPCIONES, SCROLL, SESION, leer_json  # noqa: E402
from zonda.ui.gtk import Gdk, Gtk, Vte  # noqa: E402
from zonda.ui.panel import PENDIENTE  # noqa: E402


def texto(panel):
    return panel.term.get_text_format(Vte.Format.TEXT) or ""


def pasos(e):
    app = e.app
    p = app.proyectos[0]
    app.lista.select_row(p.fila)
    e.esperar(lambda: p.paneles and PENDIENTE in texto(p.paneles[0]), "abre el panel del comando")
    panel = p.paneles[0]

    e.seccion("Un comando restaurado espera un Enter")
    e.verificar(not OPCIONES["correr_comandos"], "la opción está apagada (así quedó en la sesión)")
    e.bombear(1.5)
    e.verificar(panel.pid is None and "corrio-42" not in texto(panel), "no corre solo al abrir", texto(panel)[-200:])
    e.verificar("echo corrio-$((40+2))" in texto(panel), "muestra qué va a correr")
    tecla = Gdk.Event.new(Gdk.EventType.KEY_PRESS)
    tecla.keyval, tecla.state, tecla.window = Gdk.KEY_Return, 0, app.win.get_window()
    panel.term.emit("key-press-event", tecla)
    e.esperar(lambda: "corrio-42" in texto(panel), "con Enter corre", 10)

    e.seccion("Las pantallas guardadas son solo tuyas")
    panel.guardar_pantalla(forzar=True)
    archivo = SCROLL / f"{panel.id}.txt"
    e.verificar(archivo.is_file(), "se guardó lo que muestra la terminal")
    e.verificar(stat.S_IMODE(SCROLL.stat().st_mode) == 0o700, "su carpeta es 0700", oct(SCROLL.stat().st_mode))
    e.verificar(stat.S_IMODE(archivo.stat().st_mode) == 0o600, "y el archivo 0600", oct(archivo.stat().st_mode))
    e.verificar(PENDIENTE not in archivo.read_text(), "sin la línea de «Enter para correr»")

    e.seccion("Dejar de guardar lo que muestra cada terminal")
    menu = next(b for b in app.cabecera.get_children() if isinstance(b, Gtk.MenuButton)).get_popup()
    sub = next(i for i in menu.get_children() if i.get_label() == "Opciones").get_submenu()
    items = {i.get_label(): i for i in sub.get_children()}
    e.verificar(
        set(items)
        == {
            "Guardar lo que muestra cada terminal",
            "Al abrir, volver a correr los comandos de los paneles",
            "Cargar las imágenes de internet en las notas",
        },
        "están las tres opciones en ☰ → Opciones",
        list(items),
    )
    antes = len(e.dialogos)
    items["Guardar lo que muestra cada terminal"].set_active(False)
    e.bombear(0.3)
    e.verificar(any("Dejar de guardar" in (t or "") for t in e.dialogos_desde(antes)), "primero pregunta")
    e.verificar(not OPCIONES["guardar_pantallas"] and not archivo.exists(), "y borra lo que estaba guardado")
    panel.guardar_pantalla(forzar=True)
    e.verificar(not archivo.exists(), "ya no se guarda")
    app.guardar()
    guardadas = leer_json(SESION, {})["ventana"]["opciones"]
    e.verificar(
        guardadas == {"guardar_pantallas": False, "correr_comandos": False, "imagenes_remotas": True},
        "las opciones quedan en la sesión",
        guardadas,
    )


sys.exit(Escenario().correr(pasos))
