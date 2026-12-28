# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/views.py
"""
JSON API of the miA2F leaderboards (miA2F S8, H16).
---
API JSON de las clasificaciones de miA2F (miA2F S8, H16).

POST /mia2f/api/register/ {player_id, alias, signature | qr}
     -> {token, group}
POST /mia2f/api/scores/   {player_id, token, scores: {game: score}}
     -> {saved}
GET  /mia2f/api/ranking/?game=..&scope=group|all&player_id=..
     -> {top: [{position, alias, score, me}], me: {position, score}}
GET  /mia2f/api/overall/?games=a,b,..&scope=group|all&player_id=..
     -> the same, with points by position plus level in each game,
        and the player's detail per game in me.games
        / lo mismo, con puntos por puesto más nivel en cada juego, y el
        detalle del jugador por juego en me.games
"""
import hashlib
import json
import logging
import re
import secrets
import unicodedata

from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import credentials, push, streak
from .models import Player, Score, StreakState

logger = logging.getLogger(__name__)

ALIAS_PATTERN = re.compile(r"^[\w .-]{3,20}$", re.UNICODE)
PLAYER_ID_PATTERN = re.compile(r"^[0-9a-fA-F-]{16,64}$")
GAME_PATTERN = re.compile(r"^[\w:.-]{1,80}$")
MAX_SCORE = 10_000_000
MAX_GAMES_PER_REQUEST = 100
TOP_SIZE = 10
# Recordman de todos los juegos (Miguel Ángel, miA2F S8): «puntos por
# puesto y suma de niveles, conjuntándolo». En cada juego, puntos por
# puesto como en la Fórmula 1 (1.º 10, 2.º 8, 3.º 6, luego 5, 4, 3, 2 y
# 1) más el nivel alcanzado (puntuación // SCORE_PER_LEVEL).
POSITION_POINTS = [10, 8, 6, 5, 4, 3, 2, 1]
SCORE_PER_LEVEL = 10_000
MAX_OVERALL_GAMES = 100


def _error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def _json(request):
    try:
        return json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None


def _hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _alias_key(alias):
    """Case- and accent-insensitive key, so «Ana» and «ána» clash."""
    plain = unicodedata.normalize("NFKD", alias.strip().casefold())
    return "".join(c for c in plain if not unicodedata.combining(c))[:20]


def _player(data):
    """The player of a signed-in request, or None."""
    player_id = str(data.get("player_id", ""))
    token = str(data.get("token", ""))
    if not player_id or not token:
        return None
    player = Player.objects.filter(player_id=player_id).first()
    if player is None or not secrets.compare_digest(
        player.token_hash, _hash(token)
    ):
        return None
    return player


@csrf_exempt
@require_POST
def register(request):
    """
    Signs a miA2F install in (or renames it) after checking its proof.
    ---
    Da de alta una instalación de miA2F (o le cambia el alias) tras
    comprobar su prueba.
    """
    data = _json(request)
    if not isinstance(data, dict):
        return _error("Petición no válida.")
    player_id = str(data.get("player_id", ""))
    alias = str(data.get("alias", "")).strip()
    if not PLAYER_ID_PATTERN.match(player_id):
        return _error("Instalación no válida.")
    if not ALIAS_PATTERN.match(alias):
        return _error(
            "El alias debe tener de 3 a 20 letras, números, espacios, "
            "puntos o guiones."
        )
    if data.get("signature"):
        proof = credentials.check_total(player_id, str(data["signature"]))
    else:
        proof = credentials.check_qr(str(data.get("qr", "")))
    if proof is None:
        return _error("No se ha podido comprobar el acceso.", status=403)
    tier, group = proof
    key = _alias_key(alias)
    taken = Player.objects.filter(alias_key=key).exclude(
        player_id=player_id
    ).exists()
    if taken:
        return _error("Ese alias ya lo usa otra persona.", status=409)
    token = secrets.token_urlsafe(32)
    with transaction.atomic():
        Player.objects.update_or_create(
            player_id=player_id,
            defaults={
                "alias": alias,
                "alias_key": key,
                "group": group,
                "tier": tier,
                "token_hash": _hash(token),
            },
        )
    logger.info("miA2F: alta de «%s» (%s, %s)", alias, tier, group)
    return JsonResponse({"token": token, "group": group, "alias": alias})


@csrf_exempt
@require_POST
def scores(request):
    """
    Saves the player's best scores (keeps the highest of each game).
    ---
    Guarda los mejores récords del jugador (se queda con el más alto de
    cada juego).
    """
    data = _json(request)
    if not isinstance(data, dict):
        return _error("Petición no válida.")
    player = _player(data)
    if player is None:
        return _error("Sin alta en las clasificaciones.", status=403)
    entries = data.get("scores")
    if not isinstance(entries, dict) or len(entries) > MAX_GAMES_PER_REQUEST:
        return _error("Récords no válidos.")
    saved = 0
    with transaction.atomic():
        for game, value in entries.items():
            if not GAME_PATTERN.match(str(game)) or not isinstance(
                value, int
            ) or not 0 < value <= MAX_SCORE:
                continue
            score, created = Score.objects.get_or_create(
                player=player, game=game, defaults={"score": value}
            )
            if created:
                saved += 1
            elif value > score.score:
                score.score = value
                score.save(update_fields=["score", "updated_at"])
                saved += 1
        player.save(update_fields=["updated_at"])
    return JsonResponse({"saved": saved})


