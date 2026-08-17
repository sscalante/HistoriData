from app.nlp.knowledge import kb


def generar_variantes(texto: str) -> list[dict]:
    variantes = [{"texto": texto, "tipo": "original"}]

    coloniales = kb.obtener_formas_coloniales()
    for original, sustituto in coloniales.items():
        if original.lower() in texto.lower():
            nuevo = texto.replace(original, sustituto)
            if nuevo != texto:
                variantes.append({"texto": nuevo, "tipo": "colonial"})

    sinonimos = kb.obtener_sinonimos()
    for original, sustitutos in sinonimos.items():
        if isinstance(sustitutos, list):
            for s in sustitutos:
                if original.lower() in texto.lower():
                    nuevo = texto.replace(original, s)
                    if nuevo != texto:
                        variantes.append({"texto": nuevo, "tipo": "sinonimo"})

    variantes_ortograficas = _generar_ortograficas(texto)
    variantes.extend(variantes_ortograficas)

    return variantes


def _generar_ortograficas(texto: str) -> list[dict]:
    variantes = []
    sustituciones = {
        "x": ["j", "s"],
        "j": ["x", "i"],
        "ç": ["z", "c"],
        "y": ["i"],
        "c": ["z"],
        "z": ["c"],
        "b": ["v"],
        "v": ["b"],
        "h": [""],
        "ph": ["f"],
        "th": ["t"],
        "ch": ["c"],
        "qu": ["c"],
        "gue": ["ge"],
        "ge": ["gue"],
        "gui": ["gi"],
        "gi": ["gui"],
        "ll": ["y"],
        "ñ": ["ni"],
    }
    for letra, reemplazos in sustituciones.items():
        for r in reemplazos:
            if letra in texto.lower():
                nuevo = texto.lower().replace(letra, r)
                if nuevo != texto.lower():
                    variantes.append({"texto": nuevo, "tipo": "ortografico"})
    return variantes
