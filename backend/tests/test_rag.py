"""Pruebas del pipeline de recuperación.

Cubren el troceado, el almacén y el recuperador sin tocar la red: los
embeddings se sustituyen por vectores sintéticos, de modo que la suite es
determinista y no consume cuota de la API.
"""

import numpy as np
import pytest

from app.rag import recuperador
from app.rag.almacen import AlmacenVectorial
from app.rag.documentos import Fragmento, trocear_documento

# ── Utilidades ────────────────────────────────────────────────────────────────


def _vector(*componentes: float) -> np.ndarray:
    """Construye un vector normalizado a partir de sus componentes."""
    vector = np.array(componentes, dtype=np.float32)
    return vector / np.linalg.norm(vector)


def _fragmento(identificador: str, paradigma: str = "FN") -> Fragmento:
    return Fragmento(
        id=identificador,
        texto=f"Título — Sección {identificador}\n\nCuerpo de {identificador}.",
        titulo="Título",
        seccion=f"Sección {identificador}",
        paradigma=paradigma,
        fuente="prueba.md",
        posicion=0,
    )


@pytest.fixture
def almacen() -> AlmacenVectorial:
    """Tres fragmentos sobre ejes ortogonales, para controlar la similitud."""
    fragmentos = [
        _fragmento("a", "FN"),
        _fragmento("b", "OO"),
        _fragmento("c", "GEN"),
    ]
    vectores = np.array([_vector(1, 0, 0), _vector(0, 1, 0), _vector(0, 0, 1)])
    return AlmacenVectorial(fragmentos, vectores, {"modelo": "prueba"})


# ── Troceado de documentos ────────────────────────────────────────────────────


def test_trocea_por_secciones_y_lee_metadatos():
    documento = (
        "---\ntitulo: Paradigma funcional\nparadigma: FN\n---\n\n"
        "## Primera\n\n" + "Contenido de la primera sección. " * 5 + "\n\n"
        "## Segunda\n\n" + "Contenido de la segunda sección. " * 5
    )

    fragmentos = trocear_documento(documento, "03-funcional.md")

    assert len(fragmentos) == 2
    assert [f.seccion for f in fragmentos] == ["Primera", "Segunda"]
    assert all(f.titulo == "Paradigma funcional" for f in fragmentos)
    assert all(f.paradigma == "FN" for f in fragmentos)


def test_antepone_titulo_y_seccion_al_texto_indexado():
    documento = "---\ntitulo: Lógico\nparadigma: LOG\n---\n\n## Unificación\n\n" + "Texto. " * 20

    fragmento = trocear_documento(documento, "04-logico.md")[0]

    assert fragmento.texto.startswith("Lógico — Unificación\n\n")


def test_paradigma_invalido_cae_en_generico():
    documento = "---\ntitulo: X\nparadigma: ALGO\n---\n\n## Sección\n\n" + "Texto. " * 20

    assert trocear_documento(documento, "x.md")[0].paradigma == "GEN"


def test_descarta_secciones_demasiado_cortas():
    documento = "---\ntitulo: X\nparadigma: FN\n---\n\n## Corta\n\nDos palabras.\n\n## Larga\n\n" + "Texto. " * 30

    fragmentos = trocear_documento(documento, "x.md")

    assert [f.seccion for f in fragmentos] == ["Larga"]


def test_divide_secciones_largas_conservando_todo_el_contenido():
    parrafos = "\n\n".join(f"Párrafo número {i}. " * 30 for i in range(6))
    documento = f"---\ntitulo: X\nparadigma: IMP\n---\n\n## Extensa\n\n{parrafos}"

    fragmentos = trocear_documento(documento, "x.md")

    assert len(fragmentos) > 1
    # Cada ventana respeta el máximo, con holgura por el encabezado antepuesto
    assert all(len(f.texto) <= 2200 for f in fragmentos)
    # El último párrafo no se pierde en la división
    assert any("Párrafo número 5" in f.texto for f in fragmentos)


