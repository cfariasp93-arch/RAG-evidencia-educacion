"""R12: cada consulta agrega una línea a logs/registro_rag.jsonl con fecha, pregunta, latencia por etapa, tokens y costo."""
import json

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from src import config
from src.rag_cadena import ServicioRAG


def test_cada_consulta_agrega_una_linea(monkeypatch, tmp_path, vector_store):
    monkeypatch.setattr(config, "CARPETA_LOGS", tmp_path / "logs")
    # Modelo de prueba que informa tokens, como lo hace Gemini en usage_metadata
    modelo = RunnableLambda(
        lambda _: AIMessage(content="Respuesta [1]", usage_metadata={"input_tokens": 120, "output_tokens": 30, "total_tokens": 150})
    )
    servicio = ServicioRAG(vector_store, modelo, registrar=True)

    servicio.consultar("¿Qué efecto tuvo el transporte escolar?", k=2)
    servicio.consultar("¿Qué redujo el ausentismo?", k=2)

    lineas = (tmp_path / "logs" / "registro_rag.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 2
    registro = json.loads(lineas[0])
    assert registro["timestamp"] and registro["pregunta"] == "¿Qué efecto tuvo el transporte escolar?"
    assert set(registro["tiempo_ms"]) == {"seguridad", "busqueda", "armado_prompt", "generacion"}
    assert registro["tokens"] == {"entrada": 120, "salida": 30, "total": 150}
    assert registro["costo_estimado_usd"] > 0
