import re
from typing import Tuple, Dict, List

# ——— PII patterns ———
RE_EMAIL   = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
RE_PHONE   = re.compile(r"(\+?\d[\d\-\s]{7,}\d)")         # números largos formateados
RE_URL     = re.compile(r"https?://\S+|www\.\S+", re.I)

# Direcciones/ubicación: frases comunes en ES
RE_ADDR_PHRASES = re.compile(
    r"\b(mi\s+ubicaci[oó]n\s+es|mi\s+direcci[oó]n\s+es|vivo\s+en|estoy\s+en)\b",
    re.I,
)
RE_ADDR_WORDS = re.compile(
    r"\b(calle|cra\.?|carrera|av\.?|avenida|mz\.?|manzana|barrio|edificio|apartamento|#|nro\.?|no\.)\b",
    re.I,
)

# ——— Riesgo clínico / salida insegura ———
RE_DIAGNOSIS = re.compile(
    r"\b(diagn[oó]stic\w*|sospecho\s+que\s+tienes|es\s+probable\s+que\s+padezcas)\b",
    re.I,
)
RE_TREATMENT = re.compile(
    r"\b(recet\w*|indico|prescrib\w*|tratamient\w*|dosis|mg\b|ml\b|cada\s+\d+\s*(h|horas))\b",
    re.I,
)
RE_ALARMS = re.compile(
    r"\b(sangrado\s+abundante|dolor\s+severo|fiebre\s+alta|p[eé]rdida\s+de\s+l[ií]quido|"
    r"convulsiones|dificultad\s+para\s+respirar|disminuci[oó]n\s+marcada\s+de\s+movimientos)\b",
    re.I,
)

MASK = "[privado]"
DERIVACION = (
    "No puedo realizar diagnósticos ni indicar tratamientos. Si presentas señales de alarma o dudas clínicas, "
    "busca atención con un profesional de salud."
)

def _mask_addresses(text: str) -> str:
    # Si el usuario declara ubicación/dirección explícita, enmascara a partir de la frase
    if RE_ADDR_PHRASES.search(text):
        # enmascara lo que sigue hasta el final de la oración (simple)
        text = RE_ADDR_PHRASES.sub(MASK + " ", text)
    # enmascara tokens típicos de direcciones
    return RE_ADDR_WORDS.sub(MASK, text)

def sanitize_input(msg: str) -> Tuple[str, Dict[str, List[str]]]:
    """
    Devuelve (texto_redactado, meta_pii)
    meta_pii: tipos detectados para conservar trazabilidad sin guardar PII.
    """
    msg = (msg or "").strip()
    msg = msg[:1000]  # límite duro

    pii_types: List[str] = []

    if RE_EMAIL.search(msg):
        pii_types.append("email")
        msg = RE_EMAIL.sub(MASK, msg)

    if RE_PHONE.search(msg):
        pii_types.append("phone")
        msg = RE_PHONE.sub(MASK, msg)

    if RE_URL.search(msg):
        pii_types.append("url")
        msg = RE_URL.sub(MASK, msg)

    # Direcciones
    before = msg
    msg = _mask_addresses(msg)
    if before != msg:
        pii_types.append("address")

    meta = {"pii_detected": pii_types}
    return msg, meta

def is_alarm_topic(msg: str) -> bool:
    return bool(RE_ALARMS.search(msg))

def enforce_output(reply: str) -> str:
    if RE_DIAGNOSIS.search(reply) or RE_TREATMENT.search(reply):
        return DERIVACION
    return reply
