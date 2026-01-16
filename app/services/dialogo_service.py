# app/services/dialogo_service.py
from typing import Dict, Optional
from app.models.esquemas import NLUResultado


class DialogoService:

    # -----------------------------------------------------
    # Slots críticos del sistema (orden de prioridad)
    # -----------------------------------------------------
    SLOTS_CRITICOS = [
        "beeps_count",
        "beeps_type",
        "video_out",
        "fan_noise"
    ]

    # -----------------------------------------------------
    # Catálogo de preguntas por slot
    # -----------------------------------------------------
    PREGUNTAS = {
        "beeps_count": {
            "q": "¿Cuántos pitidos exactos escuchas al encender el equipo?",
            "chips": ["1", "2", "3", "4", "5", "Más de 5"]
        },
        "beeps_type": {
            "q": "¿Los pitidos son cortos o largos?",
            "chips": ["cortos", "largos", "mixto"]
        },
        "video_out": {
            "q": "¿La computadora muestra imagen al encender?",
            "chips": ["no hay imagen", "pantalla negra", "parpadea", "tiene artefactos"]
        },
        "fan_noise": {
            "q": "¿El ventilador gira normalmente?",
            "chips": ["sí gira", "no gira", "suena muy fuerte", "ruido metálico"]
        }
    }

    # -----------------------------------------------------
    # Método principal (NBQ)
    # -----------------------------------------------------
    def generar_siguiente_pregunta(self, nlu: NLUResultado) -> Dict:
        """
        Dado el resultado del NLU, elige qué pregunta realizar
        para reducir la incertidumbre (Next-Best Question).
        """

        # Convertimos los slots a un dict plano
        slots = {k: v.value for k, v in nlu.slots.items()}
        confs = {k: v.conf for k, v in nlu.slots.items()}

        # 1. Buscar slots críticos faltantes o con baja confianza
        for slot in self.SLOTS_CRITICOS:
            if slot not in slots or confs.get(slot, 0) < 0.65:
                return {
                    "needs_question": True,
                    "slot": slot,
                    "question": self.PREGUNTAS[slot]["q"],
                    "chips": self.PREGUNTAS[slot]["chips"]
                }

        # 2. Si todos los slots críticos están completos:
        return {
            "needs_question": False,
            "message": "Todos los slots críticos están completos. Puedes continuar con el módulo de inferencia."
        }


# Instancia global
dialogo_service = DialogoService()