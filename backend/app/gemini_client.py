import logging

from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY
from app.prompts import SYSTEM_PROMPT_SOCRATICO

logger = logging.getLogger(__name__)

# Singleton: se instancia una vez al cargar el módulo y se reutiliza en cada request
_client = genai.Client(api_key=GEMINI_API_KEY)

MODELO = "gemini-2.5-flash"

_FALLBACK = (
    "Lo siento, en este momento no puedo procesar tu consulta. "
    "Por favor intenta de nuevo en unos momentos."
)


def generar_respuesta_socratica(mensaje_estudiante: str) -> str:
    try:
        response = _client.models.generate_content(
            model=MODELO,
            contents=mensaje_estudiante,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT_SOCRATICO,
            ),
        )
        return response.text
    except Exception as exc:
        logger.error("Gemini error: %s", exc)
        return _FALLBACK
