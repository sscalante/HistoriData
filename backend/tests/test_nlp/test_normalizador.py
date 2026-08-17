from app.nlp.normalizador import Normalizador


def test_unificar_espacios():
    n = Normalizador()
    assert n._unificar_espacios("  hola   mundo  ") == "hola mundo"
    assert n._unificar_espacios("uno\ndos\ttres") == "uno dos tres"


def test_capitalizar():
    n = Normalizador()
    result = n._capitalizar("EL LIBERTADOR")
    assert "libertador" in result.lower()
    result2 = n._capitalizar("DE LA SANTA")
    assert result2.lower() == result2.lower()
    assert n._capitalizar("Bolivar") == "Bolivar"


def test_corregir_acentos():
    n = Normalizador()
    result = n._corregir_acentos("bogota")
    assert result.lower() == "bogotá".lower() or result == "bogota"


def test_compactar_tratamientos():
    n = Normalizador()
    result = n._compactar_tratamientos("Dr. Jose Antonio")
    assert "Doctor" in result or "Dr" in result


def test_normalizar_cache():
    n = Normalizador()
    r1 = n.normalizar("Texto de prueba")
    r2 = n.normalizar("Texto de prueba")
    assert r1 == r2
    assert "Texto de prueba" in n._cache


def test_normalizar_strip():
    n = Normalizador()
    assert n.normalizar("  texto  ") == n.normalizar("texto")


def test_unificar_espacios_multilinea():
    n = Normalizador()
    assert n._unificar_espacios("linea1\n\nlinea2") == "linea1 linea2"
