import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate


class EstrategiaLugar(Estrategia):
    PATRONES = [
        r"(?:en\s+)?(?:la\s+)?(?:ciudad\s+de\s+)?([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]{3,})",
        r"(?:de\s+)?(?:los\s+)?(?:llanos\s+de\s+)?([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s+(?:del|de\s+la|de\s+los)\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+)",
    ]
    NO_LUGARES = {"General", "Señor", "Don", "Doña", "Doctor", "Coronel", "Capitán", "Virrey", "Rey", "Reina", "Presidente"}

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        for patron in self.PATRONES:
            for match in re.finditer(patron, texto):
                nombre = match.group(1).strip() if match.lastindex else match.group().strip()
                nombre = nombre.replace("en ", "").replace("la ", "").replace("ciudad de ", "").strip()
                if nombre in self.NO_LUGARES:
                    continue
                if len(nombre) < 3:
                    continue
                candidatos.append(EntityCandidate(
                    texto=nombre,
                    tipo="lugar",
                    confianza=0.55,
                    contexto=texto[max(0, match.start()-50):match.end()+50],
                    estrategias=[self.nombre()],
                    offset=match.start() + (match.end() - match.start() - len(nombre)),
                ))
        return candidatos
