from fastapi import APIRouter

router = APIRouter(prefix="/dialogo", tags=["Diálogo"])

@router.post("/siguiente-pregunta")
async def siguiente_pregunta():
    return {"mensaje": "Módulo de diálogo aún no implementado"}