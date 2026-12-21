# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/credentials.py
"""
Checks that a request comes from a real miA2F install, with the same
ECDSA P-256 public key the app uses for its access QR codes.
---
Comprueba que una petición viene de una instalación real de miA2F, con
la misma clave pública ECDSA P-256 que usa la app para sus QR de acceso.

Two kinds of proof / Dos tipos de prueba:
- TOTAL: the app holds the private key and signs
  "miA2F-ranking:<player_id>" / la app tiene la clave privada y firma
  "miA2F-ranking:<player_id>".
- Student or teacher QR: the signed QR itself; it is only checked,
  never stored nor logged (a MEDIA QR carries the school's Gemini key)
  / el propio QR firmado; solo se comprueba, nunca se guarda ni se
  registra (un QR de la MEDIA lleva la clave de Gemini de la Escuela).
"""
import base64
import datetime
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import load_der_public_key

PUBLIC_KEY_B64 = (
    "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEXau0Kj3ZJ7EeAT1N7RD6OsARwbmK"
    "wXh+LVkiokAt9T0+41Vnw1sGtGyaLj8ON8k6OMf7lfFr9e6Q8xIL+dfA3A=="
)
STUDENT_PREFIX = "MIA2F-ACCESS:v1:"
TEACHER_PREFIX = "MIA2F-TEACHER:v1:"
RANKING_CHALLENGE = "miA2F-ranking:"
STUDENT_TIERS = {"BASIC", "MEDIA"}
TEACHER_TIERS = {"TEACHER", "TEACHER_BASIC"}
GROUP_TOTAL = "familia"
GROUP_SCHOOL_PREFIX = "escuela-"

_public_key = load_der_public_key(base64.b64decode(PUBLIC_KEY_B64))


def _b64url(text):
    """Base64 URL-safe without padding, as the app writes it."""
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _verify(signature, data):
    try:
        _public_key.verify(signature, data, ec.ECDSA(hashes.SHA256()))
        return True
    except InvalidSignature:
        return False


def check_total(player_id, signature_b64):
    """
    Returns (tier, group) for a valid TOTAL signature, else None.
    ---
    Devuelve (versión, grupo) para una firma TOTAL válida; si no, None.
    """
    try:
        signature = _b64url(signature_b64)
    except (ValueError, TypeError):
        return None
    data = (RANKING_CHALLENGE + player_id).encode("utf-8")
    return ("TOTAL", GROUP_TOTAL) if _verify(signature, data) else None


def check_qr(qr_text):
    """
    Returns (tier, group) for a valid, unexpired student or teacher QR,
    else None. The group is the school year: every QR of the same year
    shares its expiry date.
    ---
    Devuelve (versión, grupo) para un QR de alumno o de profesorado
    válido y sin caducar; si no, None. El grupo es el año lectivo: todos
    los QR del mismo año comparten la fecha de caducidad.
    """
    text = (qr_text or "").strip()
    if text.startswith(STUDENT_PREFIX):
        encoded, allowed = text[len(STUDENT_PREFIX):], STUDENT_TIERS
    elif text.startswith(TEACHER_PREFIX):
        encoded, allowed = text[len(TEACHER_PREFIX):], TEACHER_TIERS
    else:
        return None
    body, _, signature_b64 = encoded.partition(".")
    try:
        if not _verify(_b64url(signature_b64), body.encode("utf-8")):
            return None
        data = json.loads(_b64url(body).decode("utf-8"))
        expires = datetime.date.fromisoformat(data["expires"])
    except (ValueError, TypeError, KeyError):
        return None
    tier = data.get("tier")
    if tier not in allowed or expires < datetime.date.today():
        return None
    return tier, GROUP_SCHOOL_PREFIX + expires.isoformat()
