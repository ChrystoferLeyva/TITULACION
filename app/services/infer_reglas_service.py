from typing import Dict, List
from app.models.esquemas import NLUResultado


class InferenciaReglasService:

    # ---------------------------------------
    # Reglas del sistema (MVP)
    # ---------------------------------------
    REGLAS = [
        {
            "id": "R_RAM_3",
            "condiciones": lambda s: (
                s.get("beeps_count") == 3 and
                s.get("beeps_type") == "short"
            ),
            "diagnostico": "Falla en memoria RAM",
            "peso": 0.75,
            "recomendaciones": [
                "Apagar el equipo",
                "Retirar y limpiar los módulos de RAM",
                "Probar con un solo módulo"
            ]
        },
        {
            "id": "R_CPU_5",
            "condiciones": lambda s: (
                s.get("beeps_count") == 5 and
                s.get("beeps_type") == "short"
            ),
            "diagnostico": "Falla en CPU",
            "peso": 0.78,
            "recomendaciones": [
                "Revisar correcta instalación del procesador",
                "Verificar pines y socket",
                "Probar con otro CPU si es posible"
            ]
        },
        {
            "id": "R_GPU_LONG",
            "condiciones": lambda s: (
                s.get("beeps_type") == "long" and
                s.get("video_out") == "none"
            ),
            "diagnostico": "Falla en tarjeta gráfica (GPU)",
            "peso": 0.72,
            "recomendaciones": [
                "Verificar conexión de la GPU",
                "Probar con otra tarjeta gráfica",
                "Probar salida de video integrada"
            ]
        },
        {
            "id": "R_PSU",
            "condiciones": lambda s: (
                s.get("power_on") is False
            ),
            "diagnostico": "Falla en la fuente de poder (PSU)",
            "peso": 0.85,
            "recomendaciones": [
                "Verificar cable de corriente",
                "Probar con otra fuente de poder"
            ]
        },
        {
            "id": "R_THERM",
            "condiciones": lambda s: (
                isinstance(s.get("cpu_temp"), int) and
                s.get("cpu_temp") >= 90
            ),
            "diagnostico": "Sobrecalentamiento del sistema",
            "peso": 0.70,
            "recomendaciones": [
                "Revisar sistema de enfriamiento",
                "Cambiar pasta térmica",
                "Limpiar ventiladores"
            ]
        },
        {
            "id": "R_SMOKE",
            "condiciones": lambda s: (
                s.get("smoke") is True or
                s.get("burn_smell") is True
            ),
            "diagnostico": "Daño eléctrico grave",
            "peso": 0.95,
            "recomendaciones": [
                "Apagar inmediatamente el equipo",
                "No volver a encenderlo",
                "Llevar a revisión técnica especializada"
            ]
        }
    ]

    # ---------------------------------------
    # Método principal
    # ---------------------------------------
    def inferir(self, nlu: NLUResultado) -> Dict:
        # Convertir slots a dict plano
        slots = {k: v.value for k, v in nlu.slots.items()}

        diagnosticos: List[Dict] = []

        for regla in self.REGLAS:
            try:
                if regla["condiciones"](slots):
                    diagnosticos.append({
                        "id": regla["id"],
                        "nombre": regla["diagnostico"],
                        "confianza": regla["peso"],
                        "reglas_disparadas": [regla["id"]],
                        "recomendaciones": regla["recomendaciones"]
                    })
            except Exception:
                # Seguridad ante slots incompletos
                continue

        # Ordenar por confianza
        diagnosticos.sort(key=lambda d: d["confianza"], reverse=True)

        return {
            "diagnosticos": diagnosticos,
            "top_diagnostico": diagnosticos[0]["nombre"] if diagnosticos else None
        }


# Instancia global
inferencia_reglas_service = InferenciaReglasService()