from app.nlp.historical.variant_generator import generar_variantes


def test_variantes_contiene_original():
    v = generar_variantes("Bolivar")
    assert any(x["tipo"] == "original" for x in v)


def test_variantes_devuelve_lista():
    v = generar_variantes("Ciudad de Bogota")
    assert isinstance(v, list)
    assert len(v) >= 1


def test_variantes_ortograficas():
    v = generar_variantes("Mexico")
    tipos = [x["tipo"] for x in v]
    assert "original" in tipos


def test_variantes_coloniales():
    v = generar_variantes("Vuestra Merced")
    assert isinstance(v, list)


def test_variantes_vacio():
    v = generar_variantes("")
    assert len(v) == 1
    assert v[0]["tipo"] == "original"
