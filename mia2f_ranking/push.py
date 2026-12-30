# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/push.py
"""
Push notifications of miA2F (miA2F S8, H16) with Firebase Cloud
Messaging (HTTP v1). The service account key lives outside the
repository, at the path in MIA2F_FCM_CREDENTIALS (.env). Without it,
or on any error, nothing is sent and the request goes on: a notice is
never worth failing a duel.
---
Avisos push de miA2F (miA2F S8, H16) con Firebase Cloud Messaging
(HTTP v1). La clave de la cuenta de servicio vive fuera del
repositorio, en la ruta de MIA2F_FCM_CREDENTIALS (.env). Sin ella, o
ante cualquier error, no se envía nada y la petición sigue: un aviso
nunca justifica que falle un duelo.

A notification (shown by Android itself, even with the app closed)
plus data (kind, title, text) for when the app is in front. Titles and texts
carry aliases and scores, never personal data.
/ Notificación (la muestra Android aunque la app esté cerrada) más
datos (kind, título, texto) para cuando la app está delante. Títulos y
textos llevan alias y puntuaciones, nunca datos personales.
"""
import json
import logging
import os

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

logger = logging.getLogger(__name__)

SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
SEND_URL = "https://fcm.googleapis.com/v1/projects/%s/messages:send"
TIMEOUT_SECONDS = 5

_credentials = None
_project_id = None


def available():
    """True if the server has the Firebase key."""
    path = os.environ.get("MIA2F_FCM_CREDENTIALS", "")
    return bool(path) and os.path.exists(path)


def _auth():
    """Bearer token and project id, or (None, None) without a key."""
    global _credentials, _project_id
    if _credentials is None:
        path = os.environ.get("MIA2F_FCM_CREDENTIALS", "")
        if not path or not os.path.exists(path):
            logger.warning("miA2F push: sin clave (MIA2F_FCM_CREDENTIALS)")
            return None, None
        with open(path, encoding="utf-8") as handle:
            info = json.load(handle)
        _project_id = info.get("project_id")
        _credentials = service_account.Credentials.from_service_account_info(
            info, scopes=[SCOPE]
        )
    if not _credentials.valid:
        _credentials.refresh(Request())
    return _credentials.token, _project_id


def notify(player, kind, title, text, channel="duels", ttl=300):
    """
    Sends one notice to a player's phone, if it gave its id.
    ---
    Manda un aviso al móvil de un jugador, si dio su identificador.
    """
    if player is None or not player.push_token:
        return
    try:
        bearer, project = _auth()
        if not bearer:
            return
        response = requests.post(
            SEND_URL % project,
            headers={"Authorization": "Bearer %s" % bearer},
            json={"message": {
                "token": player.push_token,
                # Con notificación: el propio Android la muestra aunque
                # la app esté cerrada; los datos sirven con la app
                # delante.
                "notification": {"title": title, "body": text},
                "data": {"kind": kind, "title": title, "text": text},
                "android": {
                    "priority": "high",
                    "ttl": "%ds" % ttl,
                    "notification": {
                        "channel_id": channel,
                        "tag": "mia2f_%s" % (
                            kind if kind in ("challenge", "streak", "search")
                            else "duel"
                        ),
                    },
                },
            }},
            timeout=TIMEOUT_SECONDS,
        )
        if response.status_code in (400, 404) and \
                "UNREGISTERED" in response.text:
            # El móvil ya no tiene ese identificador (app borrada o
            # reinstalada): se olvida hasta que mande otro.
            player.push_token = ""
            player.save(update_fields=["push_token"])
        elif response.status_code < 300:
            logger.info("miA2F push %s: enviado", kind)
        else:
            logger.warning("miA2F push %s: %s %s", kind,
                           response.status_code, response.text[:300])
    except Exception:  # noqa: BLE001 -- un aviso nunca tumba la petición
        logger.exception("miA2F push %s: error", kind)
