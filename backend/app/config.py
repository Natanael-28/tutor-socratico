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

# Similitud mínima para considerar que un fragmento viene al caso. Por debajo de
# este valor es preferible no adjuntar nada a adjuntar material que no
# corresponde: un contexto irrelevante desvía la pregunta del tutor.
RAG_UMBRAL_SIMILITUD: float = float(os.getenv("RAG_UMBRAL_SIMILITUD", "0.55"))

# Permite desactivar la recuperación sin tocar el código, para comparar el
# comportamiento del tutor con y sin material de apoyo
RAG_HABILITADO: bool = os.getenv("RAG_HABILITADO", "true").lower() != "false"
