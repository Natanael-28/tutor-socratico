#!/bin/sh
set -e

# El índice vectorial se deriva del corpus y no se versiona, así que se
# construye al arrancar si no existe. Sobre el corpus actual es una sola
# llamada a la API de embeddings y tarda un par de segundos.
if [ ! -f "${INDICE_DIR:-/app/data/indice}/vectores.npy" ]; then
  echo "[entrypoint] No hay índice; construyéndolo desde el corpus..."
  python scripts/indexar_corpus.py
else
  echo "[entrypoint] Índice encontrado; se reutiliza."
fi

# Render y la mayoría de plataformas inyectan el puerto a escuchar en $PORT
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
