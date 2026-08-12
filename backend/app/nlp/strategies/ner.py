from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate


class EstrategiaNER(Estrategia):
    def __init__(self, modelo_spacy=None):
        self._nlp = modelo_spacy

    def set_modelo(self, modelo):
        self._nlp = modelo

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        if self._nlp is None:
            return []
        candidatos = []
        doc = self._nlp(texto)
        MAPA = {
            "PER": "persona", "PERSON": "persona",
            "LOC": "lugar", "GPE": "lugar",
            "ORG": "institucion",
            "DATE": "fecha",
            "EVENT": "evento",
            "MISC": "concepto",
        }
        for ent in doc.ents:
            tipo = MAPA.get(ent.label_.upper(), ent.label_.lower())
            confianza_base = 0.6
            if ent.label_.upper() in ("PER", "PERSON", "LOC", "GPE"):
                confianza_base = 0.7
            candidatos.append(EntityCandidate(
                texto=ent.text,
                tipo=tipo,
                confianza=confianza_base,
                contexto=texto[max(0, ent.start_char-50):ent.end_char+50],
                estrategias=[self.nombre()],
                offset=ent.start_char,
                metadata={"spacy_label": ent.label_},
            ))
        return candidatos
