"""Git desde la interfaz: detalle de commit, acciones, ramas, conflictos, guardar aparte y «Explícame»."""

import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apoyo import Escenario  # noqa: E402

from orquesta import git as g  # noqa: E402
from orquesta.conflictos import partes_conflicto  # noqa: E402
from orquesta.ui.gtk import Gtk  # noqa: E402

REPO = sys.argv[1]
MERGE_HEAD = os.path.join(REPO, ".git", "MERGE_HEAD")


def sh(*cmd):
    return subprocess.run(["git", "-C", REPO, *cmd], capture_output=True, text=True).stdout.strip()


def leer(rel):
    with open(os.path.join(REPO, rel)) as f:
        return f.read()


def escribir(rel, texto):
    with open(os.path.join(REPO, rel), "w") as f:
        f.write(texto)


def pasos(e):
    app = e.app
    p, ex = app.proyectos[0], app.explorador
    acc = p.acciones
    app.lista.select_row(p.fila)
    app.boton_explorador.set_active(True)
    ex.paginas.set_visible_child_name("git")
    e.esperar(lambda: ex.commits_por_linea, "se dibuja el historial")

    e.seccion("Detalle de un commit")
    p.mostrar_commit(sh("rev-parse", "--short", "feature/x"))
    e.bombear(0.5)
    e.verificar(p.vistas.get_visible_child_name() == "commit", "se abre la vista del commit")
    e.verificar([f.archivo["ruta"] for f in p.vista_commit.lista.get_children()] == ["x.txt"], "muestra sus archivos")
    p.mostrar_vista("terminales")

    e.seccion("Acciones sobre commits")

    def llenar_rama(d):
        e.widgets(d, Gtk.Entry)[0].set_text("desde-b")
        e.widgets(d, Gtk.CheckButton)[0].set_active(False)
        d.response(Gtk.ResponseType.OK)

    e.manejadores.append(("Crear una rama", llenar_rama))
    acc.crear_rama(acc.info(sh("log", "--format=%h", "--grep", "archivo b", "-n", "1", "main")))
    e.esperar_git()
    e.verificar(
        bool(sh("rev-parse", "--verify", "--quiet", "desde-b")) and sh("branch", "--show-current") == "main",
        "rama desde un commit, sin cambiarse",
    )
    acc.cherry_pick(acc.info("solita"))
    e.esperar_git()
    e.verificar(sh("log", "-1", "--format=%s") == "feat: solita", "cherry-pick")
    acc.revertir(acc.info(sh("log", "--format=%h", "--grep", "archivo c", "-n", "1", "main")))
    e.esperar_git()
    e.verificar(not os.path.exists(os.path.join(REPO, "c.txt")), "revert")

    def llenar_tag(d):
        entradas = e.widgets(d, Gtk.Entry)
        entradas[0].set_text("v1.0")
        entradas[1].set_text("Primera versión")
        d.response(Gtk.ResponseType.OK)

    e.manejadores.append(("Poner un tag", llenar_tag))
    acc.poner_tag(acc.info("HEAD"))
    e.esperar_git()
    e.verificar(sh("cat-file", "-t", "v1.0") == "tag", "tag con mensaje")

    e.seccion("Ramas y conflictos")
    acc.fusionar_rama("feature/x")
    e.esperar_git()
    e.verificar(len(sh("log", "-1", "--format=%p").split()) == 2, "fusionar crea un commit de merge")
    antes = sh("rev-parse", "HEAD")
    e.respuestas += [Gtk.ResponseType.OK, Gtk.ResponseType.CANCEL]  # ¿fusionar? sí — conflicto: cancelar
    acc.fusionar_rama("choque")
    e.esperar_git()
    e.verificar(sh("rev-parse", "HEAD") == antes and not os.path.exists(MERGE_HEAD), "«Cancelar» deja todo como estaba")
    e.respuestas += [Gtk.ResponseType.OK, 1]  # … y ahora «Resolverlos»
    acc.fusionar_rama("choque")
    e.esperar_git()
    e.esperar(lambda: p.revisor and p.revisor.aviso_conflicto.get_visible(), "aparece el aviso de conflicto")
    rv = p.revisor
    e.verificar(os.path.exists(MERGE_HEAD) and p.vistas.get_visible_child_name() == "cambios", "queda a medias y se abre Cambios")
    e.verificar(
        "Fusión a medias" in rv.lbl_conflicto.get_text() and not rv.btn_terminar.get_sensitive(),
        "el aviso explica y no deja terminar todavía",
        rv.lbl_conflicto.get_text(),
    )
    rv.lista.select_row(next(f for f in rv.lista.get_children() if f.archivo["ruta"] == "a.txt"))
    e.bombear(0.4)
    botones = [b.get_label() for b in e.widgets(rv.vista, Gtk.Button)]
    e.verificar(botones == ["◀ Lo de acá", "Lo que llega ▶", "Ambos"], "cada parte en conflicto tiene sus botones", botones)
    i = next(i for i, x in enumerate(partes_conflicto(leer("a.txt"))) if isinstance(x, dict))
    rv._elegir_bloque("a.txt", i, "llega")
    e.bombear(0.5)
    e.verificar(leer("a.txt") == "linea de choque\n" and not g.en_conflicto(REPO), "«Lo que llega» resuelve y lo marca")
    e.verificar(rv.btn_terminar.get_sensitive(), "ahora se puede terminar")
    rv._terminar()
    e.esperar_git()
    e.verificar(
        not os.path.exists(MERGE_HEAD) and sh("log", "-1", "--format=%s").startswith("Merge branch 'choque'"),
        "«Terminar la fusión» crea el commit",
    )

    e.seccion("Guardar aparte")
    p.mostrar_vista("terminales")
    escribir("a.txt", "sin commitear\n")
    escribir("nuevo.txt", "nuevo\n")

    def nombrar(d):
        e.widgets(d, Gtk.Entry)[0].set_text("a medias")
        d.response(Gtk.ResponseType.OK)

    e.manejadores.append(("Guardar aparte", nombrar))
    acc.guardar_aparte()
    e.esperar_git()
    e.verificar(
        "On main: a medias" in sh("stash", "list") and sh("status", "--porcelain") == "", "guarda y deja la carpeta limpia"
    )
    ex.actualizar()
    e.esperar(lambda: ex.expansor_guardados.get_label() == "Guardados aparte (1)", "el explorador lo lista")
    acc.recuperar(g.guardados_git(REPO)[0], quitar=True)
    e.esperar_git()
    e.verificar(
        leer("a.txt") == "sin commitear\n" and os.path.exists(os.path.join(REPO, "nuevo.txt")) and sh("stash", "list") == "",
        "«Recuperar» lo devuelve y lo saca de la lista",
    )
    sh("add", "-A")
    sh("commit", "-qm", "wip")

    e.seccion("Explícame")
    v = acc.explicar(ref="feature/x")
    e.esperar(lambda: v.salida, "el agente responde")
    with open(os.environ["FAKE_OUT"] + ".prompt") as f:
        prompt = f.read()
    e.verificar("Explícame este commit" in prompt and "+x2" in prompt, "le pasa el commit con su diff")
    v.d.destroy()

    e.seccion("Renombrar, borrar y reset")

    def renombrar(d):
        e.widgets(d, Gtk.Entry)[0].set_text("vieja-2")
        d.response(Gtk.ResponseType.OK)

    e.manejadores.append(("Renombrar «vieja»", renombrar))
    acc.renombrar_rama("vieja")
    e.esperar_git()
    e.verificar(sh("branch", "--list", "vieja-2") != "", "renombrar")
    acc.borrar_rama("vieja-2")
    e.esperar_git()
    e.verificar(sh("branch", "--list", "vieja-2") == "", "borrar una rama ya fusionada")
    n = len(e.dialogos)
    acc.borrar_rama("main")
    e.verificar(any("Es la rama en la que estás" in t for t in e.dialogos_desde(n)), "no deja borrar la rama actual")
    destino = sh("rev-parse", "--short", "HEAD~1")
    e.manejadores.append(("Llevar la rama", lambda d: d.response(Gtk.ResponseType.OK)))
    acc.reset(acc.info(destino))
    e.esperar_git()
    e.verificar(
        sh("rev-parse", "--short", "HEAD") == destino and sh("status", "--porcelain") != "",
        "reset (mixto): la rama vuelve atrás y los cambios quedan en la carpeta",
    )


sys.exit(Escenario().correr(pasos))
