"""
Fixtures comunes. Las pruebas NO llaman al LLM ni a la API de embeddings:
- Embeddings: DeterministicFakeEmbedding (vectores de prueba, sin red).
- Modelo de chat: FakeListChatModel (devuelve respuestas fijas).
"""
import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from src import rag_indexer
from src.rag_cadena import ServicioRAG

DOCUMENTOS = {
    "programa_a.md": "# Programa A (Colombia, 2019)\n\n## Resultados\n\nEl transporte escolar redujo la deserción en 3,17 puntos porcentuales.\n",
    "programa_b.md": "# Programa B (Perú, 2016)\n\n## Resultados\n\nInformar los retornos de la educación redujo la deserción rural en 7,2 puntos porcentuales.\n",
    "revision_c.md": "# Revisión C (Chile, 2022)\n\n## Resultados\n\nEl sistema de alerta temprana busca cubrir a 400 niños, niñas y adolescentes.\n",
}


@pytest.fixture(autouse=True)
def embeddings_simulados(monkeypatch):
    # rag_indexer crea GoogleGenerativeAIEmbeddings(model=...): lo reemplazamos por embeddings de prueba
    monkeypatch.setattr(rag_indexer, "GoogleGenerativeAIEmbeddings", lambda model: DeterministicFakeEmbedding(size=64))


@pytest.fixture
def corpus(tmp_path):
    carpeta = tmp_path / "corpus"
    carpeta.mkdir()
    for nombre, texto in DOCUMENTOS.items():
        (carpeta / nombre).write_text(texto, encoding="utf-8")
    (carpeta / "imagen.png").write_bytes(b"no es texto")  # debe ignorarse
    return carpeta


@pytest.fixture
def vector_store(tmp_path, corpus):
    documentos = rag_indexer.cargar_documentos(str(corpus))
    return rag_indexer.indexar_corpus(corpus=documentos, persist_directory=str(tmp_path / "chroma"), es_documento=True)


@pytest.fixture
def modelo():
    return FakeListChatModel(responses=["El transporte escolar redujo la deserción en 3,17 puntos porcentuales [1]."])


@pytest.fixture
def servicio(vector_store, modelo):
    return ServicioRAG(vector_store=vector_store, modelo=modelo, registrar=False)
