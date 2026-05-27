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
