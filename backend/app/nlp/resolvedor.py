from app.nlp.knowledge import kb


def resolver_cargo(entity: dict) -> dict:
    texto = entity.get("texto", "")
    normalizado = kb.normalizar_cargo(texto)
    if normalizado:
        entity["normalizado"] = normalizado
        entity["tipo"] = "cargo"
    return entity


def resolver_persona(entity: dict) -> dict:
    texto = entity.get("texto", "")
    personas = kb.obtener_personas_conocidas()
    t_lower = texto.lower().strip()
    for nombre, datos in personas.items():
        if t_lower == nombre.lower():
            entity["normalizado"] = nombre
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["cargos"] = datos.get("cargos", [])
            break
        for v in datos.get("variantes", []):
            if t_lower == v.lower():
                entity["normalizado"] = nombre
                break
    return entity


def resolver_lugar(entity: dict) -> dict:
    texto = entity.get("texto", "")
    lugares = kb.obtener_lugares()
    t_lower = texto.lower().strip()
    for nombre in lugares:
        if t_lower == nombre.lower():
            entity["normalizado"] = nombre
            break
    return entity


def resolver_institucion(entity: dict) -> dict:
    texto = entity.get("texto", "")
    instituciones = kb.obtener_instituciones()
    t_lower = texto.lower().strip()
    for nombre in instituciones:
        if t_lower == nombre.lower():
            entity["normalizado"] = nombre
            break
    return entity


RESOLVERS = {
    "persona": resolver_persona,
    "cargo": resolver_cargo,
    "lugar": resolver_lugar,
    "institucion": resolver_institucion,
}


def resolver(entity: dict) -> dict:
    resolvedor = RESOLVERS.get(entity.get("tipo", ""))
    if resolvedor:
        return resolvedor(entity)
    return entity
