import re #Cambio: para leer los números citados en la respuesta
from typing import Any, Iterable

def extraer_texto(contenido: Any) -> str:
    #respuesta.content = [{"type": "text", "text": "esta es la respuesta"}, {"type": "thinking"....}]
    if contenido is None:
        return ""
    
    #contenido = "Esta es la respuesta"
    if isinstance(contenido, str):
        return contenido.strip() 
    
    #contenido = [{"type": "text", "text": "esta es la respuesta"}, {"type": "text"....}]
    if isinstance(contenido, list):
        partes: list[str] = []
        for bloque in contenido:
            if isinstance(bloque, str):
                partes.append(bloque)
            elif isinstance(bloque, dict) and bloque.get("type", "text") == "text":
                partes.append(str(bloque.get("text", "")))
        return "".join(partes).strip()
    
    return str(contenido).strip()

def formatear_contexto(chunks_recuperados: Iterable[Any]) -> tuple[str, list[dict]]:
    #chunk = {"page_content": "contenido del chunk", "metadata": {"fuente": "documento.txt"}}
    lineas: list[str] = []
    citas: list[dict] = []

    for numero, doc in enumerate(chunks_recuperados, start=1):
        fuente = (doc.metadata or {}).get("fuente", "desconocida")
        texto = doc.page_content.strip()
        #lineas = [ "[1] (medellin.md) El transporte escolar redujo la deserción.", "[2] (peru.md) Informar los retornos de la educación redujo la deserción rural" ]
        lineas.append(f"[{numero}] ({fuente}) {texto}")
        citas.append({"numero": numero, "fuente": fuente, "id": doc.id, "fragmento": recortar(texto, 300)}) #Cambio: id del chunk en Chroma (para identificarlo o borrarlo)
    
    contexto = "\n\n".join(lineas) #transformando un listado en un texto largo
    return contexto, citas

def recortar(texto: str, maximo: int = 200) -> str:
    texto = " ".join(str(texto).split()) #Quito saltos de línea y espacios dobles
    if len(texto) <= maximo:
        return texto
    return texto[: maximo - 1] + "..."

#Cambio: deja solo las citas que la respuesta usa ([1], [2][3] o [1, 2]).
#Si el modelo responde "No encuentro esa información" sin citar, no se muestran fuentes
def citas_usadas(respuesta: str, citas: list[dict]) -> list[dict]:
    numeros = {int(n) for grupo in re.findall(r"\[([\d,\s]+)\]", respuesta) for n in re.findall(r"\d+", grupo)}
    return [cita for cita in citas if cita["numero"] in numeros]

def fuentes_unicas(citas: Iterable[dict]) -> list[str]:
    vistas: list[str] = []
    for cita in citas:
        fuente = cita.get("fuente", "desconocida")
        if fuente not in vistas:
            vistas.append(fuente)
    return vistas

