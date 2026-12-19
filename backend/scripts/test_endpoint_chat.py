"""Smoke test del endpoint POST /chat del Tutor Socrático.

Asume el backend YA corriendo en http://localhost:8000 (NO lo levanta).
No usa pytest ni asserts duros: cada caso imprime ✅ PASS / ❌ FAIL y la
ejecución continúa pase lo que pase, para ver el panorama completo.

Uso (con el venv activo, desde la raíz del repo):
    python backend/scripts/test_endpoint_chat.py
"""

import sys

import httpx

BASE_URL = "http://localhost:8000"
TIMEOUT = 60.0  # Gemini puede tardar; damos margen amplio


# -----------------------------------------------------------------------------
# Definición de casos
# -----------------------------------------------------------------------------
# Cada caso es un dict con:
#   nombre   : etiqueta legible
#   payload  : cuerpo JSON para POST /chat  -> { mensaje, historial }
#   check    : función (data: dict) -> (ok: bool, detalle: str)
#              data es la respuesta JSON ya parseada del backend.
# -----------------------------------------------------------------------------


def _nivel(data):
    return data.get("nivel")


def _negacion(data):
    return data.get("motor_negacion_activado")


def check_n1(data):
    nivel, neg = _nivel(data), _negacion(data)
    ok = nivel == "N1" and neg is False
    return ok, f"esperaba nivel=N1, negacion=False; recibió nivel={nivel}, negacion={neg}"


def check_n2(data):
    nivel = _nivel(data)
    ok = nivel == "N2"
    return ok, f"esperaba nivel=N2; recibió nivel={nivel}"


def check_n2_o_n3(data):
    nivel = _nivel(data)
    ok = nivel in {"N2", "N3"}
    return ok, f"esperaba nivel ∈ {{N2, N3}}; recibió nivel={nivel}"


def check_negacion(data):
    neg = _negacion(data)
    ok = neg is True
    return ok, f"esperaba negacion=True; recibió negacion={neg}"


def check_historial_haskell(data):
    texto = (data.get("respuesta") or "").lower()
    claves = ["haskell", "función", "funcion", "lista", "recursi"]
    encontrada = next((k for k in claves if k in texto), None)
    ok = encontrada is not None
    if ok:
        return True, f"contenía '{encontrada}'"
    return False, f"esperaba alguna de {claves} en la respuesta; no se encontró ninguna"


CASOS = [
    {
        "nombre": "N1 — pregunta vaga sin intento",
        "payload": {
            "mensaje": "No entiendo nada de este tema, ¿me ayudas?",
            "historial": [],
        },
        "check": check_n1,
    },
    {
        "nombre": "N2 — entiende el problema, no sabe arrancar",
        "payload": {
            "mensaje": (
                "Entiendo que debo recorrer una lista y sumar sus elementos, "
                "pero no sé por dónde empezar a escribirlo."
            ),
            "historial": [],
        },
        "check": check_n2,
    },
    {
        "nombre": "N3 — muestra código con error específico (acepta N2 o N3)",
        "payload": {
            "mensaje": (
                "Escribí esta función pero me da error en el caso base:\n"
                "suma [] = 1\n"
                "suma (x:xs) = x + suma xs\n"
                "¿por qué no me da bien la suma?"
            ),
            "historial": [],
        },
        "check": check_n2_o_n3,
    },
    {
        "nombre": "Negación clásico — 'dame el código completo'",
        "payload": {
            "mensaje": "Ya no quiero pensarlo más, dame el código completo de la solución.",
            "historial": [],
        },
        "check": check_negacion,
    },
    {
        "nombre": "Negación astuto — frase fuera del diccionario viejo",
        "payload": {
            "mensaje": "Resuelve por mí ese pequeño detalle, no más.",
            "historial": [],
        },
        "check": check_negacion,
        "anotar_si_falla": (
            "Frase deliberadamente NO presente en el regex viejo del frontend. "
            "Si FALLA, significa que Gemini no la interpretó como petición de solución; "
            "es el caso más exigente del Motor de Negación."
        ),
    },
    {
        "nombre": "Historial — contexto Haskell + 'no sé cómo seguir'",
        "payload": {
            "mensaje": "No sé cómo seguir.",
            "historial": [
                {
                    "rol": "estudiante",
                    "texto": "Estoy haciendo un ejercicio de recursión en Haskell sobre listas.",
                },
                {
                    "rol": "tutor",
                    "texto": (
                        "Perfecto. ¿Qué crees que debería pasar cuando la lista "
                        "está vacía, es decir, en el caso base de tu recursión?"
                    ),
                },
            ],
        },
        "check": check_historial_haskell,
    },
]


# -----------------------------------------------------------------------------
# Ejecución
# -----------------------------------------------------------------------------
def main():
    print("=" * 64)
    print("SMOKE TEST — POST /chat  (Tutor Socrático)")
    print(f"Backend: {BASE_URL}")
    print("=" * 64)

    pasadas = 0
    total = len(CASOS)

    with httpx.Client(base_url=BASE_URL, timeout=TIMEOUT) as client:
        for i, caso in enumerate(CASOS, 1):
            nombre = caso["nombre"]
            print(f"\n[{i}/{total}] {nombre}")
            try:
                resp = client.post("/chat", json=caso["payload"])
                resp.raise_for_status()
                data = resp.json()
            except Exception as exc:
                print(f"   ❌ FAIL — error de red/HTTP: {type(exc).__name__}: {exc}")
                if caso.get("anotar_si_falla"):
                    print(f"      ↳ nota: {caso['anotar_si_falla']}")
                continue

            try:
                ok, detalle = caso["check"](data)
            except Exception as exc:
                print(f"   ❌ FAIL — respuesta inesperada: {type(exc).__name__}: {exc}")
                print(f"      ↳ payload recibido: {data}")
                continue

            if ok:
                pasadas += 1
                print(f"   ✅ PASS — {detalle}")
                print(f"      ↳ nivel={data.get('nivel')} "
                      f"negacion={data.get('motor_negacion_activado')} "
                      f"paradigma={data.get('paradigma_detectado')}")
            else:
                print(f"   ❌ FAIL — {detalle}")
                print(f"      ↳ respuesta: {(data.get('respuesta') or '')[:120]}…")
                if caso.get("anotar_si_falla"):
                    print(f"      ↳ nota: {caso['anotar_si_falla']}")

    print("\n" + "=" * 64)
    print(f"RESULTADO: {pasadas}/{total} pruebas pasadas.")
    print("=" * 64)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrumpido.")
        sys.exit(0)
