"""Almacén vectorial persistente del corpus.

El corpus de un curso son decenas o cientos de fragmentos, no millones, así que
una matriz de NumPy en memoria resuelve la búsqueda en microsegundos sin
introducir la dependencia y la operación de un motor vectorial externo. Los
vectores están normalizados al guardarse, de modo que la similitud del coseno se
reduce a un único producto matriz-vector.

El índice se guarda en dos archivos: los vectores en formato binario de NumPy y
los fragmentos con sus metadatos en JSON, legible para poder inspeccionarlo.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from pydantic import BaseModel

from app.rag.documentos import Fragmento

logger = logging.getLogger(__name__)

_ARCHIVO_VECTORES = "vectores.npy"
_ARCHIVO_FRAGMENTOS = "fragmentos.json"


class Resultado(BaseModel):
    """Un fragmento recuperado junto a su similitud con la consulta."""

    fragmento: Fragmento
    similitud: float


class AlmacenVectorial:
    """Índice en memoria de los fragmentos del corpus y sus embeddings."""

    def __init__(
        self,
        fragmentos: list[Fragmento],
        vectores: np.ndarray,
        metadatos: dict | None = None,
    ) -> None:
        if len(fragmentos) != vectores.shape[0]:
            raise ValueError(
                f"Desajuste del índice: {len(fragmentos)} fragmentos "
                f"frente a {vectores.shape[0]} vectores"
            )

        self.fragmentos = fragmentos
        self.vectores = vectores
        self.metadatos = metadatos or {}

    def __len__(self) -> int:
        return len(self.fragmentos)

    @property
    def paradigmas(self) -> set[str]:
        return {fragmento.paradigma for fragmento in self.fragmentos}

    def buscar(
        self,
        vector_consulta: np.ndarray,
        k: int = 4,
        umbral: float = 0.0,
        margen: float | None = None,
        paradigma: str | None = None,
    ) -> list[Resultado]:
        """Devuelve los fragmentos más similares a la consulta.

        El filtrado es en dos pasos y no por un único umbral. Los embeddings de
        Gemini tienen un piso de similitud alto: incluso un texto sin relación
        con el corpus puntúa alrededor de 0.5, y se midió hasta 0.65 sobre
        consultas de prueba deliberadamente ajenas. Un umbral lo bastante alto
        para rechazar ese ruido descarta también los fragmentos de apoyo de una
        consulta legítima, y uno lo bastante bajo para conservarlos deja pasar
        ruido.

        Por eso `umbral` se aplica solo al mejor resultado, como piso para
        decidir si la consulta tiene algo que ver con el corpus, y `margen` fija
        cuánto puede alejarse un fragmento del mejor para seguir acompañándolo.

        Si se indica un paradigma, la búsqueda se restringe a ese material y al
        material transversal marcado como GEN, porque una duda sobre recursión
        en Haskell no se aclara con la sección de herencia.
        """
        if len(self) == 0:
            return []

        # Ambos lados están normalizados, así que el producto punto es el coseno
        similitudes = self.vectores @ vector_consulta

        indices_candidatos = np.arange(len(self.fragmentos))

        if paradigma:
            permitidos = {paradigma.upper(), "GEN"}
            mascara = np.array(
                [fragmento.paradigma in permitidos for fragmento in self.fragmentos]
            )
            indices_candidatos = indices_candidatos[mascara]

            if indices_candidatos.size == 0:
                logger.warning("El índice no contiene material del paradigma %s", paradigma)
                return []

        puntajes = similitudes[indices_candidatos]

        # Ordenar de mayor a menor y quedarse con los k primeros
        orden = np.argsort(-puntajes)[:k]

        resultados = [
            Resultado(
                fragmento=self.fragmentos[int(indices_candidatos[posicion])],
                similitud=float(puntajes[posicion]),
            )
            for posicion in orden
        ]

        if not resultados:
            return []

        # Si ni el mejor fragmento alcanza el piso, la consulta no trata sobre
        # nada que esté en el corpus y es preferible no adjuntar material
        mejor = resultados[0].similitud
        if mejor < umbral:
            return []

        if margen is None:
            return resultados

        # Conservar los que acompañan de cerca al mejor resultado
        corte = mejor - margen
        return [resultado for resultado in resultados if resultado.similitud >= corte]

    def guardar(self, directorio: Path) -> None:
        """Escribe el índice en disco."""
        directorio.mkdir(parents=True, exist_ok=True)

        np.save(directorio / _ARCHIVO_VECTORES, self.vectores)

        contenido = {
            "metadatos": {
                **self.metadatos,
                "actualizado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "fragmentos": len(self.fragmentos),
            },
            "fragmentos": [fragmento.model_dump() for fragmento in self.fragmentos],
        }

        (directorio / _ARCHIVO_FRAGMENTOS).write_text(
            json.dumps(contenido, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        logger.info("Índice guardado en %s (%d fragmentos)", directorio, len(self.fragmentos))

    @classmethod
    def cargar(cls, directorio: Path) -> "AlmacenVectorial | None":
        """Lee el índice del disco, o devuelve None si todavía no existe.

        Devolver None en lugar de fallar permite que la API arranque sin índice:
        el tutor responde sin material de apoyo hasta que se ejecute el
        indexador, en vez de quedar inutilizable.
        """
        archivo_vectores = directorio / _ARCHIVO_VECTORES
        archivo_fragmentos = directorio / _ARCHIVO_FRAGMENTOS

        if not archivo_vectores.exists() or not archivo_fragmentos.exists():
            logger.warning(
                "No hay índice en %s. Ejecute: python backend/scripts/indexar_corpus.py",
                directorio,
            )
            return None

        try:
            vectores = np.load(archivo_vectores)
            contenido = json.loads(archivo_fragmentos.read_text(encoding="utf-8"))
            fragmentos = [Fragmento(**datos) for datos in contenido["fragmentos"]]

            almacen = cls(fragmentos, vectores, contenido.get("metadatos", {}))
            logger.info("Índice cargado: %d fragmento(s)", len(almacen))
            return almacen
        except Exception as exc:
            logger.error("El índice de %s está corrupto o es incompatible: %s", directorio, exc)
            return None
