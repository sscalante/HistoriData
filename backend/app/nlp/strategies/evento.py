import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.knowledge import kb


class EstrategiaEvento(Estrategia):
    PATRONES_GENERICOS = [
        r"(?:la\s+)?([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:\s+(?:de\s+)?(?:la\s+)?(?:[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+)){0,3})",
    ]

    def _obtener_eventos_kb(self) -> list[str]:
        datos = kb.obtener("eventos_historicos", [])
        if isinstance(datos, list):
            return datos
        return list(datos.keys()) if isinstance(datos, dict) else []

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        eventos_kb = self._obtener_eventos_kb()
        for evento in eventos_kb:
            patron = re.escape(evento)
            for match in re.finditer(patron, texto, re.IGNORECASE):
                candidatos.append(EntityCandidate(
                    texto=match.group(),
                    tipo="evento",
                    confianza=0.8,
                    contexto=texto[max(0, match.start()-80):match.end()+80],
                    estrategias=[self.nombre()],
                    offset=match.start(),
                    metadata={"kb": True},
                ))
        palabras_clave_evento = kb.obtener("palabras_clave_eventos", [
            "batalla", "guerra", "revolución", "independencia", "tratado",
            "conquista", "rebelión", "sublevación", "combate", "toma",
            "sitio", "asalto", "campaña", "expedición", "paz",
            "acuerdo", "constitución", "acta", "manifiesto", "movimiento",
            "alzamiento", "congreso", "decreto", "proclamación",
            "revuelta", "insurrección", "levantamiento", "reforma",
            "conspiración", "asesinato", "execión", "juicio",
        ])
        for palabra in palabras_clave_evento:
            patron = rf"\b[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+\s+(?:de\s+)?(?:la\s+)?{re.escape(palabra)}\b"
            for match in re.finditer(patron, texto, re.IGNORECASE):
                nombre = match.group().strip()
                if len(nombre) > 8 and nombre not in [c.texto for c in candidatos]:
                    candidatos.append(EntityCandidate(
                        texto=nombre,
                        tipo="evento",
                        confianza=0.65,
                        contexto=texto[max(0, match.start()-80):match.end()+80],
                        estrategias=[self.nombre()],
                        offset=match.start(),
                    ))
        patron_anio = r"([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:\s+(?:de\s+)?(?:la\s+)?[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+){0,2})\s+(?:de\s+)?(\d{4})"
        for match in re.finditer(patron_anio, texto):
            nombre = match.group(1).strip()
            anio = match.group(2)
            if nombre not in [c.texto for c in candidatos] and len(nombre) > 5:
                candidatos.append(EntityCandidate(
                    texto=f"{nombre} ({anio})",
                    tipo="evento",
                    confianza=0.6,
                    contexto=texto[max(0, match.start()-80):match.end()+80],
                    estrategias=[self.nombre()],
                    offset=match.start(),
                    metadata={"anio": anio},
                ))
        return candidatos
