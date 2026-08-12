import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate


class EstrategiaMayusculasConsecutivas(Estrategia):
    STOPWORDS = {"El", "La", "Los", "Las", "Del", "De", "En", "Por", "Para", "Con", "Sin", "Y", "E", "O", "A", "Al", "Su", "Que"}

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        patron = r"\b([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+){1,5})\b"
        for match in re.finditer(patron, texto):
            nombre = match.group(1).strip()
            palabras = nombre.split()
            if palabras[-1] in self.STOPWORDS:
                continue
            if len(nombre) < 4:
                continue
            if any(p.islower() for p in palabras[1:] if p not in {"de", "del", "la", "las", "los", "el", "en", "por", "con", "para", "y", "e"}):
                continue
            if nombre[0].islower():
                continue
            candidatos.append(EntityCandidate(
                texto=nombre,
                tipo="persona",
                confianza=0.5,
                contexto=texto[max(0, match.start()-50):match.end()+50],
                estrategias=[self.nombre()],
                offset=match.start(),
            ))
        return candidatos
