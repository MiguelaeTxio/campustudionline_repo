# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/orchestrator/api_keys.py
"""
Single-key policy for the Gemini API.
---
Política de clave única para la API de Gemini.

[S034] El 12/12/2026 Google restringió el proyecto AAAA003 por incumplir
sus condiciones: la aplicación repartía las llamadas entre ~98 claves de
proyectos gratuitos y saltaba de una a otra al agotar la cuota (rotación
y cuarentena), lo que equivale a saltarse los límites de uso. Desde
entonces solo se usa la clave activa de AutomationSettings (una clave de
pago); nunca se busca otra, aunque haya más claves habilitadas.
"""
from .models import AutomationSettings


def get_active_api_key():
    """
    Returns the active ApiKey if it is enabled, otherwise None. Never
    falls back to another key.
    ---
    Devuelve la ApiKey activa si está habilitada; si no, None. Nunca
    recurre a otra clave.
    """
    key = AutomationSettings.load().active_api_key
    if key is None:
        return None
    key.refresh_from_db()
    return key if key.is_enabled else None
