import logging
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import CORS_ORIGINS
from app.gemini_client import MensajeHistorial, RespuestaTutor, generar_respuesta_socratica
from app.rag import recuperador

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="Tutor Socrático API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    mensaje: str
    historial: list[MensajeHistorial] = []
    # Paradigma activo en la interfaz. Restringe la búsqueda a ese material y al
    # transversal; si no llega, se busca en todo el corpus.
    paradigma: Literal["IMP", "OO", "FN", "LOG"] | None = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/rag/estado")
def rag_estado():
    """Diagnóstico del índice: si está disponible, qué cubre y con qué umbrales."""
    return recuperador.estado()


@app.post("/chat", response_model=RespuestaTutor)
def chat(req: ChatRequest):
    logger.info(
        "POST /chat ← %d chars, historial=%d msgs, paradigma=%s",
        len(req.mensaje),
        len(req.historial),
        req.paradigma,
    )
    historial_recortado = req.historial[-4:]
    resultado = generar_respuesta_socratica(req.mensaje, historial_recortado, req.paradigma)
    logger.info(
        "POST /chat → nivel=%s, negacion=%s, paradigma=%s, fuentes=%d",
        resultado.nivel,
        resultado.motor_negacion_activado,
        resultado.paradigma_detectado,
        len(resultado.fuentes),
    )
    return resultado
