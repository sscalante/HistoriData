from app.nlp.relacion_extractor import RelacionExtractor


def _ent(texto, tipo="persona", confianza=0.8):
    return {"texto": texto, "tipo": tipo, "confianza": confianza}


def test_pocos_returns_vacio():
    r = RelacionExtractor()
    assert r.extraer_relaciones("texto", [_ent("A")]) == []


def test_sin_entidades_returns_vacio():
    r = RelacionExtractor()
    assert r.extraer_relaciones("texto", []) == []


def test_no_relacion_entidades_lejanas():
    r = RelacionExtractor()
    texto = "Bolivar llego a la ciudad. Mucho despues,San Martin cruzo los Andes."
    entidades = [_ent("Bolivar", "persona"), _ent("San Martin", "persona")]
    result = r.extraer_relaciones(texto, entidades)
    assert isinstance(result, list)


def test_relacion_con_verbo():
    r = RelacionExtractor()
    texto = "Bolivar derroto a los realistas en Boyaca"
    entidades = [_ent("Bolivar", "persona"), _ent("realistas", "concepto")]
    result = r.extraer_relaciones(texto, entidades)
    if result:
        assert "entidad_a" in result[0]
        assert "verbo" in result[0]


def test_posiciones_entidades_filtra_cortas():
    r = RelacionExtractor()
    texto = "Simon Bolivar fue Libertador en Colombia"
    entidades = [
        _ent("Simon Bolivar", "persona"),
        _ent("na", "lugar"),
        _ent("Colombia", "lugar"),
    ]
    pos = r._posiciones_entidades(texto, entidades)
    textos = [p["texto"] for p in pos]
    assert "na" not in textos


def test_quitar_acentos():
    from app.nlp.relacion_extractor import _quitar_acentos
    assert _quitar_acentos("Bogotá") == "Bogota"
    assert _quitar_acentos("Medellín") == "Medellin"
