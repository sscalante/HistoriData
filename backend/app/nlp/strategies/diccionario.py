import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.knowledge import kb
from app.nlp.historical.variant_generator import _generar_ortograficas


class EstrategiaDiccionario(Estrategia):
    def __init__(self):
        self._patrones = None

    def _variantes_palabra(self, palabra: str) -> list[str]:
        variantes = [palabra]
        ort = _generar_ortograficas(palabra)
        for v in ort:
            t = v.get("texto", "")
            if t and t != palabra.lower():
                variantes.append(t)
        return variantes

    def _build_patterns(self):
        if self._patrones is not None:
            return self._patrones
        self._patrones = []

        personas = kb.obtener_personas_conocidas()
        persona_variantes = []
        persona_meta = {}
        for nombre, datos in personas.items():
            variantes = [nombre] + datos.get("variantes", [])
            for v in variantes:
                for var in self._variantes_palabra(v):
                    vn = var.lower()
                    persona_variantes.append(re.escape(var))
                    persona_meta[vn] = {"kb": True, "fuente": datos.get("fuente", "kb")}

        lugares = kb.obtener_lugares()
        lugar_variantes = []
        for nombre in lugares:
            for var in self._variantes_palabra(nombre):
                lugar_variantes.append(re.escape(var))

        instituciones = kb.obtener_instituciones()
        inst_variantes = []
        for nombre in instituciones:
            for var in self._variantes_palabra(nombre):
                inst_variantes.append(re.escape(var))

        if persona_variantes:
            persona_variantes.sort(key=len, reverse=True)
            self._patrones.append(("persona", re.compile("|".join(persona_variantes), re.IGNORECASE), persona_meta))
        if lugar_variantes:
            lugar_variantes.sort(key=len, reverse=True)
            self._patrones.append(("lugar", re.compile("|".join(lugar_variantes), re.IGNORECASE), None))
        if inst_variantes:
            inst_variantes.sort(key=len, reverse=True)
            self._patrones.append(("institucion", re.compile("|".join(inst_variantes), re.IGNORECASE), None))

        return self._patrones

    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        patrones = self._build_patterns()

        for tipo, patron, meta_map in patrones:
            for match in patron.finditer(texto):
                if match.lastindex is None:
                    continue
                meta = {}
                if meta_map:
                    clave = match.group().lower()
                    meta = meta_map.get(clave, {})
                candidatos.append(EntityCandidate(
                    texto=match.group(),
                    tipo=tipo,
                    confianza=0.9,
                    contexto=texto[max(0, match.start()-50):match.end()+50],
                    estrategias=[self.nombre()],
                    offset=match.start(),
                    metadata={"kb": True, **meta},
                ))

        return candidatos
