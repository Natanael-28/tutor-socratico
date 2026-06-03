import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.gemini_client import MensajeHistorial, RespuestaTutor, generar_respuesta_socratica

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="Tutor Socrático API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    mensaje: str
    historial: list[MensajeHistorial] = []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=RespuestaTutor)
def chat(req: ChatRequest):
    logger.info("POST /chat ← %d chars, historial=%d msgs", len(req.mensaje), len(req.historial))
    historial_recortado = req.historial[-4:]
    resultado = generar_respuesta_socratica(req.mensaje, historial_recortado)
    logger.info(
        "POST /chat → nivel=%s, negacion=%s, paradigma=%s",
        resultado.nivel,
        resultado.motor_negacion_activado,
        resultado.paradigma_detectado,
    )
    return resultado
