"""Construye el índice vectorial del corpus del curso.

El indexado es incremental: los fragmentos cuyo contenido no cambió conservan el
embedding ya calculado y solo se envían a la API los nuevos o modificados. Como
el identificador de cada fragmento es un resumen de su texto, basta comparar
identificadores para saber qué hay que recalcular.

Uso, desde la raíz del repositorio y con el entorno virtual activo:

    python backend/scripts/indexar_corpus.py
    python backend/scripts/indexar_corpus.py --completo   # recalcula todo
"""

import argparse
import logging
import sys
from pathlib import Path

import numpy as np

# Permitir ejecutar el script directamente sin instalar el paquete
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import CORPUS_DIR, INDICE_DIR  # noqa: E402
from app.rag.almacen import AlmacenVectorial  # noqa: E402
from app.rag.documentos import cargar_corpus  # noqa: E402
from app.rag.embeddings import DIMENSIONES, MODELO_EMBEDDINGS, embeber_documentos  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logger = logging.getLogger("indexador")


def main() -> int:
    parser = argparse.ArgumentParser(description="Indexa el corpus del curso.")
    parser.add_argument(
        "--completo",
        action="store_true",
        help="Recalcula todos los embeddings ignorando el índice existente.",
    )
    args = parser.parse_args()

    logger.info("Corpus: %s", CORPUS_DIR)
    fragmentos = cargar_corpus(CORPUS_DIR)

    if not fragmentos:
        logger.error("El corpus no produjo ningún fragmento. Nada que indexar.")
        return 1

    # Reutilizar los embeddings del índice anterior cuyo fragmento no cambió
    cacheados: dict[str, np.ndarray] = {}

    if not args.completo:
        anterior = AlmacenVectorial.cargar(INDICE_DIR)
        if anterior and anterior.metadatos.get("modelo") == MODELO_EMBEDDINGS:
            cacheados = {
                fragmento.id: anterior.vectores[posicion]
                for posicion, fragmento in enumerate(anterior.fragmentos)
            }
        elif anterior:
            logger.info("El índice previo usa otro modelo de embeddings; se recalcula entero.")

    pendientes = [fragmento for fragmento in fragmentos if fragmento.id not in cacheados]

    logger.info(
        "%d fragmento(s) en total: %d reutilizado(s), %d por calcular",
        len(fragmentos),
        len(fragmentos) - len(pendientes),
        len(pendientes),
    )

    nuevos: dict[str, np.ndarray] = {}

    if pendientes:
        vectores_nuevos = embeber_documentos([fragmento.texto for fragmento in pendientes])
        nuevos = {
            fragmento.id: vectores_nuevos[posicion]
            for posicion, fragmento in enumerate(pendientes)
        }
    else:
        logger.info("Sin cambios en el corpus; no se consume cuota de la API.")

    # Reconstruir la matriz respetando el orden actual del corpus
    vectores = np.array(
        [cacheados.get(fragmento.id, nuevos.get(fragmento.id)) for fragmento in fragmentos],
        dtype=np.float32,
    )

    almacen = AlmacenVectorial(
        fragmentos,
        vectores,
        metadatos={"modelo": MODELO_EMBEDDINGS, "dimensiones": DIMENSIONES},
    )
    almacen.guardar(INDICE_DIR)

    logger.info("Listo. Paradigmas indexados: %s", ", ".join(sorted(almacen.paradigmas)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
