# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/streak.py
"""
Daily streak reminders of miA2F as push notices (miA2F S8, H16). Same
rules and texts as the app (StreakCalculator / StreakReminder), so the
notice is the same whether the phone or the server sends it.
---
Recordatorios diarios de racha de miA2F como avisos push (miA2F S8,
H16). Mismas reglas y textos que la app (StreakCalculator /
StreakReminder), así el aviso es igual lo mande el móvil o el servidor.
"""
import datetime
import logging
import zoneinfo

from . import push
from .models import StreakState

logger = logging.getLogger(__name__)

MAX_SHIELDS = 3
SHIELD_EVERY_DAYS = 7

# Momento -> (hora, minuto). La tarea corre a :00 y :30, así que cada
# momento cae en una sola pasada.
EVENING = "EVENING"
LAST_CALL = "LAST_CALL"
MORNING = "MORNING"
MOMENTS = {
    EVENING: (20, 0),
    LAST_CALL: (22, 30),
    MORNING: (9, 0),
}
WINDOW_MINUTES = 30


def _dates(values):
    days = set()
    for value in values or []:
        try:
            days.add(datetime.date.fromisoformat(str(value)))
        except ValueError:
            continue
    return days


def valid_day(value):
    try:
        datetime.date.fromisoformat(str(value)[:10])
        return True
    except ValueError:
        return False


def valid_zone(name):
    try:
        zoneinfo.ZoneInfo(name)
        return True
    except (zoneinfo.ZoneInfoNotFoundError, ValueError):
        return False


def compute(active_days, earned_on, today):
    """
    Replays the days like StreakCalculator.compute in the app.
    ---
    Recorre los días como StreakCalculator.compute de la app.
    Devuelve dict con current, shields y shield_days.
    """
    earned = {}
    for day in earned_on:
        earned[day] = earned.get(day, 0) + 1
    everything = set(active_days) | set(earned)
    result = {"current": 0, "shields": 0, "shield_days": set()}
    if not everything:
        return result
    current = shields = 0
    shield_days = set()
    day = min(everything)
    while day <= today:
        shields = min(shields + earned.get(day, 0), MAX_SHIELDS)
        if day in active_days:
            current += 1
            if current % SHIELD_EVERY_DAYS == 0:
                shields = min(shields + 1, MAX_SHIELDS)
        elif day == today:
            pass
        elif current > 0 and shields > 0:
            shields -= 1
            shield_days.add(day)
        else:
            current = 0
        day += datetime.timedelta(days=1)
    result.update(current=current, shields=shields, shield_days=shield_days)
    return result


def _days(count):
    return "1 día" if count == 1 else "%d días" % count


def message(moment, active, earned, today):
    """
    Title and text of a moment, or None (same as the app).
    ---
    Título y texto de un momento, o None (igual que la app).
    """
    status = compute(active, earned, today)
    active_today = today in active
    if moment == EVENING:
        if active_today:
            return None
        # Recordatorio diario: sin racha también avisa, para empezar una.
        if status["current"] == 0:
            return ("🔥 Empieza una racha",
                    "Hoy aún no has practicado. Una partida basta para "
                    "empezar una racha.")
        if status["shields"] > 0:
            text = ("Hoy aún no has practicado. Si no lo haces, se "
                    "gastará un comodín 🛡️.")
        else:
            text = ("Hoy aún no has practicado: tu racha se pierde a "
                    "medianoche.")
        return "🔥 Racha de %s" % _days(status["current"]), text
    if moment == LAST_CALL:
        if active_today or status["current"] == 0:
            return None
        return ("⏰ Última oportunidad",
                "Quedan menos de dos horas para salvar tu racha de %s. "
                "Una partida basta." % _days(status["current"]))
    yesterday = today - datetime.timedelta(days=1)
    if yesterday in status["shield_days"]:
        return ("🛡️ Comodín gastado",
                "Ayer no practicaste y un comodín salvó tu racha de %s. "
                "Te quedan %d." % (_days(status["current"]),
                                   status["shields"]))
    # La racha que había anoche: la de ayer contando ayer como «hoy».
    last_night = compute(active, earned, yesterday)["current"]
    if last_night > 0 and status["current"] == 0:
        return ("💔 Racha perdida",
                "Ayer no practicaste y se perdió tu racha de %s. Hoy "
                "puedes empezar otra." % _days(last_night))
    return None


def _moment_now(local):
    for moment, (hour, minute) in MOMENTS.items():
        start = local.replace(hour=hour, minute=minute, second=0,
                              microsecond=0)
        delta = (local - start).total_seconds()
        if 0 <= delta < WINDOW_MINUTES * 60:
            return moment
    return None


def _diagnose(state, now):
    """
    One log line per player with what decides their reminders (no
    personal data: alias, counters and dates).
    ---
    Una línea de log por jugador con lo que decide sus avisos (sin
    datos personales: alias, contadores y fechas).
    """
    try:
        zone = zoneinfo.ZoneInfo(state.zone)
    except (zoneinfo.ZoneInfoNotFoundError, ValueError):
        zone = zoneinfo.ZoneInfo("Europe/Madrid")
    today = now.astimezone(zone).date()
    active = _dates(state.active_days)
    status = compute(active, sorted(_dates(state.earned_days)), today)
    recent = sorted(day.isoformat() for day in active)[-3:]
    logger.info(
        "miA2F racha diag: %s avisos=%s push=%s racha=%d comodines=%d "
        "hoy=%s ultimos=%s enviados=%s",
        state.player.alias, state.reminders, bool(state.player.push_token),
        status["current"], status["shields"], today in active, recent,
        state.sent,
    )


def send_due(now=None):
    """
    Sends the reminders due now, each player in their own time zone.
    ---
    Manda los recordatorios que tocan ahora, cada jugador en su zona
    horaria. Devuelve cuántos se mandaron.
    """
    now = now or datetime.datetime.now(datetime.timezone.utc)
    sent = 0
    states = StreakState.objects.select_related("player")
    for state in states:
        try:
            zone = zoneinfo.ZoneInfo(state.zone)
        except (zoneinfo.ZoneInfoNotFoundError, ValueError):
            zone = zoneinfo.ZoneInfo("Europe/Madrid")
        local = now.astimezone(zone)
        moment = _moment_now(local)
        if moment is not None:
            _diagnose(state, now)
        if not state.reminders or not state.player.push_token:
            continue
        today = local.date()
        if moment is None or state.sent.get(moment) == today.isoformat():
            continue
        state.sent[moment] = today.isoformat()
        state.save(update_fields=["sent"])
        text = message(moment, _dates(state.active_days),
                       sorted(_dates(state.earned_days)), today)
        if text is None:
            continue
        push.notify(state.player, "streak", text[0], text[1],
                    channel="streak")
        sent += 1
    logger.info("miA2F racha: %d avisos enviados", sent)
    return sent
