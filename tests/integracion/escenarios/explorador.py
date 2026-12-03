"""El explorador: árbol de archivos con los colores de git, íconos, carpetas, y la pestaña Git."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apoyo import Escenario  # noqa: E402

REPO = sys.argv[1]


def filas(modelo, padre=None):
    it = modelo.iter_children(padre)
    out = {}
    while it:
        if modelo[it][6]:
            out[modelo[it][6]] = modelo[it]
        it = modelo.iter_next(it)
    return out


def pasos(e):
    app = e.app
    p, ex = app.proyectos[0], app.explorador
    app.lista.select_row(p.fila)
    app.boton_explorador.set_active(True)
    ex.paginas.set_visible_child_name("archivos")
    ex.actualizar()
    e.esperar(lambda: len(ex.modelo) > 0, "se llena el árbol")

    e.seccion("Archivos")
    raiz = filas(ex.modelo)
    e.verificar(list(raiz)[:2] == ["node_modules", "src"], "carpetas primero, en orden", list(raiz))
    e.verificar("alpha='45%'" in raiz["node_modules"][1], "lo ignorado se ve tenue")
    e.verificar("M" in raiz["a.txt"][5], "un archivo cambiado lleva M", raiz["a.txt"][5])
    e.verificar("U" in raiz["nuevo.txt"][5], "uno nuevo lleva U", raiz["nuevo.txt"][5])
    e.verificar(type(raiz["src"][0]).__name__ in ("Pixbuf", "ThemedIcon"), "cada fila tiene ícono")
    ex.arbol.expand_row(ex.modelo.get_path(raiz["src"].iter), False)
    e.bombear(0.3)
    e.verificar(list(filas(ex.modelo, raiz["src"].iter)) == ["main.py"], "abrir una carpeta muestra su contenido")

    e.seccion("Refresco de los colores (en segundo plano)")
    with open(os.path.join(REPO, "b.txt"), "a") as f:
        f.write("cambio\n")
    ex.refrescar_estados()
    e.esperar(lambda: "M" in filas(ex.modelo)["b.txt"][5], "b.txt pasa a M sin recargar el árbol")

    e.seccion("Pestaña Git")
    ex.paginas.set_visible_child_name("git")
    ex.actualizar()
    e.esperar(lambda: ex.commits_por_linea, "se dibuja el historial")
    ramas = [f.rama for f in ex.lista_ramas.get_children() if hasattr(f, "rama")]
    e.verificar({"main", "feature/y"} <= set(ramas), "lista las ramas", ramas)
    e.verificar("cambios sin commitear" in ex.lbl_rama.get_text(), "cuenta lo que falta commitear", ex.lbl_rama.get_text())


sys.exit(Escenario().correr(pasos))
