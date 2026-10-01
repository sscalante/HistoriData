from app.nlp.validador import Validador


def _ent(texto, tipo, confianza=0.8):
    return {"texto": texto, "tipo": tipo, "confianza": confianza, "metadata": {}}


def test_stopword_descarta():
    v = Validador()
    e = v.validar(_ent("del", "lugar"))
    assert e["confianza"] == 0.0
    assert e["metadata"]["descartado"] == "stopword"


def test_sin_contenido_descarta():
    v = Validador()
    e = v.validar(_ent("123", "lugar"))
    assert e["confianza"] == 0.0


def test_inicio_frase_descarta():
    v = Validador()
    for palabra in ("Después", "Nosotros", "Hombres", "Rey"):
        e = v.validar(_ent(palabra, "lugar"))
        assert e["confianza"] == 0.0, palabra
        assert e["metadata"]["descartado"] == "inicio_frase"


def test_fragmento_verbal_penaliza():
    v = Validador()
    e = v.validar(_ent("predicaba guerra", "institucion", 0.75))
    assert e["confianza"] < 0.75
    assert e["metadata"]["penalizado"] == "fragmento_verbal"


def test_limpieza_bordes():
    v = Validador()
    assert v._limpiar_bordes("la Nueva Granada") == "Nueva Granada"
    assert v._limpiar_bordes("colegio de misiones de") == "colegio de misiones"
    assert v._limpiar_bordes("Pasto") == "Pasto"


def test_cabildo_reclasifica_institucion():
    v = Validador()
    e = v.validar(_ent("Cabildo de Popayán", "lugar", 0.9), "")
    assert e["tipo"] == "institucion"


def test_persona_conocida_reclasifica():
    v = Validador()
    e = v.validar(_ent("Santander", "lugar", 0.6))
    assert e["tipo"] == "persona"
    assert e["metadata"]["reclasificado"] == "persona_conocida"


def test_palabra_institucional_en_persona_penaliza():
    v = Validador()
    e = v.validar(_ent("batallón de milicias", "persona", 0.7))
    assert e["confianza"] < 0.5


def test_umbral_baja_confianza_en_cero():
    v = Validador()
    e = v.validar(_ent("xx", "persona", 0.15))
    assert e["confianza"] == 0.0
    assert e["metadata"]["descartado"] in ("baja_confianza",)


def test_entidad_valida_pasa():
    v = Validador()
    e = v.validar(_ent("Cartagena", "lugar", 0.9))
    assert e["confianza"] >= 0.6
    assert "descartado" not in e.get("metadata", {})
