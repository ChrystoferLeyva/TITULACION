from fastapi import APIRouter

router = APIRouter(prefix="/diagnostico", tags=["Diagnóstico"])

@router.post("/")
async def obtener_diagnostico():
    return {"mensaje": "Orquestador aún no implementado"}