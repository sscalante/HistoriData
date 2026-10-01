import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.knowledge import kb


class EstrategiaLugar(Estrategia):
    # Requieren contexto previo (preposición o categoría geográfica),
    # para no confundir cualquier sustantivo capitalizado con un lugar.
    PATRONES = [
        r"\b(?:en|de|desde|hacia|hasta|para|por)\s+(?:la\s+|el\s+|las\s+|los\s+)?"
        r"(?:ciudad\s+de\s+|provincia\s+de\s+|capital\s+de\s+)?"
        r"([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]{2,}(?:\s+(?:de|del|de\s+la|de\s+los|de\s+las)\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]{2,})?)",
        r"\b(?:llanos|valle|puerto|departamento|distrito|cantón|partido)\s+de\s+"
        r"([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+)*)",
    ]
    NO_LUGARES = {
        "General", "Señor", "Don", "Doña", "Doctor", "Doctora", "Presidente",
        "Ministro", "Secretario", "Director", "Capitán", "Coronel", "Teniente",
        "Gobernador", "Virrey", "Marqués", "Fray",
    }
    MESES = {
        "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
        "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
    }

    def __init__(self):
        self._nombres_persona = None

    def _token_persona_conocida(self, nombre: str) -> bool:
        """True si el token es (parte del) nombre de una persona conocida."""
        if self._nombres_persona is None:
            tokens = set()
            for persona, datos in kb.obtener_personas_conocidas().items():
                for p in persona.split():
                    tokens.add(p.lower())
                for v in datos.get("variantes", []):
                    for p in str(v).split():
                        tokens.add(p.lower())
            self._nombres_persona = tokens
        return nombre.lower() in self._nombres_persona

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        lugares_kb = {k.lower() for k in kb.obtener_lugares()}
        for patron in self.PATRONES:
            for match in re.finditer(patron, texto):
                nombre = match.group(1).strip()
                if len(nombre) < 3:
                    continue
                if nombre in self.NO_LUGARES or nombre in self.MESES:
                    continue
                # Nombre propio que es persona conocida: no es lugar
                if len(nombre.split()) == 1 and self._token_persona_conocida(nombre):
                    continue
                inicio = match.start(1)
                confianza = 0.75 if nombre.lower() in lugares_kb else 0.6
                candidatos.append(EntityCandidate(
                    texto=nombre,
                    tipo="lugar",
                    confianza=confianza,
                    contexto=texto[max(0, inicio - 50):match.end() + 50],
                    estrategias=[self.nombre()],
                    offset=inicio,
                ))
        return candidatos
