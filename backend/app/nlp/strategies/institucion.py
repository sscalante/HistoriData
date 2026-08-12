import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate


class EstrategiaInstitucion(Estrategia):
    PATRONES = [
        r"(?:Real\s+)?(?:Audiencia|Cancillería|Contaduría|Casa|Junta|Tribunal|Consejo|Secretaría|Cámara|Comisión|Academia|Universidad|Colegio|Convento|Monasterio|Iglesia|Catedral|Parroquia|Cabildo|Ayuntamiento|Gobernación|Capitanía|Virreinato|Provincia|Intendencia)\s+(?:de\s+)?(?:la\s+)?(?:Nueva\s+)?(?:Granada|España|Indias|Santafé|Quito|Lima|México|Bogotá|Popayán|Cartagena|Panamá|Caracas|Buenos\s+Aires|Santiago|La\s+Habana|Santo\s+Domingo)?",
        r"(?:Ministerio|Dirección|Instituto|Centro|Fundación)\s+(?:de\s+)?(?:la\s+)?(?:Nacional|General|Real|Superior|Técnica|Cultural|Histórica)\s+(?:de\s+)?(?:Colombia|España|Indias|América)?",
    ]

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        for patron in self.PATRONES:
            for match in re.finditer(patron, texto, re.IGNORECASE):
                nombre = match.group().strip()
                if len(nombre) > 5:
                    candidatos.append(EntityCandidate(
                        texto=nombre,
                        tipo="institucion",
                        confianza=0.7,
                        contexto=texto[max(0, match.start()-50):match.end()+50],
                        estrategias=[self.nombre()],
                        offset=match.start(),
                    ))
        return candidatos
