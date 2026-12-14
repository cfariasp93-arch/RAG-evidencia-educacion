"""R6: corpus, indexación sin duplicar y búsqueda de prueba."""
import pytest

from src import config
from src.rag_indexer import (
    VectorStoreVacio,
    buscar_similares,
    cargar_documentos,
    cargar_vectorstore,
    generar_ids,
    indexar_corpus,
)


def test_carga_solo_md_y_txt(corpus):
    documentos = cargar_documentos(str(corpus))
    assert sorted(d.metadata["fuente"] for d in documentos) == ["programa_a.md", "programa_b.md", "revision_c.md"]


def test_corpus_del_proyecto_tiene_al_menos_3_documentos():
    documentos = cargar_documentos(str(config.CARPETA_CORPUS))
    assert len(documentos) >= 3


def test_reindexar_no_duplica(tmp_path, corpus):
    carpeta = str(tmp_path / "db")
    documentos = cargar_documentos(str(corpus))
    primera = indexar_corpus(corpus=documentos, persist_directory=carpeta, es_documento=True)._collection.count()
    segunda = indexar_corpus(corpus=documentos, persist_directory=carpeta, es_documento=True)._collection.count()
    assert primera == segunda > 0


def test_ids_estables_y_con_fuente(vector_store):
    datos = vector_store.get()
    assert all(i.startswith(m["fuente"]) for i, m in zip(datos["ids"], datos["metadatas"]))


def test_busqueda_de_prueba_muestra_chunks(vector_store, capsys):
    resultados = buscar_similares(vector_store, "transporte escolar deserción", k=2)
    assert len(resultados) == 2
    salida = capsys.readouterr().out
    assert "CHUNKS RECUPERADOS" in salida and "Fuente:" in salida and "ID: " in salida


def test_indice_inexistente_avisa(tmp_path):
    with pytest.raises(VectorStoreVacio):
        cargar_vectorstore(str(tmp_path / "no_existe"))


def test_indexa_por_lotes(monkeypatch, tmp_path, corpus):
    from src import rag_indexer
    monkeypatch.setattr(rag_indexer, "TAMANO_LOTE", 2)
    monkeypatch.setattr(rag_indexer, "PAUSA_ENTRE_LOTES", 0)
    documentos = cargar_documentos(str(corpus))
    vs = indexar_corpus(corpus=documentos, persist_directory=str(tmp_path / "lotes"), es_documento=True)
    assert vs._collection.count() == len(vs.get()["ids"]) > 2
