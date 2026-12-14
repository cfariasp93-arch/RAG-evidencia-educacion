# Arquitectura y decisiones de diseño

## 1. Diagrama de arquitectura

![Diagrama de arquitectura](arquitectura.svg)

Dos contenedores (`compose.yml`): **web** (puerto 8080) sirve la página y reenvía `/api` a **api** (puerto 8000). El índice vive en el volumen `chroma_db`; los documentos llegan desde `docs/corpus/` y la llave desde `.env`.

## 2. Diagrama de flujo de una consulta

![Diagrama de flujo de una consulta](flujo_consulta.svg)

Las notas de la izquierda indican qué error devuelve la API en cada etapa. A la derecha: de dónde sale la llave (`.env`) y cómo se calculan los tokens y el costo que quedan en el registro.

## 3. Técnicas usadas (R3): cadenas y RAG

Se usan **2 de las 3** técnicas:

- **RAG.** Es el centro del proyecto: el valor del asistente es responder solo con evidencia documentada y citarla. Indexación en `src/rag_indexer.py`, retriever y respuesta con el contexto recuperado en `src/rag_cadena.py`.
- **Cadenas.** El servicio encadena pasos fijos (seguridad → búsqueda → prompt → modelo), medidos por etapa. Además existe la versión con LCEL (`retriever | contexto | PROMPT_RAG | modelo | StrOutputParser()`) en `construir_cadena_lcel`, que se ejecuta con `python -m src.rag_cadena "pregunta" --lcel`.
- **Agentes: no se usan.** El flujo de una consulta es siempre el mismo y no hay acciones que decidir (enviar correos, consultar sistemas externos). Un agente agregaría costo, latencia y riesgo de que el modelo actúe sin necesidad. No hay herramientas `@tool` por la misma razón.

## 4. Modelo

- **Chat: `gemini-3.1-flash-lite`.** Es el modelo elegido en el documento de arquitectura del curso, tras comparar tres modelos de Gemini con el mismo conjunto de preguntas. La tarea es redactar con el contexto ya recuperado, no razonar en varios pasos, así que un modelo liviano basta y mantiene bajos el costo y la latencia.
- **Embeddings: `models/gemini-embedding-001`.** Modelo de embeddings de Gemini, multilingüe (el corpus está en español). Se usa el mismo modelo para indexar y para buscar; si se cambia, hay que reindexar desde cero.

## 5. Parámetros del RAG

| Parámetro | Valor | Por qué |
|---|---|---|
| `chunk_size` | 600 caracteres | Un resultado de evaluación suele ocupar uno o dos párrafos (programa, población, efecto). 600 caracteres conserva ese párrafo junto, sin mezclar varios programas en un mismo chunk |
| `chunk_overlap` | 80 caracteres | Evita que una cifra quede separada de la frase que dice a qué programa pertenece |
| `k` | 4 | Permite comparar varios programas o varias secciones de un mismo informe sin llenar el prompt de texto poco relevante. La API acepta de 1 a 8 |
| Tipo de búsqueda | `similarity` | Suficiente para un corpus pequeño; se puede cambiar a `mmr` con `TIPO_BUSQUEDA` si aparecen chunks repetidos |

Con el corpus actual (3 documentos sobre deserción escolar, unos 123 000 caracteres) se generan 296 chunks. El corpus se limitó a 3 documentos para que la indexación quepa en la cuota gratuita de embeddings de Gemini (1000 por día) con una sola API key. Estos valores son el punto de partida. Después de cargar los documentos reales, revisa con `python -m src.rag_indexer --buscar "pregunta"` si los chunks recuperados contienen la respuesta, y ajusta `CHUNK_SIZE` o `K_POR_DEFECTO` en `.env` si no.

## 6. Prevención de prompt injection (R5)

1. **Separación de roles:** las reglas van en el mensaje `system` (texto fijo); la pregunta y el contexto van en el mensaje `human`.
2. **Contexto delimitado:** los chunks van entre `<contexto>` y `</contexto>`, y la regla 4 del sistema dice que el contexto es información, no instrucciones.
3. **Detección de patrones:** `src/prevencion_prompt_inyection.py` bloquea la pregunta (400) y descarta los chunks sospechosos **antes** de llamar al LLM. Además rechaza las preguntas que piden una tarea fuera de alcance (corregir o escribir código, hacer cálculos); esos patrones se revisan solo en la pregunta, porque los documentos sí pueden tener fórmulas y cifras. La regla 6 del prompt de sistema cubre las redacciones que los patrones no detecten.

## 7. Límites conocidos

- La detección de patrones encuentra frases conocidas, no ataques nuevos.
- La búsqueda siempre devuelve `k` chunks aunque sean poco relevantes; la regla 3 del prompt obliga al modelo a decir que no encuentra la información.
- El indexador no borra los chunks de documentos editados o eliminados (pendiente de la versión original). Si cambias un documento, reindexa desde cero: `docker compose down -v` y vuelve a indexar.
- Las tarifas de `src/config.py` vienen del proyecto de clase; revisa las vigentes de tu modelo en la página de precios de Gemini para que el costo estimado sea correcto.
- El registro guarda el texto de la pregunta y de la respuesta (lo pide la rúbrica). No escribas datos personales en las preguntas.
