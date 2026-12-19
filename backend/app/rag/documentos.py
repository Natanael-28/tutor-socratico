"""Carga y troceado del corpus del curso.

Los documentos se dividen por secciones de nivel 2 en lugar de por una ventana
fija de caracteres. En apuntes académicos cada sección desarrolla una idea
completa, así que cortar por encabezado produce fragmentos que se entienden
solos: recuperar "Recursión y casos base" devuelve la explicación entera y no
media frase sobre el caso base.

Solo cuando una sección excede el tamaño máximo se divide en ventanas con
solape, para no partir una idea justo en el límite.
"""

import hashlib
import logging
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

logger = logging.getLogger(__name__)

# Una sección más larga que esto se divide en ventanas solapadas
MAX_CARACTERES_FRAGMENTO = 1800

# Caracteres repetidos entre ventanas consecutivas, para no cortar una idea al medio
SOLAPE_CARACTERES = 200

# Secciones más cortas que esto se descartan: suelen ser encabezados sueltos
MIN_CARACTERES_FRAGMENTO = 80

# Separa el encabezado antepuesto del cuerpo dentro del texto indexado.
# El recuperador lo usa para volver a dividirlos al armar el contexto.
SEPARADOR_ENCABEZADO = "\n\n"

Paradigma = Literal["IMP", "OO", "FN", "LOG", "GEN"]

_PARADIGMAS_VALIDOS = {"IMP", "OO", "FN", "LOG", "GEN"}


class Fragmento(BaseModel):
    """Unidad mínima de recuperación: una sección del corpus."""

    id: str
    texto: str
    titulo: str
    seccion: str
    paradigma: Paradigma
    fuente: str
    posicion: int


def _separar_metadatos(contenido: str) -> tuple[dict[str, str], str]:
    """Separa el bloque de metadatos inicial del cuerpo del documento.

    Se acepta el formato delimitado por líneas de tres guiones con pares
    `clave: valor`. No se usa un analizador de YAML completo porque el formato
    del corpus está acotado a eso y evitarlo ahorra una dependencia.
    """
    if not contenido.startswith("---"):
        return {}, contenido

    partes = contenido.split("---", 2)
    if len(partes) < 3:
        return {}, contenido

    metadatos: dict[str, str] = {}
    for linea in partes[1].strip().splitlines():
        if ":" not in linea:
            continue
        clave, _, valor = linea.partition(":")
        metadatos[clave.strip().lower()] = valor.strip()

    return metadatos, partes[2].lstrip("\n")


def _dividir_seccion_larga(texto: str) -> list[str]:
    """Parte una sección extensa en ventanas con solape, cortando en párrafos."""
    if len(texto) <= MAX_CARACTERES_FRAGMENTO:
        return [texto]

    ventanas: list[str] = []
    parrafos = texto.split("\n\n")
    actual = ""

    for parrafo in parrafos:
        candidato = f"{actual}\n\n{parrafo}" if actual else parrafo

        if len(candidato) <= MAX_CARACTERES_FRAGMENTO:
            actual = candidato
            continue

        if actual:
            ventanas.append(actual)
            # Arrastrar el final de la ventana anterior para conservar contexto
            cola = actual[-SOLAPE_CARACTERES:]
            actual = f"{cola}\n\n{parrafo}"
        else:
            # Un único párrafo más largo que el máximo: se corta por tamaño
            for inicio in range(0, len(parrafo), MAX_CARACTERES_FRAGMENTO):
                ventanas.append(parrafo[inicio:inicio + MAX_CARACTERES_FRAGMENTO])
            actual = ""

    if actual:
        ventanas.append(actual)

    return ventanas


def _identificador(fuente: str, seccion: str, posicion: int, texto: str) -> str:
    """Genera un identificador estable y sensible al contenido.

    Incluir el texto en el resumen permite que el indexador detecte que una
    sección cambió sin necesidad de guardar su contenido anterior.
    """
    semilla = f"{fuente}|{seccion}|{posicion}|{texto}".encode("utf-8")
    return hashlib.sha256(semilla).hexdigest()[:16]


def trocear_documento(contenido: str, fuente: str) -> list[Fragmento]:
    """Convierte el contenido de un documento en fragmentos recuperables."""
    metadatos, cuerpo = _separar_metadatos(contenido)

    titulo = metadatos.get("titulo") or Path(fuente).stem.replace("-", " ").capitalize()
    paradigma = metadatos.get("paradigma", "GEN").upper()

    if paradigma not in _PARADIGMAS_VALIDOS:
        logger.warning(
            "%s declara el paradigma '%s', que no es válido; se indexa como GEN",
            fuente,
            paradigma,
        )
        paradigma = "GEN"

    # Dividir conservando el encabezado de cada sección
    bloques = re.split(r"^##\s+(.+)$", cuerpo, flags=re.MULTILINE)

    # El primer elemento es el texto previo al primer encabezado; se ignora
    secciones = [
        (bloques[i].strip(), bloques[i + 1].strip())
        for i in range(1, len(bloques) - 1, 2)
    ]

    if not secciones:
        logger.warning("%s no contiene secciones de nivel 2; se omite", fuente)
        return []

    fragmentos: list[Fragmento] = []
    posicion = 0

    for seccion, cuerpo_seccion in secciones:
        for ventana in _dividir_seccion_larga(cuerpo_seccion):
            if len(ventana) < MIN_CARACTERES_FRAGMENTO:
                continue

            # El encabezado se antepone al texto indexado: la consulta del
            # estudiante suele parecerse más al título de la sección que al
            # desarrollo, y sin él el fragmento pierde su tema al quedar aislado
            texto_indexado = f"{titulo} — {seccion}{SEPARADOR_ENCABEZADO}{ventana}"

            fragmentos.append(
                Fragmento(
                    id=_identificador(fuente, seccion, posicion, ventana),
                    texto=texto_indexado,
                    titulo=titulo,
                    seccion=seccion,
                    paradigma=paradigma,
                    fuente=fuente,
                    posicion=posicion,
                )
            )
            posicion += 1

    return fragmentos


def cargar_corpus(directorio: Path) -> list[Fragmento]:
    """Lee los documentos Markdown del directorio y devuelve sus fragmentos."""
    if not directorio.is_dir():
        raise FileNotFoundError(f"No existe el directorio del corpus: {directorio}")

    fragmentos: list[Fragmento] = []

    for archivo in sorted(directorio.glob("*.md")):
        # El README documenta el formato del corpus, no es material del curso
        if archivo.name.lower() == "readme.md":
            continue

        contenido = archivo.read_text(encoding="utf-8")
        del_archivo = trocear_documento(contenido, archivo.name)

        logger.info("%s → %d fragmento(s)", archivo.name, len(del_archivo))
        fragmentos.extend(del_archivo)

    return fragmentos
