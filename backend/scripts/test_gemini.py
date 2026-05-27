"""Script de prueba: conexión con Google Gemini via google-genai SDK."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Carga .env desde la raíz de backend/ (un nivel arriba de scripts/)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def main() -> None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "tu_key_aqui":
        print("Error: GEMINI_API_KEY no configurada.")
        print("  1. Copia .env.example a .env")
        print("  2. Reemplaza 'tu_key_aqui' con tu key de https://aistudio.google.com/")
        sys.exit(1)

    prompt = "Explícame en una sola frase qué es el método socrático en pedagogía."

    print("=" * 60)
    print("Tutor Socrático — prueba de conexión Gemini")
    print("=" * 60)
    print(f"Modelo : gemini-2.5-flash")
    print(f"Prompt : {prompt}")
    print("-" * 60)

    try:
        from google import genai  # import tardío para que el error de key sea primero

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        print("Respuesta:")
        print(response.text)
        print("=" * 60)

    except KeyboardInterrupt:
        print("\nInterrumpido.")
        sys.exit(0)

    except Exception as exc:
        msg = str(exc)
        kind = type(exc).__name__

        if any(k in msg for k in ("API_KEY_INVALID", "API key", "401", "403", "PERMISSION_DENIED")):
            print("Error de autenticación: la API key es inválida o sin permisos.")
            print(f"  Detalle: {exc}")
        elif any(k in kind for k in ("ConnectionError", "TimeoutError", "ConnectTimeout")):
            print("Error de red: verifica tu conexión a internet.")
            print(f"  Detalle: {exc}")
        elif "404" in msg or "not found" in msg.lower():
            print("Modelo no encontrado. Verifica que 'gemini-2.5-flash' esté disponible.")
            print(f"  Detalle: {exc}")
        else:
            print(f"Error inesperado ({kind}): {exc}")

        sys.exit(1)


if __name__ == "__main__":
    main()
