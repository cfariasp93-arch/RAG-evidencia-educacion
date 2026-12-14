from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

#Consulta: pregunta, k
class Consulta(BaseModel):
    #Limpieza automática: quita espacios al inicio y final
    model_config = ConfigDict(str_strip_whitespace=True)
    pregunta: str = Field(
        min_length=3,
        max_length=150,
        description="Pregunta del usuario en lenguaje natural.",
        examples=["¿Qué programas redujeron la deserción escolar en Medellín?"]
    )

    k: int | None = Field (
        default=None,
        description="Cantidad de chunks a recuperar (opcional: por defecto usa la configuración)",
        ge=1, #gt = 0
        le=8 #lt = 9
    )

#Cita: numero, fuente
class Cita(BaseModel):
    numero: int = Field(description="Número que aparece entre corchetes de la respuesta. EJ: [1]")
    fuente: str = Field(description="Archivo del corpues de donde salió el fragmento")
    id: str | None = Field(default=None, description="ID del chunk en Chroma (fuente_huella)") #Cambio: identificar el chunk
    fragmento: str = Field(description="Extracto de chunk recuperado")

#Metricas: tiempo_ms, tiempo_total_ms, tokens, costo_estimado_usd, k, chunks_descartados, version_prompt
class Metricas(BaseModel):
    tiempo_ms: dict[str, float] | None = Field(default=None, description="Latencia por etapa")
    tiempo_total_ms: float
    tokens: dict[str, int] | None = Field(default=None, description="Tokens de entrada, salida y totales")
    costo_estimado_usd: float | None = None
    chunks_descartados: int | None = Field(default=None, description="Chunks que no se utilizan por seguridad")
    version_prompt: str

#Respuesta: respuesta, fuentes, citas, metricas
class Respuesta(BaseModel):
    respuesta: str
    fuentes: list[str]
    citas: list[Cita] = []
    metricas: Metricas | None = None
