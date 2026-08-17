import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.knowledge import kb


class EstrategiaTituloNombre(Estrategia):
    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        tratamientos = kb.obtener_tratamientos()
        if not tratamientos:
            tratamientos = [
                "Don", "Doña", "Doctor", "Doctora", "Señor", "Señora",
                "Profesor", "Profesora", "Ingeniero", "Ingeniera",
                "Licenciado", "Licenciada", "Arquitecto", "Arquitecta",
                "Padre", "Madre", "Reverendo", "Ilustrísimo",
                "Señoría", "Majestad", "Alteza", "Excelencia",
            ]
        patron_tratamiento = r"(?:" + "|".join(tratamientos) + r")\s+([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:\s+(?:de|del|de la|de los|de las|y)\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+)*(?:\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+)*)"
        for match in re.finditer(patron_tratamiento, texto):
            nombre = match.group(1).strip()
            if len(nombre) > 3:
                candidatos.append(EntityCandidate(
                    texto=nombre,
                    tipo="persona",
                    confianza=0.85,
                    contexto=texto[max(0, match.start()-50):match.end()+50],
                    estrategias=[self.nombre()],
                    offset=match.start(),
                ))
        return candidatos
