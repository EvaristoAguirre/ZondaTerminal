"""Comandos personalizados en la interfaz: el submenú «Comandos» (clic derecho en una terminal, o el ⋮ del panel) y la
ventana para editarlos, como la de Terminator."""

from zonda import comandos
from zonda.textos import plural
from zonda.ui.gtk import Gtk, Pango

ACTIVO, NOMBRE, COMANDO, CARPETAS = range(4)


def menu_comandos(panel):
    """El submenú con tus comandos (con sus carpetas), y al final «Editar comandos…»."""
    menu = Gtk.Menu()
    arbol = comandos.arbol(comandos.cargar())

    def llenar(destino, nivel):
        for tipo, nombre, contenido in nivel:
            item = Gtk.MenuItem(label=nombre, use_underline=False)
            if tipo == "carpeta":
                sub = Gtk.Menu()
                llenar(sub, contenido)
                item.set_submenu(sub)
            else:
                item.set_tooltip_text(contenido["comando"])
                item.connect("activate", lambda _i, c=contenido: ejecutar(panel, c))
            destino.append(item)

    llenar(menu, arbol)
    if not arbol:
        vacio = Gtk.MenuItem(label="Todavía no tienes comandos")
        vacio.set_sensitive(False)
        menu.append(vacio)
    menu.append(Gtk.SeparatorMenuItem())
    editar = Gtk.MenuItem(label="Editar comandos…")
    editar.connect("activate", lambda *_: VentanaComandos(panel.app))
    menu.append(editar)
    menu.show_all()
    return menu


def ejecutar(panel, comando):
    """Escribe el comando en la terminal del panel, con Enter (como Terminator). En el panel de un agente o de un
    comando (npm run dev…) se escribiría en el programa que corre ahí: en ese caso abre una terminal abajo y lo corre
    en ella."""
    if panel.tipo == "terminal" and panel.pid:
        panel.term.feed_child(comandos.para_escribir(comando["comando"]).encode())
        panel.enfocar()
        return panel
    return panel.proyecto.agregar_panel("", "v", junto_a=panel, inicial=comando["comando"])


