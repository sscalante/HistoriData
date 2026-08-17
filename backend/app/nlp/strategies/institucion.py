import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.knowledge import kb


class EstrategiaInstitucion(Estrategia):
    def _obtener_patrones(self) -> list[str]:
        return kb.obtener("patrones_instituciones", [
            r"(?:Universidad|Colegio|Instituto|Academia|Escuela)\s+(?:de\s+)?(?:la\s+)?[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:\s+(?:de\s+)?[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+)*",
            r"(?:Ministerio|Dirección|Secretaría|Consejo|Comisión|Tribunal|Junta|Cámara|Centro|Fundación)\s+(?:de\s+)?(?:la\s+)?(?:[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s*){0,3}",
            r"(?:Iglesia|Catedral|Parroquia|Convento|Monasterio|Templo|Santuario)\s+(?:de\s+)?(?:la\s+)?(?:[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s*){0,2}",
            r"(?:Real\s+)?(?:Audiencia|Cancillería|Tribunal|Consejo)\s+(?:de\s+)?(?:la\s+)?(?:[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s*){0,3}",
            r"(?:Gobierno|Gobernación|Presidencia|Municipalidad|Ayuntamiento|Cabildo)\s+(?:de\s+)?(?:la\s+)?(?:[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s*){0,2}",
            r"(?:Banco|Compañía|Empresa|Corporación|Sociedad)\s+(?:de\s+)?(?:la\s+)?(?:[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s*){0,3}",
        ])

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        patrones = self._obtener_patrones()
        for patron in patrones:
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