def test_documento_sin_secciones_no_produce_fragmentos():
    assert trocear_documento("Texto suelto sin encabezados.", "x.md") == []


def test_el_identificador_cambia_si_cambia_el_contenido():
    """Es lo que permite al indexador saber qué fragmentos recalcular."""
    base = "---\ntitulo: X\nparadigma: FN\n---\n\n## Sección\n\n" + "Texto original. " * 20
    modificado = base.replace("original", "corregido")

    assert trocear_documento(base, "x.md")[0].id != trocear_documento(modificado, "x.md")[0].id
    assert trocear_documento(base, "x.md")[0].id == trocear_documento(base, "x.md")[0].id


# ── Almacén vectorial ─────────────────────────────────────────────────────────


def test_ordena_los_resultados_por_similitud(almacen):
    consulta = _vector(0.9, 0.4, 0.1)

    resultados = almacen.buscar(consulta, k=3, umbral=0.0)

    assert [r.fragmento.id for r in resultados] == ["a", "b", "c"]
    assert resultados[0].similitud > resultados[1].similitud > resultados[2].similitud


def test_el_piso_absoluto_descarta_la_consulta_entera(almacen):
    """Si ni el mejor fragmento alcanza el piso, no se adjunta nada."""
    consulta = _vector(1, 1, 1)  # equidistante: similitud ~0.577 con cada eje

    assert almacen.buscar(consulta, k=3, umbral=0.66) == []
    assert len(almacen.buscar(consulta, k=3, umbral=0.5)) == 3


def test_el_margen_relativo_descarta_solo_a_los_lejanos(almacen):
    consulta = _vector(0.9, 0.85, 0.1)

    # El segundo acompaña de cerca al primero; el tercero queda lejos
    resultados = almacen.buscar(consulta, k=3, umbral=0.5, margen=0.1)

    assert [r.fragmento.id for r in resultados] == ["a", "b"]


def test_el_filtro_por_paradigma_conserva_el_material_transversal(almacen):
    consulta = _vector(0.5, 0.5, 0.5)

    resultados = almacen.buscar(consulta, k=3, umbral=0.0, paradigma="FN")

    # El fragmento de OO queda fuera; el de GEN acompaña al de FN
    assert sorted(r.fragmento.paradigma for r in resultados) == ["FN", "GEN"]


def test_paradigma_sin_material_propio_conserva_el_transversal(almacen):
    """El corpus puede no cubrir un paradigma, pero el material GEN sigue valiendo."""
    resultados = almacen.buscar(_vector(1, 0, 0), umbral=0.0, paradigma="LOG")

    assert [r.fragmento.paradigma for r in resultados] == ["GEN"]


def test_sin_ningun_candidato_devuelve_vacio():
    """Si el índice no tiene ni el paradigma pedido ni material transversal."""
    almacen_sin_gen = AlmacenVectorial(
        [_fragmento("a", "FN"), _fragmento("b", "FN")],
        np.array([_vector(1, 0, 0), _vector(0, 1, 0)]),
    )

    assert almacen_sin_gen.buscar(_vector(1, 0, 0), umbral=0.0, paradigma="LOG") == []


def test_guardar_y_cargar_conserva_fragmentos_y_vectores(almacen, tmp_path):
    almacen.guardar(tmp_path)
    recuperado = AlmacenVectorial.cargar(tmp_path)

    assert recuperado is not None
    assert len(recuperado) == len(almacen)
    assert [f.id for f in recuperado.fragmentos] == [f.id for f in almacen.fragmentos]
    assert np.allclose(recuperado.vectores, almacen.vectores)
    assert recuperado.metadatos["modelo"] == "prueba"


def test_cargar_un_indice_inexistente_devuelve_none(tmp_path):
    """La API debe arrancar sin índice en lugar de fallar."""
    assert AlmacenVectorial.cargar(tmp_path / "no-existe") is None


def test_rechaza_un_indice_descuadrado():
    with pytest.raises(ValueError, match="Desajuste"):
        AlmacenVectorial([_fragmento("a")], np.zeros((2, 3), dtype=np.float32))


