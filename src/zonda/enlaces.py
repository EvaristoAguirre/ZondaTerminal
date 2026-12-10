"""Qué hacer con un enlace que viene de afuera (una nota, un repo, la salida de una terminal).

Las páginas web y los correos se abren directo. Un archivo se abre directo si es de un tipo que solo se mira (un PDF,
una imagen, un documento); si no (un .jar, un .desktop, un script…), primero se pregunta, porque abrirlo con su
programa puede ejecutar algo. Lo mismo con otros esquemas (zoommtg:, steam:…). Y lo que es código en una URL
(javascript:, data:…) no se abre nunca.
"""

import os
import re
from urllib.parse import unquote, urlsplit

DIRECTOS = {"http", "https", "mailto"}
CODIGO = {"javascript", "vbscript", "data", "blob", "filesystem", "about"}
EXT_SOLO_MIRAR = {
    *".pdf .epub .djvu .txt .md .csv .tsv .log .json .odt .ods .odp .doc .docx .xls .xlsx .ppt .pptx .rtf".split(),
    *".png .jpg .jpeg .gif .webp .svg .bmp .avif .tif .tiff .ico".split(),
    *".mp3 .wav .ogg .m4a .flac .opus .mp4 .webm .mov .ogv .mkv .avi".split(),
}
# Lo que un navegador quita antes de leer una URL: espacios y caracteres de control al principio y al final,
# y tabs y saltos de línea en cualquier lugar. Sin esto, "\x01javascript:" o "java\nscript:" pasan un filtro.
_BORDES = "".join(chr(c) for c in range(0x21))


def limpiar(url):
    """La URL como la va a leer el navegador."""
    return re.sub(r"[\t\n\r]", "", url).strip(_BORDES)


def esquema(url):
    """El esquema de la URL en minúsculas ("https", "file"…), o "" si es relativa."""
    m = re.match(r"([A-Za-z][A-Za-z0-9+.-]*):", limpiar(url))
    return m.group(1).lower() if m else ""


def es_codigo(url):
    """¿Es una URL que ejecuta código o arma una página (javascript:, data:…)?"""
    return esquema(url) in CODIGO


def que_hacer(uri):
    """Qué hacer con él: "abrir" (seguro), "preguntar" (puede ejecutar un programa) o "nada" (código en una URL)."""
    e = esquema(uri)
    if e in CODIGO:
        return "nada"
    if e in DIRECTOS:
        return "abrir"
    if e == "file":
        ruta = unquote(urlsplit(limpiar(uri)).path)
        return "abrir" if os.path.splitext(ruta)[1].lower() in EXT_SOLO_MIRAR else "preguntar"
    return "preguntar"
