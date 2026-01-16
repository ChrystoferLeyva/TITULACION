from spacy.matcher import Matcher

def crear_patrones(nlp):
    matcher = Matcher(nlp.vocab)

    # --------------------------
    # Patrones para beeps_count
    # --------------------------
    patron_pitidos_num = [
        {"LIKE_NUM": True},
        {"LOWER": {"IN": ["pitido", "pitidos", "beep", "beeps"]}}
    ]
    matcher.add("BEEPS_COUNT", [patron_pitidos_num])

    # --------------------------
    # Patrones beeps_type
    # --------------------------
    matcher.add("BEEPS_SHORT", [[{"LOWER": {"IN": ["corto", "cortos"]}}]])
    matcher.add("BEEPS_LONG",  [[{"LOWER": {"IN": ["largo", "largos"]}}]])

    # --------------------------
    # Video out
    # --------------------------
    matcher.add("VIDEO_NONE", [
        [{"LOWER": {"IN": ["sin", "no"]}}, {"LOWER": {"IN": ["imagen", "video"]}}]
    ])

    matcher.add("VIDEO_PRESENT", [
        [{"LOWER": "hay"}, {"LOWER": {"IN": ["imagen", "video"]}}]
    ])

    # --------------------------
    # Fan / ventilador
    # --------------------------
    matcher.add("FAN_YES", [
        [{"LOWER": {"IN": ["si", "si hay"]}}, {"LOWER": {"IN": ["funciona", "gira"]}}]
    ])

    matcher.add("FAN_NO", [
        [{"LOWER": {"IN": ["no", "no hay"]}}, {"LOWER": {"IN": ["funciona", "gira"]}}]
    ])

    return matcher