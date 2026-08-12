import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate


class EstrategiaConcepto(Estrategia):
    PALABRAS_CLAVE = [
        "soberanía", "independencia", "libertad", "república", "democracia",
        "constitución", "ciudadanía", "derechos", "patria", "nación",
        "federalismo", "centralismo", "esclavitud", "abolición", "monarquía",
        "colonia", "virreinato", "ilustración", "liberalismo", "conservadurismo",
        "caudillismo", "militarismo", "federal", "unitario", "republicano",
        "monárquico", "patriota", "realista", "independentista",
    ]

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        for palabra in self.PALABRAS_CLAVE:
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
