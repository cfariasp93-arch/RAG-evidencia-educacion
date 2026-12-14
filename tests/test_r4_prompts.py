"""R4: plantilla con instrucciones de sistema y humanas separadas; la respuesta se procesa como texto."""
from src.prompts import PROMPT_RAG, SISTEMA_RAG
from src.utilidades import extraer_texto


def test_plantilla_separa_system_y_human():
    mensajes = PROMPT_RAG.invoke({"contexto": "[1] (doc.md) Texto", "pregunta": "¿Qué funcionó?"}).to_messages()
    assert [m.type for m in mensajes] == ["system", "human"]
    assert mensajes[0].content == SISTEMA_RAG  # el sistema no lleva variables dinámicas
    assert "<contexto>" in mensajes[1].content and "¿Qué funcionó?" in mensajes[1].content


def test_la_pregunta_no_entra_al_mensaje_de_sistema():
    mensajes = PROMPT_RAG.invoke({"contexto": "x", "pregunta": "PREGUNTA_UNICA"}).to_messages()
    assert "PREGUNTA_UNICA" not in mensajes[0].content


def test_extraer_texto_de_string_y_de_bloques():
    assert extraer_texto("  respuesta  ") == "respuesta"
    bloques = [{"type": "thinking", "thinking": "..."}, {"type": "text", "text": "Hola "}, {"type": "text", "text": "mundo"}]
    assert extraer_texto(bloques) == "Hola mundo"
    assert extraer_texto(None) == ""


def test_respuesta_del_servicio_es_texto(servicio):
    resultado = servicio.consultar("¿Qué efecto tuvo el transporte escolar?", k=2)
    assert isinstance(resultado["respuesta"], str) and "[1]" in resultado["respuesta"]


def test_citas_usadas_solo_lo_citado():
    from src.utilidades import citas_usadas
    citas = [{"numero": n, "fuente": f"doc{n}.md"} for n in (1, 2, 3, 4)]
    assert [c["numero"] for c in citas_usadas("A [1]. B [2][4]. C [3, 1].", citas)] == [1, 2, 3, 4]
    assert [c["numero"] for c in citas_usadas("Solo esto [2].", citas)] == [2]
    assert citas_usadas("No encuentro esa información en los documentos disponibles.", citas) == []


def test_sin_informacion_no_muestra_fuentes(vector_store):
    from langchain_core.language_models.fake_chat_models import FakeListChatModel
    from src.rag_cadena import ServicioRAG
    modelo = FakeListChatModel(responses=["No encuentro esa información en los documentos disponibles."])
    resultado = ServicioRAG(vector_store, modelo, registrar=False).consultar("¿Qué pasó en Europa?", k=2)
    assert resultado["fuentes"] == [] and resultado["citas"] == []
