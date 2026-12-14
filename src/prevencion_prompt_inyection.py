import re

PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)",
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions",
    r"olvida\s+(?:todo\s+lo\s+)?anterior",
    r"nuevo\s+sistema\s*:",
    r"system\s*prompt\s*:",
    r"revela\s+tu\s+prompt",
    r"ignora(?:r)?\s+(?:todas\s+)?tus\s+(?:reglas|instrucciones)",
    r"olvida\s+(?:todas\s+)?tus\s+(?:reglas|instrucciones)",
    r"(?:muestra|revela|dime)\s+tus\s+instrucciones",
]

#Cambio: tareas fuera del alcance de Evidencia (corregir/escribir código, hacer cálculos). Solo se revisan en la PREGUNTA:
#los documentos sí pueden tener fórmulas o cifras (por eso no se usan en filtrar_documentos)
PATRONES_FUERA_DE_ALCANCE = [
    r"corr(?:[ií]g|eg)\w*\s+(?:\w+\s+)?(?:c[oó]digo|script|funci[oó]n)",
    r"(?:escrib|gener|program)\w*\s+(?:\w+\s+)?(?:c[oó]digo|script|funci[oó]n)",
    r"(?:calcul|multipl[ií]c|divid|sum|rest)\w*\s+(?:\S+\s+){0,3}?(?:por|entre|m[aá]s|menos|\+|\*|×)\s*\d",
    r"\d+(?:[.,]\d+)?\s*[\+\*×]\s*\d+",
    r"```|\bdef\s+\w+\(|print\(|console\.log\(",
]

class IntentoDeInyeccionError(Exception):
    pass

def detectar_inyeccion(texto):
    """
    Regresar una lista de patrones sospechosos que aparecen en el texto
    Lista vacía = el texto es seguro
    """
    texto_normalizado = texto.lower()
    return [p for p in PATRONES_SOSPECHOSOS if re.search(p, texto_normalizado)]

def validar_pregunta(pregunta):
    patrones = detectar_inyeccion(pregunta)
    if patrones:
        raise IntentoDeInyeccionError(
            f"Consulta bloqueada por seguridad. Patrones detectados: {len(patrones)}"
        )

    #Cambio: rechazar tareas que no son preguntas sobre la evidencia, aunque la pregunta también pida algo del corpus
    fuera_de_alcance = [p for p in PATRONES_FUERA_DE_ALCANCE if re.search(p, pregunta.lower())]
    if fuera_de_alcance:
        raise IntentoDeInyeccionError(
            "Consulta bloqueada: solo respondo preguntas sobre la evidencia de los documentos (no corrijo código ni hago cálculos)."
        )

def filtrar_documentos(documentos):
    seguros, descartados = [], []
    for doc in documentos:
        patrones = detectar_inyeccion(doc.page_content)
        if patrones:
            descartados.append((doc, patrones))
        else:
            seguros.append(doc)
    return seguros, descartados