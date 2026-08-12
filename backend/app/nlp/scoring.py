from app.nlp.entidad_candidato import EntityCandidate


def puntuar(candidato: EntityCandidate, contexto: str = "") -> float:
    confianza = candidato.confianza
    frecuencia = min(candidato.frecuencia, 20)
    confianza *= 1.0 + (frecuencia - 1) * 0.02

    num_estrategias = len(candidato.estrategias)
    if num_estrategias > 1:
        confianza = min(1.0, confianza + num_estrategias * 0.08)

    if candidato.metadata.get("kb"):
        confianza = min(1.0, confianza + 0.1)

    if len(candidato.texto) < 3:
        confianza *= 0.5
    if len(candidato.texto) > 40:
        confianza *= 0.8

    if candidato.metadata.get("fuente") == "aprendido":
        freq_aprendida = candidato.metadata.get("frecuencia", 1)
        confianza = min(1.0, confianza + min(freq_aprendida, 20) * 0.01)

    if contexto:
        ctx_lower = contexto.lower()
        palabras_clave = {
            "persona": ["don", "señor", "general", "coronel", "capitán", "doctor", "virrey"],
            "lugar": ["ciudad", "villa", "pueblo", "provincia", "reino", "país"],
            "institucion": ["real", "audiencia", "consejo", "junta", "ministerio"],
            "evento": ["batalla", "guerra", "revolución", "independencia", "tratado"],
            "cargo": ["nombrado", "ejerció", "cargo", "nombramiento", "como"],
        }
        relevancia = palabras_clave.get(candidato.tipo, [])
        if any(p in ctx_lower for p in relevancia):
            confianza = min(1.0, confianza + 0.05)

    return round(min(max(confianza, 0.0), 1.0), 4)
