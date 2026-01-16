
#al pareceer hace todo bien pero no hay remplazo desde sinonimos.json
#busca dentro del texto escrito, por ende no normaliza el texto, no detecta 
#espacios ni palabras en medio del texto, es muy especifico

# app/nlp/patrones.py
import spacy
from spacy.matcher import Matcher
from spacy.pipeline import EntityRuler

def crear_matcher(nlp, sinonimos):
    matcher = Matcher(nlp.vocab)

    # BEEPS count: número + palabra pitido
    patron_beeps_num = [
        [{"LIKE_NUM": True}, {"LOWER": {"IN": ["pitido","pitidos","beep","beeps"]}}],
        [{"LOWER": {"IN": ["hace","hizo"]}}, {"LIKE_NUM": True}, {"LOWER": {"IN": ["pitido","pitidos","beep","beeps"]}}]
    ]
    matcher.add("BEEPS_COUNT", patron_beeps_num)

    # BEEPS type: corto / largo
    matcher.add("BEEPS_SHORT", [[{"LOWER": {"IN": sinonimos["beeps"]["short"]}}]])
    matcher.add("BEEPS_LONG", [[{"LOWER": {"IN": sinonimos["beeps"]["long"]}}]])

    # VIDEO states via simple tokens
    matcher.add("VIDEO_NONE", [[{"LOWER": {"IN": ["pantalla","sin","no","sin señal","no da"]}}, {"LOWER": {"IN": ["negra","imagen","video","señal","video"]}}]])
    matcher.add("VIDEO_FLICKER", [[{"LOWER": {"IN": ["parpadea","intermitente","titila","flicker"]}}]])
    matcher.add("VIDEO_ARTIFACTS", [[{"LOWER": {"IN": ["artefactos","líneas","rayas","glitch"]}}]])

    # FAN
    matcher.add("FAN_YES", [[{"LEMMA": {"IN": ["girar","funcionar"]}}, {"IS_ALPHA": True, "OP": "?"}]])
    matcher.add("FAN_NO", [[{"LOWER": "no"}, {"LEMMA": {"IN": ["girar","funcionar"]}}]])
    matcher.add("FAN_LOUD", [[{"LOWER": {"IN": sinonimos["fan"]["loud"]}}]])
    matcher.add("FAN_GRINDING", [[{"LOWER": {"IN": sinonimos["fan"]["grinding"]}}]])

    # HDD noises
    matcher.add("HDD_CLICK", [[{"LOWER": {"IN": sinonimos["hdd"]["clicking"]}}]])
    matcher.add("HDD_GRIND", [[{"LOWER": {"IN": sinonimos["hdd"]["grinding"]}}]])

    # POWER / RESTARTS
    matcher.add("POWER_NO", [[{"LOWER": {"IN": ["no","sin"]}}, {"LOWER": {"IN": ["prende","enciende","energía","energia"]}}]])
    matcher.add("POWER_RESTART", [[{"LOWER": {"IN": ["se","me"]}}, {"LEMMA": {"IN": ["reiniciar","reinicia","reinicio","reiniciar"]}}]])

    # BIOS
    matcher.add("BIOS_NO_ACCESS", [[{"LOWER": {"IN": ["no"]}}, {"LOWER": {"IN": ["entra","accedo","puedo"]}}, {"LOWER": "bios"}]])

    # OS BOOT / BSOD
    matcher.add("OS_BSOD", [[{"LOWER": {"IN": ["pantalla","pantallazo","bsod","blue"]}}, {"LOWER": {"IN": ["azul","screen"]}}]])
    matcher.add("OS_NO_BOOT", [[{"LOWER": {"IN": ["no","sin"]}}, {"LEMMA": {"IN": ["arrancar","iniciar","boot"]}}]])

    # SMOKE / BURN
    matcher.add("SMOKE", [[{"LOWER": {"IN": sinonimos["smoke"]}}]])
    matcher.add("VIBRATION", [[{"LOWER": {"IN": sinonimos["vibration"]}}]])

    return matcher

def crear_entity_ruler(nlp, sinonimos):
    """
    Crea un EntityRuler dentro del pipeline de spaCy.
    spaCy 3 requiere agregarlo con add_pipe("entity_ruler") y NO devolver el objeto.
    """

    # Agregar entity_ruler al pipeline
    ruler = nlp.add_pipe("entity_ruler", name="entity_ruler", before="ner")

    patterns = []

    # VIDEO OUT
    for p in sinonimos["video_out"]["none"]:
        patterns.append({"label": "VIDEO_NONE", "pattern": p})
    for p in sinonimos["video_out"]["flicker"]:
        patterns.append({"label": "VIDEO_FLICKER", "pattern": p})

    # SMOKE / PSU smell
    for p in sinonimos["smoke"]:
        patterns.append({"label": "SMOKE", "pattern": p})

    # BIOS / OS
    patterns.append({"label": "BIOS_NO_ACCESS", "pattern": "no entra a bios"})
    patterns.append({"label": "BIOS_NO_ACCESS", "pattern": "no puedo acceder a bios"})
    patterns.append({"label": "OS_BSOD", "pattern": "pantalla azul"})

    # Cargar patterns al ruler
    ruler.add_patterns(patterns)