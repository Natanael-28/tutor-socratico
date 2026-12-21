# Tutor Socrático

> Asistente académico que responde con preguntas, no con soluciones, anclado en
> el material del curso "Paradigmas de Programación" de la Universidad de Pamplona.

[![CI](https://github.com/Natanael-28/tutor-socratico/actions/workflows/ci.yml/badge.svg)](https://github.com/Natanael-28/tutor-socratico/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Un asistente de programación convencional resuelve el ejercicio y el estudiante
aprende a pedir soluciones. Este hace lo contrario: detecta cuándo le están
pidiendo la respuesta, se niega, y devuelve la pregunta que desbloquea al
estudiante, usando la terminología de los apuntes de su propio curso.

## Cómo funciona

### Niveles socráticos

El tutor clasifica cada mensaje y responde al nivel que corresponde, sin saltar
etapas:

| Nivel | Cuándo | Qué devuelve |
|---|---|---|
| **N1** | La duda es vaga o no hay intento previo | Una pregunta que aclare qué entendió del enunciado |
| **N2** | Entiende el problema pero no sabe qué aplicar | Una dirección conceptual, sin implementación |
| **N3** | Mostró código o un intento concreto | Una pista dirigida a la decisión clave |
| **N4** | Trae una solución casi completa | Validación de lo correcto y una prueba mental para lo que falta |

### Motor de negación pedagógica

Cuando el estudiante pide la solución directa, el tutor la niega con firmeza y
redirige con una pregunta. La detección la hace el modelo y no una lista de
frases, de modo que también reconoce peticiones indirectas como *"resuelve por
mí ese pequeño detalle"*, que una expresión regular deja pasar.

La negación **tiene prioridad sobre todo lo demás**, incluido el material
recuperado: aunque el tutor tenga a la vista el fragmento de los apuntes que
resolvería el ejercicio, no lo entrega.

### Recuperación del material del curso (RAG)

Antes de responder, el tutor busca en los apuntes del curso los fragmentos
relacionados con la duda y los recibe como contexto. Ese material **no es la
respuesta**: sirve para que el tutor use las definiciones del curso, elija qué
concepto conviene revisar y le diga al estudiante qué sección leer.

```
mensaje + turnos previos
        │
        ├─► embedding de consulta (gemini-embedding-001, 768 dim)
        │
        ├─► búsqueda por coseno sobre el índice del corpus
        │
        ├─► filtrado en dos pasos (piso absoluto + margen relativo)
        │
        └─► fragmentos ──► prompt del tutor ──► pregunta socrática + fuentes
```

El estudiante ve bajo cada respuesta qué secciones se consultaron, así que puede
ir a leerlas.

## Arquitectura

```
tutor-socratico/
├── backend/
│   ├── app/
│   │   ├── main.py            API FastAPI: /chat, /health, /rag/estado
│   │   ├── config.py          Variables de entorno y parámetros del RAG
│   │   ├── gemini_client.py   Llamada al modelo con salida estructurada
│   │   ├── prompts.py         Instrucción de sistema del tutor
│   │   └── rag/
│   │       ├── documentos.py  Carga y troceado del corpus
│   │       ├── embeddings.py  Cliente de embeddings
│   │       ├── almacen.py     Índice vectorial persistente y búsqueda
│   │       └── recuperador.py Orquestación de la recuperación
│   ├── data/corpus/           Material del curso en Markdown
│   ├── scripts/               Indexador, calibrador y prueba de humo
│   └── tests/                 Pruebas del pipeline
├── frontend/                  React + Vite + Tailwind
└── docs/convenciones.md       Convenciones de código y restricciones de diseño
```

## Instalación

Requiere Python 3.12 o superior, Node 20 o superior y una clave de
[Google AI Studio](https://aistudio.google.com/).

```bash
git clone https://github.com/Natanael-28/tutor-socratico.git
cd tutor-socratico
```

### Backend

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate   # en Windows: .venv\Scripts\activate
```

```bash
pip install -r backend/requirements.txt
```

```bash
cp backend/.env.example backend/.env   # y escriba su GEMINI_API_KEY
```

Construya el índice del corpus antes del primer uso:

```bash
python backend/scripts/indexar_corpus.py
```

Levante la API:

```bash
uvicorn app.main:app --reload --app-dir backend
```

### Frontend

```bash
cd frontend && npm install && npm run dev
```

## Variables de entorno

| Variable | Descripción | Valor por defecto |
|---|---|---|
| `GEMINI_API_KEY` | Clave de Google AI Studio | obligatoria |
| `CORPUS_DIR` | Directorio del material del curso | `backend/data/corpus` |
| `INDICE_DIR` | Directorio del índice generado | `backend/data/indice` |
| `RAG_HABILITADO` | Permite apagar la recuperación | `true` |
| `RAG_TOP_K` | Fragmentos máximos por respuesta | `4` |
| `RAG_UMBRAL_SIMILITUD` | Piso de similitud del mejor fragmento | `0.66` |
| `RAG_MARGEN_RELATIVO` | Distancia admitida respecto al mejor | `0.12` |

## El corpus

Los documentos viven en `backend/data/corpus` como Markdown con metadatos:

```markdown
---
titulo: Paradigma funcional
paradigma: FN
---

## Recursión y casos base

Contenido de la sección.
```

Cada sección `##` es una unidad de recuperación independiente. Los cuatro
documentos incluidos son apuntes base, pensados para ser reemplazados por las
notas del docente. Después de cada cambio:

```bash
python backend/scripts/indexar_corpus.py
```

El indexado es incremental: solo se recalculan los fragmentos cuyo contenido
cambió, así que agregar un documento no consume cuota por los anteriores.

## Pruebas

```bash
pip install -r backend/requirements-dev.txt && pytest backend/tests -q
```

27 casos sobre el troceado, el almacén vectorial y el recuperador. Los
embeddings se sustituyen por vectores sintéticos, así que la suite es
determinista, corre en segundos y no consume cuota de la API.

Para probar el tutor completo contra Gemini, con el backend levantado:

```bash
python backend/scripts/test_endpoint_chat.py
```

## Calibración del umbral

```bash
python backend/scripts/calibrar_umbral.py
```

Embebe dos bancos de consultas —unas del curso y otras ajenas— y reporta dónde
queda la frontera entre ambos, con el umbral sugerido. **Hay que volver a
ejecutarlo cada vez que cambie el corpus**, porque el valor depende del material
indexado.

## API

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/health` | Estado del servicio |
| `GET` | `/rag/estado` | Diagnóstico del índice: cobertura, modelo y umbrales |
| `POST` | `/chat` | Mensaje del estudiante, historial y paradigma activo |

```jsonc
// POST /chat
{
  "mensaje": "Mi función suma da un resultado más grande de lo que debería",
  "historial": [{ "rol": "estudiante", "texto": "Estoy con recursión en Haskell" }],
  "paradigma": "FN"
}
```

```jsonc
// Respuesta
{
  "nivel": "N3",
  "motor_negacion_activado": false,
  "paradigma_detectado": "FN",
  "respuesta": "¿Cuál es el elemento neutro de la suma, y qué devuelve tu caso base?",
  "razon_nivel": "El estudiante mostró código con un error específico",
  "fuentes": [
    { "titulo": "Paradigma funcional", "seccion": "Recursión y casos base",
      "paradigma": "FN", "similitud": 0.68 }
  ]
}
```

## Decisiones de diseño

**El corpus se trocea por sección, no por ventana fija.** En apuntes
académicos cada sección desarrolla una idea completa, así que cortar por
encabezado produce fragmentos que se entienden aislados. Recuperar "Recursión y
casos base" devuelve la explicación entera y no media frase.

**Los vectores se normalizan a mano.** A 3072 dimensiones el modelo devuelve
vectores de norma 1, pero al pedir 768 devuelve el vector truncado sin
renormalizar, con norma cercana a 0.58. Sin ese paso el producto punto dejaría
de equivaler a la similitud del coseno.

**El filtrado es en dos pasos y no por un único umbral.** Los embeddings de
Gemini tienen un piso de similitud alto: sobre este corpus, consultas ajenas al
curso puntúan hasta 0.649, y las legítimas que incluyen código bajan hasta
0.664. Un umbral alto descarta material válido y uno bajo deja pasar ruido. Por
eso el piso absoluto se aplica solo al mejor fragmento, para decidir si la
consulta tiene que ver con el corpus, y un margen relativo decide qué
fragmentos lo acompañan. La separación es estrecha y está documentada como tal:
el script de calibración avisa cuando lo es.

**La consulta incluye los turnos previos.** Un mensaje como "no sé cómo seguir"
no tiene con qué buscar; el tema vive en lo que se dijo antes. Aislado no
recupera nada, y con el historial recupera las secciones correctas.

**Las fuentes no las genera el modelo.** El esquema que se le pide a Gemini no
incluye las referencias; se adjuntan desde el recuperador. Pedírselas lo
habilitaría a inventar citas a secciones que nunca se consultaron.

**La recuperación nunca bloquea la respuesta.** Índice ausente, API caída o
recuperación desactivada devuelven una lista vacía y el tutor responde sin
material de apoyo, como antes de que el RAG existiera.

**Un almacén en NumPy en lugar de un motor vectorial.** El corpus de un curso
son decenas de fragmentos. Una matriz en memoria resuelve la búsqueda en
microsegundos sin sumar una dependencia ni un servicio que operar.

## Despliegue

El repositorio incluye un blueprint de Render (`render.yaml`) que levanta los
dos servicios: la API desde `backend/Dockerfile` y el frontend como sitio
estático. En Render: **New → Blueprint**, apuntando a este repositorio.

Hay que indicar tres variables, que el blueprint deja marcadas como secretas y
no guarda en el archivo:

| Servicio | Variable | Valor |
|---|---|---|
| API | `GEMINI_API_KEY` | Su clave de Google AI Studio |
| API | `CORS_ORIGINS` | La URL del frontend, p. ej. `https://tutor-socratico-web.onrender.com` |
| Frontend | `VITE_BACKEND_URL` | La URL de la API, p. ej. `https://tutor-socratico-api.onrender.com` |

Las dos URL se conocen recién al crear los servicios, así que el primer
despliegue falla al conectar y hay que rellenarlas después. **El frontend debe
reconstruirse tras definir `VITE_BACKEND_URL`**: Vite resuelve esa variable al
compilar, no en tiempo de ejecución, así que reiniciar el servicio no basta.

El índice vectorial no se versiona. El contenedor lo construye al arrancar si no
lo encuentra, con una sola llamada a la API de embeddings.

Dos advertencias sobre el plan gratuito de Render: el servicio se suspende tras
un rato sin tráfico, de modo que la primera petición después de una pausa puede
tardar cerca de un minuto en responder; y como el disco no persiste, el índice
se reconstruye en cada arranque en frío.

Para desplegar en otra plataforma basta el `Dockerfile`: expone el puerto de
`$PORT`, corre como usuario sin privilegios y trae un healthcheck contra
`/health`.

## Estado del proyecto

La vista del estudiante funciona de extremo a extremo contra Gemini con
recuperación activa. Las vistas de docente y administrador son maquetas: la
carga de corpus desde la interfaz, que hoy se hace por archivos y script,
es el siguiente paso, junto con la autenticación real y el despliegue público.

## Licencia

Distribuido bajo la licencia MIT. Consulte el archivo [LICENSE](LICENSE).
