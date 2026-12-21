# syntax=docker/dockerfile:1
FROM python:3.12-slim

# No escribir .pyc y no almacenar la salida en búfer, para que los logs del
# contenedor salgan en el momento en que ocurren
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

# Las dependencias se copian primero para que su capa se reutilice mientras
# requirements.txt no cambie
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY data/corpus ./data/corpus
COPY scripts ./scripts
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Ejecutar como usuario sin privilegios. Necesita poder escribir en data/,
# porque el índice se construye al arrancar.
RUN useradd --create-home --uid 10001 tutor \
    && mkdir -p /app/data/indice \
    && chown -R tutor:tutor /app/data
USER tutor

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request,os;urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\",8000)}/health').read()"

ENTRYPOINT ["/entrypoint.sh"]
