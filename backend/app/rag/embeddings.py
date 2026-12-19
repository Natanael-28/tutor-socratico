"""Cliente de embeddings de Gemini para el corpus y las consultas.

Instancia su propio cliente en lugar de reutilizar el de `gemini_client`: ese
módulo pasará a consumir el recuperador para anclar las respuestas, y compartir
el cliente cerraría un ciclo de importaciones entre los dos. El cliente del SDK
es una envoltura sobre HTTP, así que tener dos no implica costo relevante.
"""

import logging
import time

import numpy as np
from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

MODELO_EMBEDDINGS = "gemini-embedding-001"

# El modelo entrega 3072 dimensiones por defecto. Se reducen a 768 porque el
# corpus de un curso cabe de sobra en ese espacio y el índice ocupa la cuarta
# parte en disco y en memoria.
DIMENSIONES = 768

# Cantidad de textos por llamada. La API acepta lotes mayores, pero uno de este
# tamaño mantiene cada petición dentro de un margen holgado de tokens.
TAMANO_LOTE = 50

_REINTENTOS = 3
_ESPERA_INICIAL_SEGUNDOS = 2

_client = genai.Client(api_key=GEMINI_API_KEY)


def _normalizar(vectores: np.ndarray) -> np.ndarray:
    """Lleva cada vector a norma 1.

    Es obligatorio al pedir menos de 3072 dimensiones: en ese caso el modelo
    devuelve el vector truncado sin renormalizar, y sin este paso el producto
    punto deja de equivaler a la similitud del coseno.
    """
    normas = np.linalg.norm(vectores, axis=1, keepdims=True)
    # Evitar división por cero ante un vector nulo inesperado
    normas[normas == 0] = 1.0
    return vectores / normas


def _embeber(textos: list[str], tipo_tarea: str) -> np.ndarray:
    """Solicita los embeddings de una lista de textos con reintentos."""
    if not textos:
        return np.empty((0, DIMENSIONES), dtype=np.float32)

    resultados: list[list[float]] = []

    for inicio in range(0, len(textos), TAMANO_LOTE):
        lote = textos[inicio:inicio + TAMANO_LOTE]
        espera = _ESPERA_INICIAL_SEGUNDOS

        for intento in range(1, _REINTENTOS + 1):
            try:
                respuesta = _client.models.embed_content(
                    model=MODELO_EMBEDDINGS,
                    contents=lote,
                    config=types.EmbedContentConfig(
                        task_type=tipo_tarea,
                        output_dimensionality=DIMENSIONES,
                    ),
                )
                resultados.extend(emb.values for emb in respuesta.embeddings)
                break
            except Exception as exc:
                if intento == _REINTENTOS:
                    logger.error(
                        "Embeddings: lote %d-%d falló tras %d intentos: %s",
                        inicio,
                        inicio + len(lote),
                        _REINTENTOS,
                        exc,
                    )
                    raise
                logger.warning(
                    "Embeddings: intento %d/%d falló (%s); reintentando en %ds",
                    intento,
                    _REINTENTOS,
                    type(exc).__name__,
                    espera,
                )
                time.sleep(espera)
                espera *= 2

    return _normalizar(np.array(resultados, dtype=np.float32))


def embeber_documentos(textos: list[str]) -> np.ndarray:
    """Calcula los embeddings de los fragmentos del corpus.

    Usa el tipo de tarea de indexación, que optimiza los vectores para ser
    buscados. Distinguirlo del tipo de consulta es lo que hace que el espacio
    quede alineado entre pregunta y documento.
    """
    logger.info("Embebiendo %d fragmento(s) del corpus", len(textos))
    return _embeber(textos, "RETRIEVAL_DOCUMENT")


def embeber_consulta(texto: str) -> np.ndarray:
    """Calcula el embedding de la consulta de un estudiante."""
    return _embeber([texto], "RETRIEVAL_QUERY")[0]
