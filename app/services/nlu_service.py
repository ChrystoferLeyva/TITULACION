import re
import json
from pathlib import Path
from typing import Any, Dict
import spacy

from app.models.esquemas import NLUResultado, SlotValor
from app.nlp.patrones import crear_matcher, crear_entity_ruler

# -----------------------
# Helper: convertir palabras numéricas comunes (español) a entero
# -----------------------
NUM_WORDS = {
    "cero":0,"uno":1,"una":1,"dos":2,"tres":3,"cuatro":4,"cinco":5,"seis":6,"siete":7,"ocho":8,"nueve":9,"diez":10,
    "once":11,"doce":12,"trece":13,"catorce":14,"quince":15,"veinte":20,"treinta":30,"cuarenta":40,"cincuenta":50
}

def palabra_a_numero(palabra: str):
    palabra = palabra.lower().strip()
    if palabra.isdigit():
        return int(palabra)
    if palabra in NUM_WORDS:
        return NUM_WORDS[palabra]
    # manejar "veintitrés" con guion o espacios (básico)
    palabra = palabra.replace("-", " ").replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u")
    parts = palabra.split()
    total = 0
    for p in parts:
        if p in NUM_WORDS:
            total += NUM_WORDS[p]
    return total if total>0 else None

# -----------------------
# NLUService
# -----------------------
class NLUService:
    def __init__(self):
        # Cargar spaCy (modelo en español)
        try:
            self.nlp = spacy.load("es_core_news_sm")
        except Exception as e:
            raise RuntimeError("Modelo spaCy 'es_core_news_sm' no encontrado. Instala con: python -m spacy download es_core_news_sm") from e

        # cargar sinonimos
        ruta_s = Path(__file__).parent.parent / "models" / "sinonimos.json"
        with open(ruta_s, "r", encoding="utf-8") as f:
            self.sinonimos = json.load(f)

        # crear matcher + ruler
        self.matcher = crear_matcher(self.nlp, self.sinonimos)
        crear_entity_ruler(self.nlp, self.sinonimos)

    # ---------------
    # detectar intención simple
    # ---------------
    def detectar_intencion(self, texto: str) -> str:
        t = texto.lower()
        if any(w in t for w in ["pitido","beep","no da imagen","no saca video","se reinicia","no funciona","no enciende","falla"]):
            return "diagnostico"
        if any(w in t for w in ["hola","buenas","buenos dias","buenas tardes","buenas noches"]):
            return "saludo"
        return "desconocido"

    # ---------------
    # Extraer slots
    # ---------------
    def extraer_slots(self, texto: str) -> Dict[str, SlotValor]:
        doc = self.nlp(texto)
        slots = {}

        # usar entity_ruler matches (ya agrega entidades)
        for ent in doc.ents:
            label = ent.label_
            sval = ent.text.strip()
            if label == "VIDEO_NONE":
                slots["video_out"] = SlotValor(value="none", conf=0.85)
            elif label == "VIDEO_FLICKER":
                slots["video_out"] = SlotValor(value="flicker", conf=0.80)
            elif label == "SMOKE":
                slots["smoke"] = SlotValor(value=True, conf=0.95)
            elif label == "BIOS_NO_ACCESS":
                slots["bios_access"] = SlotValor(value=False, conf=0.9)
            elif label == "OS_BSOD":
                slots["os_boot"] = SlotValor(value="bsod", conf=0.9)

        # matcher
        matches = self.matcher(doc)
        for match_id, start, end in matches:
            etiqueta = self.nlp.vocab.strings[match_id]
            span = doc[start:end]
            text_span = span.text.lower()

            # BEEPS count
            if etiqueta == "BEEPS_COUNT":
                # buscar un número en la ventana
                num = None
                # token LIKE_NUM
                if span[0].like_num:
                    try:
                        num = int(span[0].text)
                    except:
                        num = palabra_a_numero(span[0].text)
                else:
                    # revisar el match completo por regex
                    m = re.search(r"(\d+)", text_span)
                    if m:
                        num = int(m.group(1))
                    else:
                        # buscar palabras numéricas en la frase
                        for tok in span:
                            val = palabra_a_numero(tok.text)
                            if val:
                                num = val
                                break
                if num:
                    slots["beeps_count"] = SlotValor(value=num, conf=0.90)
                else:
                    # fallback: si no hay número explícito, marcar necesidad de aclaracion
                    slots.setdefault("beeps_count", SlotValor(value=None, conf=0.45))

            elif etiqueta == "BEEPS_SHORT":
                slots["beeps_type"] = SlotValor(value="short", conf=0.85)

            elif etiqueta == "BEEPS_LONG":
                slots["beeps_type"] = SlotValor(value="long", conf=0.85)

            elif etiqueta == "VIDEO_NONE":
                slots["video_out"] = SlotValor(value="none", conf=0.85)

            elif etiqueta == "VIDEO_FLICKER":
                slots["video_out"] = SlotValor(value="flicker", conf=0.80)

            elif etiqueta == "VIDEO_ARTIFACTS":
                slots["video_out"] = SlotValor(value="artifacts", conf=0.80)

            elif etiqueta == "FAN_YES":
                slots["fan_noise"] = SlotValor(value="normal", conf=0.75)

            elif etiqueta == "FAN_NO":
                slots["fan_noise"] = SlotValor(value="no_spin", conf=0.80)

            elif etiqueta == "FAN_LOUD":
                slots["fan_noise"] = SlotValor(value="loud", conf=0.78)

            elif etiqueta == "FAN_GRINDING":
                slots["fan_noise"] = SlotValor(value="grinding", conf=0.85)

            elif etiqueta == "HDD_CLICK":
                slots["hdd_noise"] = SlotValor(value="clicking", conf=0.88)
            elif etiqueta == "HDD_GRIND":
                slots["hdd_noise"] = SlotValor(value="grinding", conf=0.88)
            elif etiqueta == "POWER_NO":
                slots["power_on"] = SlotValor(value=False, conf=0.9)
            elif etiqueta == "POWER_RESTART":
                slots["power_cycles"] = SlotValor(value="loop", conf=0.82)
            elif etiqueta == "OS_BSOD":
                slots["os_boot"] = SlotValor(value="bsod", conf=0.9)
            elif etiqueta == "OS_NO_BOOT":
                slots["os_boot"] = SlotValor(value="no_boot", conf=0.85)
            elif etiqueta == "SMOKE":
                slots["smoke"] = SlotValor(value=True, conf=0.95)
            elif etiqueta == "VIBRATION":
                slots["vibration_level"] = SlotValor(value="high", conf=0.75)

        # Regex extras (temperaturas, error codes, usb, led patterns, cambios recientes)
        texto_l = texto.lower()

        # CPU temp: busca "pasa de 90", "90°C", "90 c"
        mtemp = re.search(r"(\d{2,3})\s*°?\s*c", texto_l)
        if not mtemp:
            mtemp = re.search(r"pasa de\s*(\d{2,3})", texto_l)
        if mtemp:
            try:
                tval = int(mtemp.group(1))
                slots["cpu_temp"] = SlotValor(value=tval, conf=0.9)
            except:
                pass

        # error code hex
        mcode = re.search(r"(0x[0-9a-fA-F]+)", texto_l)
        if mcode:
            slots["error_code"] = SlotValor(value=mcode.group(1), conf=0.9)

        # usb power
        if any(p in texto_l for p in ["no cargan", "no cargan los dispositivos", "no dan corriente", "no dan energia"]):
            slots["usb_power"] = SlotValor(value=False, conf=0.85)
        elif any(p in texto_l for p in ["si cargan", "si dan corriente", "dan corriente", "dan energia"]):
            slots["usb_power"] = SlotValor(value=True, conf=0.85)

        # keyboard lights
        if "teclado" in texto_l and any(w in texto_l for w in ["prende","enciende","luces"]):
            slots["keyboard_lights"] = SlotValor(value=True, conf=0.8)

        # recent changes
        mchange = re.search(r"(cambi[eé] (la|el|los|las)?\s*(ram|gpu|memoria|fuente|ssd|hdd|disco))", texto_l)
        if mchange:
            slots["recent_change"] = SlotValor(value=mchange.group(0), conf=0.85)

        # component removed
        mrem = re.search(r"(quité|quite|desconect[eó])\s+(la|el|los|las)?\s*(gpu|tarjeta de video|ssd|hdd|disco|memoria|ram)", texto_l)
        if mrem:
            slots["component_removed"] = SlotValor(value=mrem.group(0), conf=0.85)

        # psu smell / burn smell
        if any(p in texto_l for p in self.sinonimos["power"]["psu_smell"]):
            slots["burn_smell"] = SlotValor(value=True, conf=0.95)

        # bios access
        if any(p in texto_l for p in ["entra a bios","puedo entrar a bios","accedi a bios","accedí a bios"]):
            slots["bios_access"] = SlotValor(value=True, conf=0.9)

        # If OS no boot phrases exist
        if any(p in texto_l for p in self.sinonimos["os"]["no_boot"]):
            slots.setdefault("os_boot", SlotValor(value="no_boot", conf=0.85))

        # Normalizar valores basados en sinonimos (segunda pasada)
        # ejemplo: "pantalla negra" -> video_out none
        for key, mapping in self.sinonimos.get("video_out", {}).items():
            if isinstance(mapping, list):
                for phrase in mapping:
                    if phrase in texto_l:
                        if key == "none":
                            slots["video_out"] = SlotValor(value="none", conf=0.9)
                        elif key == "flicker":
                            slots["video_out"] = SlotValor(value="flicker", conf=0.85)

        # Calcular severity simple y needs_clarification
        needs_clarification = False
        # si hay slots claves con conf baja -> aclaracion
        claves_importantes = ["beeps_count", "video_out", "power_on", "os_boot"]
        for k in claves_importantes:
            if k in slots:
                if slots[k].conf < 0.65:
                    needs_clarification = True
            else:
                # si no está el slot muy importante (ej. beeps_count) podría necesitar aclaración sólo si intención es diagnóstico
                if k == "beeps_count" and "pitido" in texto_l:
                    needs_clarification = True

        # simple severity: conteo de slots con alta gravedad (smoke o burn_smell -> alta)
        severity = 0.0
        if slots.get("smoke") and slots["smoke"].value:
            severity = max(severity, 0.95)
        if slots.get("burn_smell") and slots["burn_smell"].value:
            severity = max(severity, 0.95)
        # si os_boot es no_boot
        if slots.get("os_boot") and slots["os_boot"].value == "no_boot":
            severity = max(severity, 0.6)

        # devolver
        return slots, severity, needs_clarification

    # ---------------
    # Método principal
    # ---------------
    def analizar(self, texto: str) -> NLUResultado:
        intent = self.detectar_intencion(texto)
        slots, severity, needs_clarify = self.extraer_slots(texto)

        # agregar campos internos
        if "symptom_severity" not in slots:
            slots["symptom_severity"] = SlotValor(value=round(severity, 2), conf=0.99)
        slots["needs_clarification"] = SlotValor(value=needs_clarify, conf=0.99)

        return NLUResultado(intention=intent, slots=slots, text_span=texto)


# instancia global
nlu_service = NLUService()