from fastapi import APIRouter, HTTPException
from app.models.esquemas import NLUResultado
from app.services.infer_reglas_service import inferencia_reglas_service

router = APIRouter(prefix="/infer", tags=["Inferencia"])


@router.post("/reglas")
def inferir_por_reglas(nlu: NLUResultado):
    try:
        return inferencia_reglas_service.inferir(nlu)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))