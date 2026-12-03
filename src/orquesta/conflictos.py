"""Marcas de conflicto de git (<<<<<<< ======= >>>>>>>): partir y volver a unir."""


def partes_conflicto(texto):
    """Parte un archivo con marcas de conflicto: cada parte es texto común (str) o un bloque (dict con "aca",
    "base", "llega", sus nombres y "crudo", el texto original con las marcas)."""
    partes, comun, bloque = [], [], None
    for linea in texto.splitlines(keepends=True):
        sin = linea.rstrip("\r\n")
        marca = sin[:7]
        if bloque is None:
            if marca == "<<<<<<<" and (len(sin) == 7 or sin[7] == " "):
                if comun:
                    partes.append("".join(comun))
                    comun = []
                bloque = {
                    "aca": [],
                    "base": [],
                    "llega": [],
                    "nombre_aca": sin[8:].strip(),
                    "nombre_llega": "",
                    "zona": "aca",
                    "crudo": [linea],
                }
            else:
                comun.append(linea)
            continue
        bloque["crudo"].append(linea)
        if marca == "|||||||" and bloque["zona"] == "aca":
            bloque["zona"] = "base"
        elif sin == "=======" and bloque["zona"] in ("aca", "base"):
            bloque["zona"] = "llega"
        elif marca == ">>>>>>>" and bloque["zona"] == "llega":
            bloque["nombre_llega"] = sin[8:].strip()
            partes.append({k: "".join(v) if isinstance(v, list) else v for k, v in bloque.items() if k != "zona"})
            bloque = None
        else:
            bloque[bloque["zona"]].append(linea)
    if bloque is not None:  # marcas sin cerrar: queda el texto como estaba
        comun += bloque["crudo"]
    if comun:
        partes.append("".join(comun))
    return partes


def unir_partes(partes):
    return "".join(p if isinstance(p, str) else p["crudo"] for p in partes)
