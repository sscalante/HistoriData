from collections import defaultdict
from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.scoring import puntuar

try:
    from rapidfuzz import fuzz
    _RAPIDFUZZ = True
except ImportError:
    _RAPIDFUZZ = False


def fusionar(candidatos: list[EntityCandidate], texto: str) -> list[dict]:
    if not candidatos:
        return []

    grupos = _agrupar(candidatos)
    fusionados = []
    for clave, grupo in grupos.items():
        mejor = max(grupo, key=lambda c: len(c.texto))
        mejor.frecuencia = len(grupo)
        for c in grupo:
            if c.estrategias:
                for e in c.estrategias:
                    if e not in mejor.estrategias:
                        mejor.estrategias.append(e)
            if c.confianza > mejor.confianza:
                mejor.confianza = c.confianza
        mejor.confianza = puntuar(mejor, mejor.contexto or "")
        fusionados.append(mejor)

    fusionados.sort(key=lambda c: (c.confianza, c.frecuencia), reverse=True)
    return [{
        "texto": c.texto,
        "tipo": c.tipo,
        "confianza": c.confianza,
        "frecuencia": c.frecuencia,
        "contexto": c.contexto,
        "estrategias": list(dict.fromkeys(c.estrategias)),
        "metadata": c.metadata,
        "offset": c.offset,
    } for c in fusionados]


def _agrupar(candidatos: list[EntityCandidate]) -> dict:
    grupos = defaultdict(list)

    for c in candidatos:
        clave = (c.tipo, c.texto.lower().strip())
        grupos[clave].append(c)

    similares = list(grupos.values())
    grupos.clear()
    colocados = [False] * len(similares)

    for i, grupo in enumerate(similares):
        if colocados[i]:
            continue
        a = grupo[0]
        clave = (a.tipo, a.texto.lower().strip())
        grupos[clave].extend(grupo)
        colocados[i] = True
        for j, otro in enumerate(similares):
            if colocados[j] or i == j:
                continue
            if _son_similares(a, otro[0]):
                grupos[clave].extend(otro)
                colocados[j] = True
    return grupos


def _son_similares(a: EntityCandidate, b: EntityCandidate) -> bool:
    if a.tipo != b.tipo:
        return False
    ta = a.texto.lower().strip()
    tb = b.texto.lower().strip()
    if ta == tb:
        return True
    if len(ta) > 3 and len(tb) > 3:
        if ta in tb or tb in ta:
            return True
    if _RAPIDFUZZ and len(ta) > 3 and len(tb) > 3:
        score = fuzz.ratio(ta, tb)
        if score >= 85:
            return True
    return False
