from fastapi import APIRouter

router = APIRouter(prefix="/retroalimentacion", tags=["Retroalimentación"])

@router.post("/")
async def guardar_feedback():
    return {"mensaje": "Retroalimentación aún no implementada"}