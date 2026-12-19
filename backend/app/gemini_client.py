import logging
from typing import Literal

from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from app.config import GEMINI_API_KEY
from app.prompts import construir_instruccion
from app.rag.recuperador import (
    Fuente,
    a_fuentes,
    construir_consulta,
    formatear_contexto,
    recuperar,
)

logger = logging.getLogger(__name__)

# Singleton: se instancia una vez al cargar el módulo y se reutiliza en cada request
_client = genai.Client(api_key=GEMINI_API_KEY)

MODELO = "gemini-2.5-flash"


class MensajeHistorial(BaseModel):
    rol: Literal["estudiante", "tutor"]
    texto: str


class RespuestaGenerada(BaseModel):
    """Lo que produce el modelo.

    Es el esquema de salida estructurada que se le entrega a Gemini. Las fuentes
    quedan deliberadamente fuera: provienen del recuperador, y pedírselas al
    modelo lo habilitaría a inventar referencias a secciones que no consultó.
    """

    nivel: Literal["N1", "N2", "N3", "N4"]
    motor_negacion_activado: bool
    paradigma_detectado: Literal["IMP", "OO", "FN", "LOG"] | None
    respuesta: str
    razon_nivel: str


class RespuestaTutor(RespuestaGenerada):
    """Lo que devuelve la API: la respuesta del modelo más el material citado."""

    fuentes: list[Fuente] = Field(default_factory=list)


_FALLBACK = RespuestaTutor(
    nivel="N1",
    motor_negacion_activado=False,
    paradigma_detectado=None,
    respuesta="Tuve un problema técnico, ¿podrías reformular tu pregunta?",
    razon_nivel="Fallback por error de API",
)


def generar_respuesta_socratica(
    mensaje_estudiante: str,
    historial: list[MensajeHistorial] | None = None,
    paradigma: str | None = None,
) -> RespuestaTutor:
    historial = historial or []

    # Buscar material del curso antes de llamar al modelo. La consulta incluye
    # los turnos previos porque un mensaje breve suele no contener el tema.
    resultados = recuperar(
        construir_consulta(mensaje_estudiante, [msg.texto for msg in historial]),
        paradigma,
    )
    contexto = formatear_contexto(resultados)

    try:
        contents = []
        for msg in historial:
            if msg.rol == "estudiante":
                contents.append(types.UserContent(msg.texto))
            else:
                contents.append(types.ModelContent(msg.texto))
        contents.append(types.UserContent(mensaje_estudiante))

        response = _client.models.generate_content(
            model=MODELO,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=construir_instruccion(contexto),
                response_mime_type="application/json",
                response_schema=RespuestaGenerada,
            ),
        )
        if response.parsed is None:
            raise ValueError("Gemini devolvió JSON no parseable")

        # Las fuentes se adjuntan desde el recuperador, no desde el modelo
        return RespuestaTutor(
            **response.parsed.model_dump(),
            fuentes=a_fuentes(resultados),
        )
    except Exception as exc:
        logger.error("Gemini error: %s", exc)
        return _FALLBACK
