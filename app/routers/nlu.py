from fastapi import APIRouter
from pydantic import BaseModel
from app.services.nlu_service import nlu_service
from app.models.esquemas import NLUResultado

router = APIRouter(prefix="/nlu", tags=["NLU"])

class EntradaTexto(BaseModel):
    texto: str

@router.post("/analizar", response_model=NLUResultado)
async def analizar_texto(entrada: EntradaTexto):
    return nlu_service.analizar(entrada.texto)