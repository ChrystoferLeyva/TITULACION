from fastapi import APIRouter

router = APIRouter(prefix="/inferencia-bayesiana", tags=["Inferencia Bayesiana"])

@router.post("/")
async def inferir_con_bn():
    return {"mensaje": "Red bayesiana aún no implementada"}