"""Recuperación del material del curso pertinente a la duda del estudiante.

Orquesta las tres piezas anteriores: convierte la consulta en vector, la busca
en el índice y devuelve los fragmentos que superan el umbral de similitud.

Toda falla —índice ausente, API caída, recuperación desactivada— se resuelve
devolviendo una lista vacía y registrando el motivo. El tutor debe seguir
respondiendo sin material de apoyo antes que dejar de responder.
"""

import logging

from pydantic import BaseModel

from app.config import (
    INDICE_DIR,
    RAG_HABILITADO,
    RAG_MARGEN_RELATIVO,
    RAG_TOP_K,
    RAG_UMBRAL_SIMILITUD,
)
from app.rag.almacen import AlmacenVectorial, Resultado
from app.rag.documentos import SEPARADOR_ENCABEZADO
from app.rag.embeddings import embeber_consulta

logger = logging.getLogger(__name__)

# Turnos previos que se anteponen a la consulta para darle contexto
_TURNOS_DE_CONTEXTO = 2

_almacen: AlmacenVectorial | None = None
_almacen_cargado = False


class Fuente(BaseModel):
    """Referencia al material consultado, visible para el estudiante."""

    titulo: str
    seccion: str
    paradigma: str
    similitud: float


def _obtener_almacen() -> AlmacenVectorial | None:
    """Carga el índice una sola vez y lo conserva en memoria."""
    global _almacen, _almacen_cargado

    if not _almacen_cargado:
        _almacen = AlmacenVectorial.cargar(INDICE_DIR)
        _almacen_cargado = True

    return _almacen


def reiniciar_almacen() -> None:
    """Olvida el índice cargado para que la próxima consulta lo relea."""
    global _almacen, _almacen_cargado
    _almacen = None
    _almacen_cargado = False


def construir_consulta(mensaje: str, turnos_previos: list[str] | None = None) -> str:
    """Compone el texto que se usará para buscar en el corpus.

    Un mensaje como "no sé cómo seguir" no contiene ningún término con el que
    buscar: el tema vive en los turnos anteriores de la conversación. Anteponer
    los últimos turnos recupera el asunto del que se está hablando.
    """
    if not turnos_previos:
        return mensaje

    recientes = [turno.strip() for turno in turnos_previos[-_TURNOS_DE_CONTEXTO:] if turno.strip()]

    if not recientes:
        return mensaje

    return f"{' '.join(recientes)}\n\n{mensaje}"


def recuperar(consulta: str, paradigma: str | None = None) -> list[Resultado]:
    """Devuelve los fragmentos del corpus pertinentes a la consulta."""
    if not RAG_HABILITADO:
        logger.debug("Recuperación desactivada por configuración")
        return []

    if not consulta.strip():
        return []

    almacen = _obtener_almacen()
    if almacen is None:
        return []

    try:
        vector = embeber_consulta(consulta)
    except Exception as exc:
        logger.error("No se pudo embeber la consulta, se responde sin contexto: %s", exc)
        return []

    resultados = almacen.buscar(
        vector,
        k=RAG_TOP_K,
        umbral=RAG_UMBRAL_SIMILITUD,
        margen=RAG_MARGEN_RELATIVO,
        paradigma=paradigma,
    )

    if resultados:
        logger.info(
            "Recuperados %d fragmento(s) [%s]",
            len(resultados),
            ", ".join(f"{r.fragmento.seccion} {r.similitud:.2f}" for r in resultados),
        )
    else:
        logger.info(
            "La consulta no alcanzó el piso de %.2f; se responde sin material de apoyo",
            RAG_UMBRAL_SIMILITUD,
        )

    return resultados


def formatear_contexto(resultados: list[Resultado]) -> str:
    """Arma el bloque de material del curso que se adjunta al prompt."""
    if not resultados:
        return ""

    bloques = []

    for resultado in resultados:
        fragmento = resultado.fragmento
        encabezado = f"### {fragmento.titulo} — {fragmento.seccion}"
        # El texto indexado lleva antepuesto el encabezado para la búsqueda;
        # aquí se reemplaza por uno con formato en vez de repetirlo
        cuerpo = fragmento.texto.split(SEPARADOR_ENCABEZADO, 1)[-1]
        bloques.append(f"{encabezado}\n{cuerpo}")

    return "\n\n".join(bloques)


def a_fuentes(resultados: list[Resultado]) -> list[Fuente]:
    """Traduce los resultados a las referencias que verá el estudiante."""
    return [
        Fuente(
            titulo=resultado.fragmento.titulo,
            seccion=resultado.fragmento.seccion,
            paradigma=resultado.fragmento.paradigma,
            similitud=round(resultado.similitud, 3),
        )
        for resultado in resultados
    ]


def estado() -> dict:
    """Describe la situación del índice, para diagnóstico desde la API."""
    almacen = _obtener_almacen()

    if almacen is None:
        return {
            "habilitado": RAG_HABILITADO,
            "indice_disponible": False,
            "fragmentos": 0,
            "paradigmas": [],
            "top_k": RAG_TOP_K,
            "umbral": RAG_UMBRAL_SIMILITUD,
            "margen": RAG_MARGEN_RELATIVO,
        }

    return {
        "habilitado": RAG_HABILITADO,
        "indice_disponible": True,
        "fragmentos": len(almacen),
        "paradigmas": sorted(almacen.paradigmas),
        "modelo": almacen.metadatos.get("modelo"),
        "actualizado": almacen.metadatos.get("actualizado"),
        "top_k": RAG_TOP_K,
        "umbral": RAG_UMBRAL_SIMILITUD,
        "margen": RAG_MARGEN_RELATIVO,
    }