@require_GET
def ranking(request):
    """
    Top of a game, for the player's group or for everybody, with the
    player's own position.
    ---
    Cabeza de la clasificación de un juego, de su grupo o de todos, con
    el puesto del propio jugador.
    """
    game = request.GET.get("game", "")
    if not GAME_PATTERN.match(game):
        return _error("Juego no válido.")
    player = Player.objects.filter(
        player_id=request.GET.get("player_id", "")
    ).first()
    scope = request.GET.get("scope", "group")
    rows = Score.objects.filter(game=game).select_related("player")
    if scope == "group" and player is not None:
        rows = rows.filter(player__group=player.group)
    rows = rows.order_by("-score", "updated_at")
    top = [
        {
            "position": index,
            "alias": row.player.alias,
            "score": row.score,
            "me": player is not None and row.player_id == player.id,
        }
        for index, row in enumerate(rows[:TOP_SIZE], start=1)
    ]
    me = None
    if player is not None:
        mine = rows.filter(player=player).first()
        if mine is not None:
            ahead = rows.filter(score__gt=mine.score).count() + rows.filter(
                score=mine.score, updated_at__lt=mine.updated_at
            ).count()
            me = {"position": ahead + 1, "score": mine.score}
    return JsonResponse({
        "game": game,
        "scope": scope,
        "group": player.group if player else None,
        "total": rows.count(),
        "top": top,
        "me": me,
    })


@require_GET
def overall(request):
    """
    Overall leaderboard of several games (those of one course): each
    game gives points by position (POSITION_POINTS) plus the level
    reached, and they add up. Ties go to the earliest record.
    ---
    Clasificación conjunta de varios juegos (los de un curso): cada
    juego da puntos por puesto (POSITION_POINTS) más el nivel alcanzado,
    y se suman. Los empates los gana quien tiene el récord más antiguo.
    """
    games = [
        g for g in request.GET.get("games", "").split(",")
        if GAME_PATTERN.match(g)
    ][:MAX_OVERALL_GAMES]
    if not games:
        return _error("Juegos no válidos.")
    player = Player.objects.filter(
        player_id=request.GET.get("player_id", "")
    ).first()
    scope = request.GET.get("scope", "group")
    rows = Score.objects.filter(game__in=games).select_related("player")
    if scope == "group" and player is not None:
        rows = rows.filter(player__group=player.group)
    by_game = {}
    for row in rows.order_by("game", "-score", "updated_at"):
        by_game.setdefault(row.game, []).append(row)
    points = {}
    detail = {}
    first_at = {}
    aliases = {}
    for game, ordered in by_game.items():
        for index, row in enumerate(ordered):
            position = (
                POSITION_POINTS[index] if index < len(POSITION_POINTS) else 0
            )
            level = row.score // SCORE_PER_LEVEL
            gained = position + level
            points[row.player_id] = points.get(row.player_id, 0) + gained
            detail.setdefault(row.player_id, {})[game] = {
                "position": position,
                "level": level,
            }
            aliases[row.player_id] = row.player.alias
            seen = first_at.get(row.player_id)
            if seen is None or row.updated_at < seen:
                first_at[row.player_id] = row.updated_at
    order = sorted(points, key=lambda pid: (-points[pid], first_at[pid]))
    top = [
        {
            "position": index,
            "alias": aliases[pid],
            "score": points[pid],
            "me": player is not None and pid == player.id,
        }
        for index, pid in enumerate(order[:TOP_SIZE], start=1)
    ]
    me = None
    if player is not None and player.id in points:
        me = {
            "position": order.index(player.id) + 1,
            "score": points[player.id],
            "games": detail.get(player.id, {}),
        }
    return JsonResponse({
        "game": "overall",
        "scope": scope,
        "group": player.group if player else None,
        "total": len(order),
        "top": top,
        "me": me,
    })


@csrf_exempt
@require_POST
def push_token(request):
    """
    Saves the Firebase id of the player's phone, for push notices.
    ---
    Guarda el identificador de Firebase del móvil del jugador, para los
    avisos push.
    """
    data = _json(request)
    if not isinstance(data, dict):
        return _error("Petición no válida.")
    player = _player(data)
    if player is None:
        return _error("Sin alta en las clasificaciones.", status=403)
    token = str(data.get("push_token", "")).strip()
    if not 20 <= len(token) <= 255:
        return _error("Identificador no válido.")
    Player.objects.filter(push_token=token).exclude(id=player.id).update(
        push_token=""
    )
    player.push_token = token
    player.save(update_fields=["push_token", "updated_at"])
    return JsonResponse({"saved": 1})


MAX_STREAK_DAYS = 2000


@csrf_exempt
@require_POST
def streak_state(request):
    """
    Saves the player's streak days, for the daily reminders by push.
    Answers whether the server will send them, so the app stops its
    own reminders and they never arrive twice.
    ---
    Guarda los días de racha del jugador, para los recordatorios
    diarios por push. Responde si los mandará el servidor, para que la
    app deje los suyos y nunca lleguen dos veces.
    """
    data = _json(request)
    if not isinstance(data, dict):
        return _error("Petición no válida.")
    player = _player(data)
    if player is None:
        return _error("Sin alta en las clasificaciones.", status=403)
    days = {}
    for key in ("active_days", "earned_days"):
        values = data.get(key)
        if not isinstance(values, list) or len(values) > MAX_STREAK_DAYS:
            return _error("Días no válidos.")
        days[key] = sorted({
            str(value)[:10] for value in values
            if streak.valid_day(value)
        })
    zone = str(data.get("zone", "Europe/Madrid"))[:40]
    state, _ = StreakState.objects.get_or_create(player=player)
    state.active_days = days["active_days"]
    state.earned_days = days["earned_days"]
    state.reminders = bool(data.get("reminders", True))
    state.zone = zone if streak.valid_zone(zone) else "Europe/Madrid"
    state.save()
    return JsonResponse({
        "push": bool(player.push_token) and push.available(),
    })
