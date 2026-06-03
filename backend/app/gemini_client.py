import logging
from typing import Literal

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.config import GEMINI_API_KEY
from app.prompts import SYSTEM_PROMPT_SOCRATICO

logger = logging.getLogger(__name__)

# Singleton: se instancia una vez al cargar el módulo y se reutiliza en cada request
_client = genai.Client(api_key=GEMINI_API_KEY)

MODELO = "gemini-2.5-flash"


class RespuestaTutor(BaseModel):
    nivel: Literal["N1", "N2", "N3", "N4"]
    motor_negacion_activado: bool
    paradigma_detectado: Literal["IMP", "OO", "FN", "LOG"] | None
    respuesta: str
    razon_nivel: str


_FALLBACK = RespuestaTutor(
    nivel="N1",
    motor_negacion_activado=False,
    paradigma_detectado=None,
    respuesta="Tuve un problema técnico, ¿podrías reformular tu pregunta?",
    razon_nivel="Fallback por error de API",
)


def generar_respuesta_socratica(mensaje_estudiante: str) -> RespuestaTutor:
    try:
        response = _client.models.generate_content(
            model=MODELO,
            contents=mensaje_estudiante,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT_SOCRATICO,
                response_mime_type="application/json",
                response_schema=RespuestaTutor,
            ),
        )
        if response.parsed is None:
            raise ValueError("Gemini devolvió JSON no parseable")
        return response.parsed
    except Exception as exc:
        logger.error("Gemini error: %s", exc)
        return _FALLBACK
