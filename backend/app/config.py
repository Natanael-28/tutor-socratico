import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

if not GEMINI_API_KEY or GEMINI_API_KEY == "tu_key_aqui":
    raise RuntimeError(
        "GEMINI_API_KEY no configurada. "
        "Crea backend/.env con: GEMINI_API_KEY=tu_key_real\n"
        "Obtén tu key en: https://aistudio.google.com/"
    )

# ── Servidor ──────────────────────────────────────────────────────────────────

# Orígenes autorizados a consumir la API, separados por coma. En desarrollo son
# los puertos de Vite; al desplegar hay que indicar la URL del frontend, porque
# el navegador bloquea la petición si el origen no está en esta lista.
CORS_ORIGINS: list[str] = [
    origen.strip()
    for origen in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:5174"
    ).split(",")
    if origen.strip()
]

# ── Recuperación de material del curso ────────────────────────────────────────

_BASE_BACKEND = Path(__file__).resolve().parent.parent

# Documentos fuente del curso y ubicación del índice derivado de ellos
CORPUS_DIR: Path = Path(os.getenv("CORPUS_DIR", _BASE_BACKEND / "data" / "corpus"))
INDICE_DIR: Path = Path(os.getenv("INDICE_DIR", _BASE_BACKEND / "data" / "indice"))

# Cantidad de fragmentos que se adjuntan como contexto en cada respuesta.
# Cuatro alcanzan para cubrir un tema desde varios ángulos sin diluir el prompt
# ni empujar al modelo a resumir el material en lugar de preguntar sobre él.
RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "4"))

# Piso que debe alcanzar el MEJOR fragmento para que la consulta se considere
# relacionada con el corpus.
#
# Valor medido con backend/scripts/calibrar_umbral.py sobre el corpus actual:
# la consulta del curso más baja puntuó 0.664 y la consulta ajena más alta
# 0.649, así que 0.66 cae dentro de ese hueco. Los mensajes que incluyen código
# quedan en la parte baja del rango legítimo, porque el corpus es prosa y el
# código diluye el embedding de la consulta.
#
# La separación es de 0.015, así que este número no es robusto por sí solo: al
# reemplazar el corpus por las notas del docente hay que volver a ejecutar el
# script de calibración. El costo de equivocarse es acotado en ambas
# direcciones: de más, el tutor recibe material que la sección 6 del prompt le
# indica ignorar; de menos, responde sin apoyo, como antes de existir el RAG.
RAG_UMBRAL_SIMILITUD: float = float(os.getenv("RAG_UMBRAL_SIMILITUD", "0.66"))

# Cuánto puede alejarse un fragmento del mejor resultado y seguir adjuntándose.
# Aplicar el piso absoluto a todos descartaría el material de apoyo de consultas
# legítimas; medirlos contra el mejor conserva los que hablan del mismo tema.
RAG_MARGEN_RELATIVO: float = float(os.getenv("RAG_MARGEN_RELATIVO", "0.12"))

# Permite desactivar la recuperación sin tocar el código, para comparar el
# comportamiento del tutor con y sin material de apoyo
RAG_HABILITADO: bool = os.getenv("RAG_HABILITADO", "true").lower() != "false"
