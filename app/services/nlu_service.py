import json
from pathlib import Path
import spacy
from app.models.esquemas import NLUResultado, SlotValor
from app.nlp.patrones import crear_patrones


class NLUService:

    def __init__(self):
        # Cargar spaCy
        self.nlp = spacy.load("es_core_news_sm")
        self.matcher = crear_patrones(self.nlp)

        # Cargar sinónimos
        ruta = Path(__file__).parent.parent / "models" / "sinonimos.json"
        with open(ruta, "r", encoding="utf-8") as f:
            self.sinonimos = json.load(f)

    # -----------------------------------------------------
    # Detectar intención
    # -----------------------------------------------------
    def detectar_intencion(self, texto: str) -> str:
        text = texto.lower()

        if any(w in text for w in ["pitido", "beep", "no enciende", "no da imagen", "falla"]):
            return "diagnostico"

        if any(w in text for w in ["hola", "buenas", "qué tal"]):
            return "saludo"

        return "desconocido"

    # -----------------------------------------------------
    # Extraer slots con spaCy
    # -----------------------------------------------------
    def extraer_slots(self, texto: str):
        doc = self.nlp(texto)
        matches = self.matcher(doc)

        slots = {}

        for match_id, start, end in matches:
            etiqueta = self.nlp.vocab.strings[match_id]
            span = doc[start:end].text

            # ----- BEEPS_COUNT -----
            if etiqueta == "BEEPS_COUNT":
                try:
                    numero = int(doc[start].text)
                    slots["beeps_count"] = SlotValor(value=numero, conf=0.90)
                except:
                    pass

            # ----- BEEPS_SHORT -----
            elif etiqueta == "BEEPS_SHORT":
                slots["beeps_type"] = SlotValor(value="short", conf=0.85)

            # ----- BEEPS_LONG -----
            elif etiqueta == "BEEPS_LONG":
                slots["beeps_type"] = SlotValor(value="long", conf=0.85)

            # ----- VIDEO_NONE -----
            elif etiqueta == "VIDEO_NONE":
                slots["video_out"] = SlotValor(value="none", conf=0.80)

            # ----- VIDEO_PRESENT -----
            elif etiqueta == "VIDEO_PRESENT":
                slots["video_out"] = SlotValor(value="yes", conf=0.80)

            # ----- FAN_YES -----
            elif etiqueta == "FAN_YES":
                slots["fan_spins"] = SlotValor(value="yes", conf=0.75)

            # ----- FAN_NO -----
            elif etiqueta == "FAN_NO":
                slots["fan_spins"] = SlotValor(value="no", conf=0.75)

        return slots

    # -----------------------------------------------------
    # Método principal
    # -----------------------------------------------------
    def analizar(self, texto: str) -> NLUResultado:
        slots = self.extraer_slots(texto)
        intent = self.detectar_intencion(texto)

        return NLUResultado(
            intention=intent,
            slots=slots,
            text_span=texto
        )


# Instancia global
nlu_service = NLUService()