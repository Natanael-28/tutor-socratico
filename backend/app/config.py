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
# relacionada con el corpus. Los embeddings de Gemini tienen un piso de
# similitud alto: sobre este corpus, consultas deliberadamente ajenas puntuaron
# entre 0.51 y 0.65, mientras que las pertinentes quedaron entre 0.72 y 0.81.
# El valor se ubica en ese hueco.
RAG_UMBRAL_SIMILITUD: float = float(os.getenv("RAG_UMBRAL_SIMILITUD", "0.68"))

# Cuánto puede alejarse un fragmento del mejor resultado y seguir adjuntándose.
# Aplicar el piso absoluto a todos descartaría el material de apoyo de consultas
# legítimas; medirlos contra el mejor conserva los que hablan del mismo tema.
RAG_MARGEN_RELATIVO: float = float(os.getenv("RAG_MARGEN_RELATIVO", "0.12"))

# Permite desactivar la recuperación sin tocar el código, para comparar el
# comportamiento del tutor con y sin material de apoyo
RAG_HABILITADO: bool = os.getenv("RAG_HABILITADO", "true").lower() != "false"
