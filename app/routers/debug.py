from fastapi import APIRouter
from pydantic import BaseModel


from app.services.nlu_service import nlu_service
from app.services.dialogo_service import dialogo_service
from app.services.infer_reglas_service import inferencia_reglas_service

router = APIRouter(prefix="/DEBUG", tags=["DEBE QUEDAR ANTES DEL 30"])

class DebugEntrada(BaseModel):
    texto: str

@router.post("/session")
def debug_session(data: DebugEntrada):
    texto = data.texto

    # 1. NLU
    nlu_result = nlu_service.analizar(texto)

    # 2. NBQ
    nbq_result = dialogo_service.generar_siguiente_pregunta(nlu_result)

    
    inferencia_resultado = None

    # 3. Inferencia por reglas (solo si no se requiere aclaración)
    if not nbq_result.get("needs_clarification", False):
        inferencia_resultado = inferencia_reglas_service.inferir(nlu_result)

    # 4. Respuesta debug completa
    salida = {
        "input_text": texto,
        "nlu": {
            "intention": nlu_result.intention,
            "slots": {k: v.dict() for k, v in nlu_result.slots.items()},
            "severity": nlu_result.slots.get("symptom_severity").value
        },
        "nbq": nbq_result,
        "infer_reglas": inferencia_resultado
    }

    return salida