import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.knowledge import kb


class EstrategiaConcepto(Estrategia):
    def _obtener_palabras_clave(self) -> list[str]:
        return kb.obtener("conceptos_historicos", [])

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        palabras_clave = self._obtener_palabras_clave()
        for palabra in palabras_clave:
            for match in re.finditer(rf"\b{re.escape(palabra)}\b", texto, re.IGNORECASE):
                candidatos.append(EntityCandidate(
                    texto=match.group(),
                    tipo="concepto",
                    confianza=0.7,
                    contexto=texto[max(0, match.start()-50):match.end()+50],
                    estrategias=[self.nombre()],
                    offset=match.start(),
                ))
        return candidatos