class VentanaComandos:
    """Editar tus comandos. Como en Terminator, los cambios valen al pulsar «Aceptar»."""

    def __init__(self, app):
        self.app = app
        d = self.d = Gtk.Dialog(title="Comandos personalizados", transient_for=app.win, modal=True)
        d.set_default_size(760, 460)
        caja = d.get_content_area()
        caja.set_spacing(8)
        caja.set_border_width(12)
        ayuda = Gtk.Label(
            label="Atajos a lo que escribes seguido. Aparecen con clic derecho en una terminal y se escriben en ella, "
            "con Enter. Usa «/» en el nombre para agruparlos en submenús: deploy/producción.",
            wrap=True,
            xalign=0,
        )
        ayuda.get_style_context().add_class("info-git")
        caja.pack_start(ayuda, False, False, 0)

        self.modelo = Gtk.ListStore(bool, str, str, bool)
        for c in comandos.cargar():
            self.modelo.append([c["activo"], c["nombre"], c["comando"], c["carpetas"]])
        self.vista = Gtk.TreeView(model=self.modelo, reorderable=True)
        activo = Gtk.CellRendererToggle()
        activo.connect("toggled", self._alternar)
        self.vista.append_column(Gtk.TreeViewColumn("Activo", activo, active=ACTIVO))
        nombre = Gtk.TreeViewColumn("Nombre", Gtk.CellRendererText(), text=NOMBRE)
        nombre.set_resizable(True)
        nombre.set_min_width(170)
        self.vista.append_column(nombre)
        texto = Gtk.CellRendererText(family="monospace", ellipsize=Pango.EllipsizeMode.END)
        self.vista.append_column(Gtk.TreeViewColumn("Comando", texto, text=COMANDO))
        self.vista.connect("row-activated", lambda *_: self._editar())
        desliza = Gtk.ScrolledWindow(hexpand=True, vexpand=True)
        desliza.set_shadow_type(Gtk.ShadowType.IN)
        desliza.add(self.vista)

        botones = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        for texto_boton, fn in (
            ("Al principio", lambda *_: self._mover("principio")),
            ("Subir", lambda *_: self._mover(-1)),
            ("Bajar", lambda *_: self._mover(1)),
            ("Al final", lambda *_: self._mover("final")),
            (None, None),
            ("Nuevo…", lambda *_: self._editar(nuevo=True)),
            ("Editar…", lambda *_: self._editar()),
            ("Borrar", lambda *_: self._borrar()),
        ):
            if texto_boton is None:
                botones.pack_start(Gtk.Separator(margin_top=4, margin_bottom=4), False, False, 0)
                continue
            b = Gtk.Button(label=texto_boton)
            b.connect("clicked", fn)
            botones.pack_start(b, False, False, 0)
        if comandos.TERMINATOR.is_file():
            traer = Gtk.Button(label="Traer de Terminator")
            traer.set_tooltip_text("Suma los comandos de Terminator que todavía no tengas")
            traer.connect("clicked", lambda *_: self._traer())
            botones.pack_end(traer, False, False, 0)
        fila = Gtk.Box(spacing=8)
        fila.pack_start(desliza, True, True, 0)
        fila.pack_start(botones, False, False, 0)
        caja.pack_start(fila, True, True, 0)
        self.estado = Gtk.Label(xalign=0)
        self.estado.get_style_context().add_class("info-git")
        caja.pack_start(self.estado, False, False, 0)

        d.add_button("Cancelar", Gtk.ResponseType.CANCEL)
        d.add_button("Aceptar", Gtk.ResponseType.OK).get_style_context().add_class("suggested-action")
        d.set_default_response(Gtk.ResponseType.OK)
        d.connect("response", self._respuesta)
        d.show_all()

    def lista(self):
        return [comandos.nuevo(f[NOMBRE], f[COMANDO], f[ACTIVO], f[CARPETAS]) for f in self.modelo]

    def _seleccion(self):
        return self.vista.get_selection().get_selected()[1]

    def _alternar(self, _celda, ruta):
        self.modelo[ruta][ACTIVO] = not self.modelo[ruta][ACTIVO]

    def _mover(self, a_donde):
        it = self._seleccion()
        if not it:
            return
        if a_donde == "principio":
            self.modelo.move_after(it, None)
        elif a_donde == "final":
            self.modelo.move_before(it, None)
        elif a_donde == -1:
            anterior = self.modelo.iter_previous(it)
            if anterior:
                self.modelo.move_before(it, anterior)
        else:
            siguiente = self.modelo.iter_next(it)
            if siguiente:
                self.modelo.move_after(it, siguiente)
        self.vista.scroll_to_cell(self.modelo.get_path(it), None, False, 0, 0)

    def _borrar(self):
        it = self._seleccion()
        if it:
            self.modelo.remove(it)

    def _traer(self):
        lista = self.lista()
        n = comandos.importar_de_terminator(lista)
        for c in lista[len(lista) - n :]:
            self.modelo.append([c["activo"], c["nombre"], c["comando"], c["carpetas"]])
        self.estado.set_text(f"Se sumaron {plural(n, 'comando')} de Terminator." if n else "Ya tenías todos los de Terminator.")

    def _editar(self, nuevo=False):
        it = None if nuevo else self._seleccion()
        if not nuevo and not it:
            return
        fila = self.modelo[it] if it else [True, "", "", True]
        d = Gtk.Dialog(title="Nuevo comando" if nuevo else "Editar comando", transient_for=self.d, modal=True)
        grilla = Gtk.Grid(row_spacing=8, column_spacing=10, margin=12)
        nombre = Gtk.Entry(text=fila[NOMBRE], activates_default=True, placeholder_text="deploy/producción", width_chars=40)
        comando = Gtk.Entry(text=fila[COMANDO], activates_default=True, placeholder_text="ssh servidor 'cd app && git pull'")
        comando.get_style_context().add_class("monospace")
        activo = Gtk.CheckButton(label="Activo (aparece en el menú)", active=fila[ACTIVO])
        carpetas = Gtk.CheckButton(label="La «/» del nombre arma submenús", active=fila[CARPETAS])
        for i, (titulo, w) in enumerate((("Nombre", nombre), ("Comando", comando), ("", activo), ("", carpetas))):
            grilla.attach(Gtk.Label(label=titulo, xalign=1), 0, i, 1, 1)
            grilla.attach(w, 1, i, 1, 1)
        d.get_content_area().add(grilla)
        d.add_button("Cancelar", Gtk.ResponseType.CANCEL)
        ok = d.add_button("Guardar", Gtk.ResponseType.OK)
        ok.get_style_context().add_class("suggested-action")
        d.set_default_response(Gtk.ResponseType.OK)

        def validar(*_):
            ok.set_sensitive(bool(nombre.get_text().strip() and comando.get_text().strip()))

        nombre.connect("changed", validar)
        comando.connect("changed", validar)
        validar()
        d.show_all()
        if d.run() == Gtk.ResponseType.OK:
            valores = [activo.get_active(), nombre.get_text().strip(), comando.get_text().strip(), carpetas.get_active()]
            if it:
                self.modelo[it] = valores
            else:
                elegida = self._seleccion()
                it = self.modelo.insert_after(elegida, valores) if elegida else self.modelo.append(valores)
                self.vista.get_selection().select_iter(it)
        d.destroy()

    def _respuesta(self, d, respuesta):
        if respuesta == Gtk.ResponseType.OK:
            comandos.guardar(self.lista())
        d.destroy()
