# Backend — Tutor Socrático

Módulo backend (FastAPI + Python). En este sub-hito solo contiene el script
de prueba de la API de Gemini; el servidor FastAPI se implementa en sub-hitos posteriores.

## Requisitos previos

- Python 3.11 o superior: https://python.org/downloads/
- Una API key de Google AI Studio (gratuita): https://aistudio.google.com/

## Configuración en PowerShell (Windows)

Todos los comandos se ejecutan desde la carpeta `backend/`.

### 1 — Crear el entorno virtual

```powershell
cd backend
python -m venv .venv
```

### 2 — Activar el entorno virtual

```powershell
.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la ejecución de scripts, ejecuta esto una sola vez:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Cuando el venv esté activo verás `(.venv)` al inicio del prompt.

### 3 — Instalar dependencias

```powershell
pip install -r requirements.txt
```

### 4 — Crear el archivo .env con tu API key

```powershell
Copy-Item .env.example .env
```

Abre `.env` en tu editor y reemplaza `tu_key_aqui` con tu API key real:

```
GEMINI_API_KEY=AIza...tu_key_real...
```

Obtén tu key en: https://aistudio.google.com/  
⚠ Nunca subas `.env` al repositorio (ya está en `.gitignore`).

### 5 — Ejecutar el script de prueba

```powershell
python scripts/test_gemini.py
```

Si todo está bien verás algo como:

```
============================================================
Tutor Socrático — prueba de conexión Gemini
============================================================
Modelo : gemini-2.5-flash
Prompt : Explícame en una sola frase qué es el método socrático en pedagogía.
------------------------------------------------------------
Respuesta:
El método socrático es una técnica pedagógica basada en el diálogo
y las preguntas guiadas para que el alumno descubra el conocimiento por sí mismo.
============================================================
```

## Estructura

```
backend/
├── scripts/
│   └── test_gemini.py     # Prueba de conexión con Gemini API
├── .env                   # Tu API key (NO commitear — en .gitignore)
├── .env.example           # Plantilla sin datos sensibles (sí commitear)
├── requirements.txt       # Dependencias Python
└── README.md              # Este archivo
```
