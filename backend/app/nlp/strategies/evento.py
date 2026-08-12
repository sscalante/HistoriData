import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate


class EstrategiaEvento(Estrategia):
    PATRONES = [
        r"(?:la\s+)?([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s+(?:de\s+)?(?:la\s+)?(?:Independencia|Conquista|Revolución|Rebelión|Sublevación|Guerra|Batalla|Combate|Toma|Sitio|Asalto|Campaña|Expedición|Paz|Tratado|Acuerdo|Constitución|Acta|Manifiesto|Grito|Movimiento|Alzamiento))",
        r"(?:la\s+)?([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s+(?:de\s+)?(?:1810|1811|1812|1813|1814|1815|1816|1817|1818|1819|1820|1821|1822|1823|1824|1825|1826|1827|1828|1829|1830))",
    ]

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        for patron in self.PATRONES:
            for match in re.finditer(patron, texto, re.IGNORECASE):
                nombre = match.group(1).strip() if match.lastindex else match.group().strip()
                if len(nombre) > 5:
                    candidatos.append(EntityCandidate(
                        texto=nombre,
                        tipo="evento",
                        confianza=0.65,
                        contexto=texto[max(0, match.start()-80):match.end()+80],
                        estrategias=[self.nombre()],
                        offset=match.start(),
                    ))
        return candidatos
