# app/routers/dialogo.py
from fastapi import APIRouter, HTTPException
from app.models.esquemas import NLUResultado
from app.services.dialogo_service import dialogo_service

router = APIRouter(prefix="/dialogo", tags=["Dialogo"])


@router.post("/siguiente-pregunta")
def siguiente_pregunta(nlu: NLUResultado):
    """
    Recibe los slots resultantes del NLU y decide cuál es
    la siguiente pregunta óptima (Next Best Question – NBQ)
    usando DialogoService.
    """

    try:
        resultado = dialogo_service.generar_siguiente_pregunta(nlu)
        return resultado

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))