# ── Recuperador ───────────────────────────────────────────────────────────────


def test_construir_consulta_antepone_los_turnos_previos():
    consulta = recuperador.construir_consulta(
        "No sé cómo seguir.",
        ["Estoy con recursión en Haskell.", "¿Qué pasa con la lista vacía?"],
    )

    assert "recursión en Haskell" in consulta
    assert consulta.endswith("No sé cómo seguir.")


def test_construir_consulta_sin_historial_devuelve_el_mensaje():
    assert recuperador.construir_consulta("¿Qué es un invariante?") == "¿Qué es un invariante?"


def test_construir_consulta_ignora_turnos_vacios():
    assert recuperador.construir_consulta("Hola", ["   ", ""]) == "Hola"


def test_formatear_contexto_no_repite_el_encabezado(almacen):
    resultados = almacen.buscar(_vector(1, 0, 0), k=1, umbral=0.0)

    contexto = recuperador.formatear_contexto(resultados)

    assert contexto.startswith("### Título — Sección a")
    # El encabezado que lleva el texto indexado no debe aparecer dos veces
    assert contexto.count("Sección a") == 1
    assert "Cuerpo de a." in contexto


def test_formatear_contexto_vacio_sin_resultados():
    assert recuperador.formatear_contexto([]) == ""


def test_a_fuentes_expone_la_referencia_al_estudiante(almacen):
    resultados = almacen.buscar(_vector(1, 0, 0), k=1, umbral=0.0)

    fuentes = recuperador.a_fuentes(resultados)

    assert len(fuentes) == 1
    assert fuentes[0].seccion == "Sección a"
    assert fuentes[0].paradigma == "FN"
    assert 0.0 <= fuentes[0].similitud <= 1.0


def test_recuperar_sin_indice_no_falla(monkeypatch, tmp_path):
    """Sin índice el tutor sigue respondiendo, solo que sin material."""
    monkeypatch.setattr(recuperador, "INDICE_DIR", tmp_path / "vacio")
    recuperador.reiniciar_almacen()

    assert recuperador.recuperar("¿Qué es un invariante de ciclo?") == []

    recuperador.reiniciar_almacen()


def test_recuperar_tolera_que_falle_la_api_de_embeddings(monkeypatch, almacen):
    """Una caída de la API degrada la respuesta, no la interrumpe."""
    def _falla(_texto):
        raise RuntimeError("API no disponible")

    monkeypatch.setattr(recuperador, "embeber_consulta", _falla)
    monkeypatch.setattr(recuperador, "_almacen", almacen)
    monkeypatch.setattr(recuperador, "_almacen_cargado", True)

    assert recuperador.recuperar("cualquier consulta") == []


def test_recuperar_devuelve_los_fragmentos_pertinentes(monkeypatch, almacen):
    monkeypatch.setattr(recuperador, "embeber_consulta", lambda _texto: _vector(1, 0, 0))
    monkeypatch.setattr(recuperador, "_almacen", almacen)
    monkeypatch.setattr(recuperador, "_almacen_cargado", True)
    monkeypatch.setattr(recuperador, "RAG_UMBRAL_SIMILITUD", 0.5)

    resultados = recuperador.recuperar("consulta sobre el primer eje")

    assert [r.fragmento.id for r in resultados] == ["a"]


def test_la_recuperacion_se_puede_desactivar(monkeypatch, almacen):
    monkeypatch.setattr(recuperador, "RAG_HABILITADO", False)
    monkeypatch.setattr(recuperador, "_almacen", almacen)
    monkeypatch.setattr(recuperador, "_almacen_cargado", True)

    assert recuperador.recuperar("consulta cualquiera") == []


def test_consulta_vacia_no_llega_al_indice(monkeypatch):
    def _no_deberia_llamarse(_texto):
        raise AssertionError("no debió embeberse una consulta vacía")

    monkeypatch.setattr(recuperador, "embeber_consulta", _no_deberia_llamarse)

    assert recuperador.recuperar("   ") == []
