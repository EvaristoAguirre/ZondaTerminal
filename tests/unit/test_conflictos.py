from orquesta.conflictos import partes_conflicto, unir_partes

CON_DOS = (
    "inicio\n"
    "<<<<<<< HEAD\nmío\n=======\nsuyo\n>>>>>>> rama\n"
    "medio\n"
    "<<<<<<< HEAD\nx\n||||||| base\nviejo\n=======\ny\n>>>>>>> rama\n"
    "fin\n"
)


def bloques(partes):
    return [p for p in partes if isinstance(p, dict)]


def test_encuentra_los_bloques_y_sus_lados():
    b = bloques(partes_conflicto(CON_DOS))
    assert len(b) == 2
    assert (b[0]["aca"], b[0]["llega"], b[0]["nombre_aca"], b[0]["nombre_llega"]) == ("mío\n", "suyo\n", "HEAD", "rama")
    assert b[1]["base"] == "viejo\n"          # formato diff3: con la versión de antes


def test_unir_sin_tocar_devuelve_lo_mismo():
    assert unir_partes(partes_conflicto(CON_DOS)) == CON_DOS


def test_elegir_un_lado():
    partes = partes_conflicto(CON_DOS)
    i = next(i for i, p in enumerate(partes) if isinstance(p, dict))
    partes[i] = partes[i]["llega"]
    texto = unir_partes(partes)
    assert texto.startswith("inicio\nsuyo\nmedio\n<<<<<<< HEAD")
    assert len(bloques(partes_conflicto(texto))) == 1


def test_marcas_sin_cerrar_quedan_como_estaban():
    roto = "a\n<<<<<<< HEAD\nsin cerrar\n=======\n"
    partes = partes_conflicto(roto)
    assert bloques(partes) == []
    assert unir_partes(partes) == roto


def test_conserva_finales_de_linea_windows():
    texto = "a\r\n<<<<<<< HEAD\r\nmío\r\n=======\r\nsuyo\r\n>>>>>>> otra\r\nb\r\n"
    partes = partes_conflicto(texto)
    assert bloques(partes)[0]["aca"] == "mío\r\n"
    assert unir_partes(partes) == texto
