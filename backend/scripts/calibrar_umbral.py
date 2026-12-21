"""Mide dónde separar las consultas del curso de las ajenas.

El umbral de similitud no se puede elegir a ojo: depende del modelo de
embeddings y del corpus indexado. Este script embebe dos bancos de consultas
—unas sobre el material del curso y otras deliberadamente ajenas— y reporta
cómo quedan sus puntajes, para elegir el piso con datos en lugar de intuición.

Hay que volver a ejecutarlo cada vez que cambie el corpus o el modelo.

Uso, desde la raíz del repositorio y con el entorno virtual activo:

    python backend/scripts/calibrar_umbral.py
"""

import logging
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# La consola de Windows usa cp1252 por defecto y no puede representar los
# caracteres del reporte, lo que abortaría el script al imprimir
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from app.config import INDICE_DIR  # noqa: E402
from app.rag.almacen import AlmacenVectorial  # noqa: E402
from app.rag.embeddings import embeber_consulta  # noqa: E402

logging.basicConfig(level=logging.WARNING, format="%(levelname)s:     %(message)s")

# Consultas que SÍ deberían recuperar material. Incluyen deliberadamente
# mensajes con código, porque son los que más abajo puntúan: el corpus es prosa
# y el código diluye el embedding de la consulta.
CONSULTAS_DEL_CURSO = [
    "Mi funcion suma da mal el resultado, el caso base devuelve 1",
    "Mi funcion suma en Haskell da un resultado mas grande. Tengo suma [] = 1 y suma (x:xs) = x + suma xs",
    "Escribi esto y falla:\n\nfactorial 0 = 0\nfactorial n = n * factorial (n-1)\n\nme da siempre cero",
    "class Cuadrado extends Rectangulo { void setAncho(int a){...} } por que esto esta mal?",
    "padre(juan,maria). abuelo(X,Z) :- padre(X,Y), padre(Y,Z). por que no devuelve todas las soluciones?",
    "Por que mi ciclo recorre un elemento de mas?",
    "Cuando uso herencia y cuando composicion?",
    "No entiendo que hace el corte en Prolog",
    "Que es un invariante de ciclo",
    "Cual es la diferencia entre map filter y fold",
    "que significa que una funcion sea pura",
    "como unifica Prolog dos terminos",
    "por que mi recursion desborda la pila",
    "para que sirve una interfaz",
]

# Consultas que NO deberían recuperar nada: ni saludos, ni temas de otras
# materias, ni texto sin sentido.
CONSULTAS_AJENAS = [
    "Como se hace una pizza napolitana",
    "asdfgh qwerty",
    "cual es la capital de Francia",
    "me duele la cabeza",
    "cuanto cuesta un celular",
    "hola",
    "buenas, como estas?",
    "el partido de ayer estuvo bueno",
    "3847 2983 1029",
    "Como configuro Docker para desplegar mi app?",
    "que pelicula me recomiendas",
]


def _mejor_puntaje(almacen: AlmacenVectorial, consulta: str) -> tuple[float, str]:
    vector = embeber_consulta(consulta)
    resultados = almacen.buscar(vector, k=1, umbral=0.0)

    if not resultados:
        return 0.0, "-"

    return resultados[0].similitud, resultados[0].fragmento.seccion


def main() -> int:
    almacen = AlmacenVectorial.cargar(INDICE_DIR)

    if almacen is None:
        print("No hay índice. Ejecute primero: python backend/scripts/indexar_corpus.py")
        return 1

    print(f"Índice: {len(almacen)} fragmentos | modelo {almacen.metadatos.get('modelo')}\n")

    grupos: dict[str, list[float]] = {}

    for etiqueta, consultas in (
        ("DEL CURSO", CONSULTAS_DEL_CURSO),
        ("AJENAS", CONSULTAS_AJENAS),
    ):
        print(f"--- {etiqueta}")
        puntajes = []

        for consulta in consultas:
            puntaje, seccion = _mejor_puntaje(almacen, consulta)
            puntajes.append(puntaje)
            etiqueta_consulta = consulta.replace("\n", " ")[:52]
            print(f"  {puntaje:.3f}  {etiqueta_consulta:<54} {seccion[:34]}")

        grupos[etiqueta] = puntajes
        print(
            f"  → min={min(puntajes):.3f} max={max(puntajes):.3f} "
            f"media={statistics.mean(puntajes):.3f}\n"
        )

    piso_curso = min(grupos["DEL CURSO"])
    techo_ajenas = max(grupos["AJENAS"])
    separacion = piso_curso - techo_ajenas

    print(f"Consulta del curso más baja : {piso_curso:.3f}")
    print(f"Consulta ajena más alta     : {techo_ajenas:.3f}")
    print(f"Separación                  : {separacion:+.3f}")

    if separacion <= 0:
        print(
            "\nLos grupos se solapan: ningún umbral los separa del todo. "
            "Conviene ampliar el corpus o revisar las consultas de prueba."
        )
        return 1

    sugerido = round(techo_ajenas + separacion / 2, 3)
    print(f"\nUmbral sugerido (punto medio): {sugerido}")
    print(f"Configúrelo con  RAG_UMBRAL_SIMILITUD={sugerido}")

    if separacion < 0.03:
        print(
            "\nAviso: la separación es estrecha. El umbral funcionará sobre este "
            "banco de consultas, pero no sobrevivirá sin ajuste a un corpus distinto."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
