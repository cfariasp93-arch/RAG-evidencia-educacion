import logging
from typing import Annotated

from fastapi import Depends, FastAPI, Path, Query
from api import errores
from api.esquemas import (
    Consulta,
    Cita,
    Metricas,
    Respuesta
)

from src import config
from src.rag_cadena import ServicioRAG, obtener_servicio_rag

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Evidencia - API de evidencia sobre deserción escolar", #Cambio: tema del proyecto
    version="1.0.0",
    description="RAG sobre evaluaciones de intervenciones contra la deserción escolar"
)

errores.registrar(app) #Activar los handles/manejadores para tener una misma estructura de todos los errores

@app.get("/", tags=["sistema"], summary="Bienvenida") #127.0.0.1:8000/
def bienvenida():
    return {"respuesta": "¡Bienvenido a la API de Evidencia! Revisa la documentación para ver los endpoints."}

@app.get("/salud", tags=["sistema"], summary="Verifica que la API responda")
def salud():
    return {
        "estado": "OK",
        "modelo_chat": config.MODELO_CHAT,
        "modelo_embedding": config.MODELO_EMBEDDINGS
    }

def obtener_rag() -> ServicioRAG:
    return obtener_servicio_rag()

@app.post(
    "/consulta",
    tags=["consultas"],
    summary="Pregunta a los documentos de evidencia (RAG)",
    response_model=Respuesta #respuesta, fuentes, citas, metricas
)
def consulta(datos: Consulta, rag: Annotated[ServicioRAG, Depends(obtener_rag)]): #RECIBE Consulta -> pregunta, k
    return rag.consultar(datos.pregunta, k=datos.k)
    #return Respuesta
