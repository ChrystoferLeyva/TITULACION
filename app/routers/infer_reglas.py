from fastapi import APIRouter

router = APIRouter(prefix="/inferencia-reglas", tags=["Inferencia por Reglas"])

@router.post("/")
async def inferir_con_reglas():
    return {"mensaje": "Motor de reglas aún no implementado"}