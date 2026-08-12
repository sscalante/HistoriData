import re
from app.nlp.strategies.base import Estrategia
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.knowledge import kb


class EstrategiaCargo(Estrategia):
    def extraer(self, texto: str, contexto: dict = None) -> list[EntityCandidate]:
        candidatos = []
        cargos = kb.obtener_cargos()
        for cargo_nombre, datos in cargos.items():
            variantes = [cargo_nombre] + datos.get("variantes", [])
            for variante in variantes:
                for match in re.finditer(re.escape(variante), texto, re.IGNORECASE):
                    candidatos.append(EntityCandidate(
                        texto=match.group(),
                        tipo="cargo",
                        confianza=0.85,
                        contexto=texto[max(0, match.start()-50):match.end()+50],
                        estrategias=[self.nombre()],
                        offset=match.start(),
                        metadata={"cargo_normalizado": cargo_nombre},
                    ))
        return candidatos
