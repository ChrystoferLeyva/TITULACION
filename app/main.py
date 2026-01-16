from fastapi import FastAPI

# Importar routers
from app.routers import (
    nlu,
    debug,
    dialogo,
    infer_reglas,
    infer_bn,
    diagnostico,
    retroalimentacion
)

app = FastAPI(
    title="API del Sistema Diagnosticador",
    version="1.0",
    description="Backend orquestador para diagnóstico basado en Reglas + Redes Bayesianas"
)

# Registrar rutas
app.include_router(nlu.router)
app.include_router(debug.router)
app.include_router(dialogo.router)
app.include_router(infer_reglas.router)
app.include_router(infer_bn.router)
app.include_router(diagnostico.router)
app.include_router(retroalimentacion.router)

@app.get("/")
def inicio():
    return {"mensaje": "API funcionando correctamente"}