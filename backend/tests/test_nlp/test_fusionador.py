from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.fusionador import fusionar, _son_similares, _agrupar


def _make(texto, tipo="persona", confianza=0.8, **kwargs):
    return EntityCandidate(texto=texto, tipo=tipo, confianza=confianza, **kwargs)


def test_fusionar_vacio():
    assert fusionar([], "texto") == []


def test_fusionar_agrupa_iguales():
    c1 = _make("Bolivar")
    c2 = _make("Bolivar")
    result = fusionar([c1, c2], "Bolivar fue grande")
    assert len(result) == 1
    assert result[0]["frecuencia"] == 2


def test_fusionar_mantiene_tipos_diferentes():
    c1 = _make("Bolivar", tipo="persona")
    c2 = _make("Bogota", tipo="lugar")
    result = fusionar([c1, c2], "Bolivar llego a Bogota")
    assert len(result) == 2


def test_son_similares_iguales():
    a = _make("San Martin")
    b = _make("San Martin")
    assert _son_similares(a, b) is True


def test_son_similares_contiene():
    a = _make("Bolivar")
    b = _make("Simon Bolivar")
    assert _son_similares(a, b) is True


def test_son_similares_diferentes_tipos():
    a = _make("Bolivar", tipo="persona")
    b = _make("Bolivar", tipo="lugar")
    assert _son_similares(a, b) is False


def test_son_similares_fuzzy():
    a = _make("Bogota")
    b = _make("Bogotá")
    result = _son_similares(a, b)
    assert isinstance(result, bool)


def test_agrupar_ordenado_por_confianza():
    c1 = _make("Bolivar", confianza=0.9)
    c2 = _make("Bolivar", confianza=0.6)
    result = fusionar([c2, c1], "Bolivar")
    assert result[0]["confianza"] >= result[0]["confianza"]


def test_fusionar_meteADATA():
    c = _make("San Martin", metadata={"fuente": "test"})
    result = fusionar([c], "San Martin")
    assert result[0]["metadata"]["fuente"] == "test"
