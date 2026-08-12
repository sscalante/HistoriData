import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
         "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


class EstrategiaFecha(Estrategia):
    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        meses = "|".join(MESES)
        patrones = [
            rf"(\d{{1,2}})\s+de\s+({meses})\s+de\s+(\d{{4}})",
            rf"({meses})\s+de\s+(\d{{4}})",
            rf"(\d{{1,2}})[-/](\d{{1,2}})[-/](\d{{4}})",
            rf"(\d{{4}})",
        ]
        for patron in patrones:
            for match in re.finditer(patron, texto, re.IGNORECASE):
                fecha = match.group(0).strip()
                confianza = 0.9 if len(fecha) > 6 else 0.4
                candidatos.append(EntityCandidate(
                    texto=fecha,
                    tipo="fecha",
                    confianza=confianza,
                    contexto=texto[max(0, match.start()-50):match.end()+50],
                    estrategias=[self.nombre()],
                    offset=match.start(),
                    metadata={"normalizado": fecha},
                ))
        return candidatos
