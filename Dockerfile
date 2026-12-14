# API del RAG de Evidencia (FastAPI + Chroma + Gemini).
# Python 3.12 o superior: rag_indexer.py usa f-strings con comillas anidadas.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero las dependencias (se reutilizan en caché si solo cambia el código)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY api/ api/

# Usuario sin privilegios. docs/corpus y logs llegan desde tu equipo; chroma_db es un volumen de Docker.
RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/docs/corpus /app/chroma_db /app/logs \
    && chown -R app:app /app
USER app

EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=5 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
