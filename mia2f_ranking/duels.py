# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/duels.py
"""
Duels of miA2F (miA2F S8, H16): two players of the same group, a random
game both have open, the same questions (seed) and units for both, best
of 3 rounds. No websockets on PythonAnywhere: the app polls the state.
---
Duelos de miA2F (miA2F S8, H16): dos jugadores del mismo grupo, un juego
al azar que los dos tengan abierto, las mismas preguntas (semilla) y
unidades para los dos, al mejor de 3 rondas. Sin websockets en
PythonAnywhere: la app consulta el estado cada poco.

Decisions of Miguel Ángel (2026-12-23) / Decisiones de Miguel Ángel:
- Only the own group / solo el propio grupo.
- 60 s looking for a rival, then it expires / 60 s buscando rival y
  luego caduca.
- Direct challenge to an alias of the group / reto directo a un alias
  del grupo.
- Own duel leaderboard / clasificación propia de duelos.
- Unfinished round lost; 2 min away, duel lost / ronda sin terminar
  perdida; 2 min sin aparecer, duelo perdido.

POST /mia2f/api/duel/search/    {player_id, token, offer}
POST /mia2f/api/duel/challenge/ {player_id, token, offer, alias}
POST /mia2f/api/duel/incoming/  {player_id, token}
POST /mia2f/api/duel/accept/    {player_id, token, offer, duel_id}
POST /mia2f/api/duel/state/     {player_id, token, duel_id}
POST /mia2f/api/duel/round/     {player_id, token, duel_id, round, score}
POST /mia2f/api/duel/cancel/    {player_id, token, duel_id}
GET  /mia2f/api/duel/ranking/?player_id=..
offer = {course, reached, games: {game_id: unit where it opens}}
"""
import datetime
import random
import re
import uuid

from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import push
from .models import Duel, Player
from .views import GAME_PATTERN, MAX_SCORE, _error, _json, _player

SEARCH_SECONDS = 60
ABANDON_SECONDS = 120
ROUNDS = 3
WINS_NEEDED = 2
MAX_OFFER_GAMES = 100
ACTIVE = (Duel.SEARCHING, Duel.CHALLENGED, Duel.PLAYING)
# Curso y versión de su contenido («fr-a2@25»): solo se emparejan
# móviles con las mismas preguntas.
COURSE_PATTERN = re.compile(r"^[\w.-]{1,40}@\d{1,6}$")


def _offer(data):
    """The player's offer, cleaned, or None."""
    offer = data.get("offer")
    if not isinstance(offer, dict):
        return None
    course = str(offer.get("course", ""))
    reached = offer.get("reached")
    games = offer.get("games")
    if not COURSE_PATTERN.match(course) or not isinstance(reached, int) or \
            not isinstance(games, dict) or len(games) > MAX_OFFER_GAMES:
        return None
    clean = {
        str(g): u for g, u in games.items()
        if GAME_PATTERN.match(str(g)) and isinstance(u, int) and u <= reached
    }
    if not clean:
        return None
    return {"course": course, "reached": reached, "games": clean}


def _common(offer_a, offer_b):
    """Games both have open with the units of the one less advanced."""
    unit = min(offer_a["reached"], offer_b["reached"])
    games = sorted(
        g for g, opens in offer_a["games"].items()
        if g in offer_b["games"] and max(opens, offer_b["games"][g]) <= unit
    )
    return games, unit


def _push(player, kind, title, text, ttl=300):
    """
    Sends a push notice right after the commit. PythonAnywhere web apps
    do not run threads, so it goes inline (Firebase answers in well
    under a second; push.TIMEOUT_SECONDS caps it).
    ---
    Manda un aviso push justo tras el commit. Las web apps de
    PythonAnywhere no ejecutan hilos, así que va en línea (Firebase
    responde en mucho menos de un segundo; push.TIMEOUT_SECONDS lo
    limita).
    """
    transaction.on_commit(
        lambda: push.notify(player, kind, title, text, ttl=ttl)
    )


def _push_result(duel, player):
    """Notice of the final result for one of the two players."""
    if duel.status != Duel.FINISHED or player is None:
        return
    is_a = duel.player_a_id == player.id
    rival = duel.player_b if is_a else duel.player_a
    wins_a, wins_b = _wins(duel.rounds)
    mine, theirs = (wins_a, wins_b) if is_a else (wins_b, wins_a)
    if duel.result in ("abandon_a", "abandon_b"):
        won = duel.winner_id == player.id
        title = "⚔️ Duelo ganado" if won else "⚔️ Duelo perdido"
        text = ("%s ha abandonado: ganas el duelo." % rival.alias if won
                else "Abandonaste el duelo contra %s." % rival.alias)
    elif duel.winner_id is None:
        title = "⚔️ Duelo empatado"
        text = "Empate con %s (%d-%d)." % (rival.alias, mine, theirs)
    elif duel.winner_id == player.id:
        title = "🏆 ¡Duelo ganado!"
        text = "Ganas a %s por %d-%d." % (rival.alias, mine, theirs)
    else:
        title = "⚔️ Duelo perdido"
        text = "%s gana por %d-%d." % (rival.alias, theirs, mine)
    _push(player, "result", title, text)


def _start(duel, player_b, offer_b):
    """Pairs the duel with player_b; False if no common game."""
    games, unit = _common(duel.a_offer, offer_b)
    if not games:
        return False
    now = timezone.now()
    duel.player_b = player_b
    duel.game = random.choice(games)
    duel.unit = unit
    duel.seed = random.randint(1, 2**31 - 1)
    duel.rounds = [[None, None] for _ in range(ROUNDS)]
    duel.status = Duel.PLAYING
    duel.matched_at = now
    duel.a_seen = now
    duel.b_seen = now
    duel.save()
    _push(duel.player_a, "matched", "⚔️ ¡Duelo en marcha!",
          "Contra %s, al mejor de 3. ¡Entra ya!" % player_b.alias)
    return True


def _expire_stale():
    limit = timezone.now() - datetime.timedelta(seconds=SEARCH_SECONDS)
    Duel.objects.filter(
        status__in=(Duel.SEARCHING, Duel.CHALLENGED), created_at__lt=limit
    ).update(status=Duel.EXPIRED)


def _wins(rounds):
    wins_a = sum(1 for a, b in rounds if a is not None and b is not None
                 and a > b)
    wins_b = sum(1 for a, b in rounds if a is not None and b is not None
                 and b > a)
    return wins_a, wins_b


def _settle(duel):
    """Closes the duel when someone has 2 wins or the 3 rounds are done."""
    wins_a, wins_b = _wins(duel.rounds)
    done = all(a is not None and b is not None for a, b in duel.rounds)
    if wins_a < WINS_NEEDED and wins_b < WINS_NEEDED and not done:
        return
    duel.status = Duel.FINISHED
    duel.finished_at = timezone.now()
    if wins_a > wins_b:
        duel.winner, duel.result = duel.player_a, "a"
    elif wins_b > wins_a:
        duel.winner, duel.result = duel.player_b, "b"
    else:
        duel.winner, duel.result = None, "draw"


def _abandon(duel, loser_is_a):
    """The one who left loses the duel."""
    duel.status = Duel.FINISHED
    duel.finished_at = timezone.now()
    duel.winner = duel.player_b if loser_is_a else duel.player_a
    duel.result = "abandon_a" if loser_is_a else "abandon_b"


def _check_abandon(duel, me_is_a):
    if duel.status != Duel.PLAYING:
        return
    limit = timezone.now() - datetime.timedelta(seconds=ABANDON_SECONDS)
    rival_seen = duel.b_seen if me_is_a else duel.a_seen
    if rival_seen is not None and rival_seen < limit:
        _abandon(duel, loser_is_a=not me_is_a)


def _view(duel, me):
    """The duel as one of its players sees it."""
    me_is_a = duel.player_a_id == me.id
    rival = duel.player_b if me_is_a else duel.player_a
    if duel.status == Duel.CHALLENGED and me_is_a:
        rival = duel.target
    mine = 0 if me_is_a else 1
    rounds = [
        {"you": r[mine], "rival": r[1 - mine]} for r in (duel.rounds or [])
    ]
    current = next(
        (i + 1 for i, r in enumerate(duel.rounds or [])
         if r[0] is None or r[1] is None),
        None,
    )
    wins_a, wins_b = _wins(duel.rounds or [])
    result = None
    if duel.status == Duel.FINISHED:
        if duel.winner_id is None:
            result = "draw"
        else:
            result = "win" if duel.winner_id == me.id else "lose"
    return {
        "duel_id": duel.duel_id,
        "status": duel.status,
        "rival": rival.alias if rival else None,
        "game": duel.game or None,
        "unit": duel.unit,
        "seed": duel.seed,
        "round": current,
        "rounds": rounds,
        "wins": {
            "you": wins_a if me_is_a else wins_b,
            "rival": wins_b if me_is_a else wins_a,
        },
        "result": result,
        "abandon": duel.result.startswith("abandon"),
        "seconds_left": _seconds_left(duel),
    }


def _seconds_left(duel):
    elapsed = (timezone.now() - duel.created_at).total_seconds()
    return max(0, int(SEARCH_SECONDS - elapsed))


def _active_of(player):
    return Duel.objects.filter(
        Q(player_a=player) | Q(player_b=player), status__in=ACTIVE
    ).order_by("-created_at").first()


def _authed(request):
    data = _json(request)
    if not isinstance(data, dict):
        return None, None, _error("Petición no válida.")
    player = _player(data)
    if player is None:
        return None, None, _error("Sin alta en las clasificaciones.",
                                  status=403)
    return data, player, None


@csrf_exempt
@require_POST
def search(request):
    """Looks for a rival of the group, or waits as the one searched."""
    data, me, error = _authed(request)
    if error:
        return error
    offer = _offer(data)
    if offer is None:
        return _error("No tienes juegos abiertos para un duelo.")
    _expire_stale()
    with transaction.atomic():
        current = _active_of(me)
        if current is not None:
            return JsonResponse(_view(current, me))
        waiting = Duel.objects.select_for_update().filter(
            status=Duel.SEARCHING, group=me.group, course=offer["course"],
            target__isnull=True,
        ).exclude(player_a=me).order_by("created_at")
        for duel in waiting:
            if _start(duel, me, offer):
                return JsonResponse(_view(duel, me))
        duel = Duel.objects.create(
            duel_id=uuid.uuid4().hex, group=me.group,
            course=offer["course"], status=Duel.SEARCHING, player_a=me,
            a_offer=offer, a_seen=timezone.now(),
        )
        _push_search(me)
    return JsonResponse(_view(duel, me))


def _push_search(me):
    """
    Tells the rest of the group that someone is looking for a rival
    (miA2F S8); only those not already in a duel. Lives as long as the
    search, so it never arrives late.
    ---
    Avisa al resto del grupo de que alguien busca rival (miA2F S8);
    solo a quien no está ya en un duelo. Dura lo que la búsqueda, así
    que nunca llega tarde.
    """
    others = Player.objects.filter(group=me.group).exclude(
        id=me.id
    ).exclude(push_token="")
    for player in others:
        if _active_of(player) is None:
            _push(player, "search", "⚔️ %s busca rival" % me.alias,
                  "Entra en Duelos en el próximo minuto para jugar.",
                  ttl=SEARCH_SECONDS)


@csrf_exempt
@require_POST
def challenge(request):
    """Challenges an alias of the own group (60 s to accept)."""
    data, me, error = _authed(request)
    if error:
        return error
    offer = _offer(data)
    if offer is None:
        return _error("No tienes juegos abiertos para un duelo.")
    target = Player.objects.filter(
        alias=str(data.get("alias", "")), group=me.group
    ).exclude(id=me.id).first()
    if target is None:
        return _error("Ese alias no está en tu grupo.", status=404)
    _expire_stale()
    with transaction.atomic():
        current = _active_of(me)
        if current is not None:
            return JsonResponse(_view(current, me))
        duel = Duel.objects.create(
            duel_id=uuid.uuid4().hex, group=me.group,
            course=offer["course"], status=Duel.CHALLENGED, player_a=me,
            target=target, a_offer=offer, a_seen=timezone.now(),
        )
        _push(target, "challenge", "⚔️ Te retan a un duelo",
              "%s te reta. Tienes 60 s para aceptar." % me.alias)
    return JsonResponse(_view(duel, me))


@csrf_exempt
@require_POST
def incoming(request):
    """Challenges waiting for this player."""
    data, me, error = _authed(request)
    if error:
        return error
    _expire_stale()
    rows = Duel.objects.filter(
        status=Duel.CHALLENGED, target=me
    ).select_related("player_a").order_by("created_at")
    return JsonResponse({"challenges": [
        {"duel_id": d.duel_id, "from": d.player_a.alias,
         "course": d.course, "seconds_left": _seconds_left(d)}
        for d in rows
    ]})


@csrf_exempt
@require_POST
def accept(request):
    """Accepts a challenge: the duel starts if there is a common game."""
    data, me, error = _authed(request)
    if error:
        return error
    offer = _offer(data)
    if offer is None:
        return _error("No tienes juegos abiertos para un duelo.")
    _expire_stale()
    with transaction.atomic():
        duel = Duel.objects.select_for_update().filter(
            duel_id=str(data.get("duel_id", "")), target=me,
            status=Duel.CHALLENGED,
        ).first()
        if duel is None:
            return _error("Ese reto ya no está disponible.", status=404)
        if duel.course != offer["course"]:
            return _error("Estáis en cursos distintos.", status=409)
        if not _start(duel, me, offer):
            return _error("No tenéis ningún juego en común.", status=409)
    return JsonResponse(_view(duel, me))


def _own_duel(data, me):
    return Duel.objects.select_for_update().filter(
        Q(player_a=me) | Q(player_b=me),
        duel_id=str(data.get("duel_id", "")),
    ).select_related("player_a", "player_b", "target").first()


@csrf_exempt
@require_POST
def state(request):
    """State of the own duel; also says «I am still here»."""
    data, me, error = _authed(request)
    if error:
        return error
    _expire_stale()
    with transaction.atomic():
        duel = _own_duel(data, me)
        if duel is None:
            return _error("Duelo no encontrado.", status=404)
        me_is_a = duel.player_a_id == me.id
        if me_is_a:
            duel.a_seen = timezone.now()
        else:
            duel.b_seen = timezone.now()
        was_playing = duel.status == Duel.PLAYING
        _check_abandon(duel, me_is_a)
        duel.save()
        if was_playing and duel.status == Duel.FINISHED:
            _push_result(
                duel, duel.player_b if me_is_a else duel.player_a
            )
    return JsonResponse(_view(duel, me))


@csrf_exempt
@require_POST
def round_score(request):
    """The score of the player's current round."""
    data, me, error = _authed(request)
    if error:
        return error
    score = data.get("score")
    number = data.get("round")
    if not isinstance(score, int) or not 0 <= score <= MAX_SCORE or \
            not isinstance(number, int):
        return _error("Ronda no válida.")
    with transaction.atomic():
        duel = _own_duel(data, me)
        if duel is None or duel.status != Duel.PLAYING:
            return _error("Ese duelo ya no está en juego.", status=409)
        me_is_a = duel.player_a_id == me.id
        mine = 0 if me_is_a else 1
        rounds = duel.rounds
        current = next(
            (i for i, r in enumerate(rounds) if r[mine] is None), None
        )
        if current is None or current + 1 != number:
            return _error("Esa ronda no toca.", status=409)
        if current > 0 and rounds[current - 1][1 - mine] is None:
            return _error("Tu rival aún no ha terminado la ronda anterior.",
                          status=409)
        rounds[current][mine] = score
        duel.rounds = rounds
        if me_is_a:
            duel.a_seen = timezone.now()
        else:
            duel.b_seen = timezone.now()
        _settle(duel)
        duel.save()
        rival = duel.player_b if me_is_a else duel.player_a
        if duel.status == Duel.FINISHED:
            _push_result(duel, rival)
        elif rounds[current][1 - mine] is None:
            _push(rival, "turn", "⚔️ Te toca",
                  "%s ya ha jugado la ronda %d." % (me.alias, number))
    return JsonResponse(_view(duel, me))


@csrf_exempt
@require_POST
def cancel(request):
    """Stops searching, withdraws a challenge or leaves (loses) a duel."""
    data, me, error = _authed(request)
    if error:
        return error
    with transaction.atomic():
        duel = _own_duel(data, me)
        if duel is None:
            return _error("Duelo no encontrado.", status=404)
        if duel.status in (Duel.SEARCHING, Duel.CHALLENGED):
            duel.status = Duel.CANCELLED
        elif duel.status == Duel.PLAYING:
            _abandon(duel, loser_is_a=duel.player_a_id == me.id)
            _push_result(
                duel,
                duel.player_b if duel.player_a_id == me.id
                else duel.player_a,
            )
        duel.save()
    return JsonResponse(_view(duel, me))


@require_GET
def ranking(request):
    """
    Duel leaderboard of the player's group: wins, draws and losses;
    ordered by wins, then fewer losses.
    ---
    Clasificación de duelos del grupo del jugador: ganados, empatados y
    perdidos; por ganados y luego por menos perdidos.
    """
    me = Player.objects.filter(
        player_id=request.GET.get("player_id", "")
    ).first()
    if me is None:
        return _error("Sin alta en las clasificaciones.", status=403)
    table = {}
    duels = Duel.objects.filter(
        group=me.group, status=Duel.FINISHED
    ).select_related("player_a", "player_b")
    for duel in duels:
        for player in (duel.player_a, duel.player_b):
            if player is None:
                continue
            row = table.setdefault(player.id, {
                "alias": player.alias, "won": 0, "drawn": 0, "lost": 0,
                "me": player.id == me.id,
            })
            if duel.winner_id is None:
                row["drawn"] += 1
            elif duel.winner_id == player.id:
                row["won"] += 1
            else:
                row["lost"] += 1
    order = sorted(table.values(),
                   key=lambda r: (-r["won"], r["lost"], r["alias"]))
    for index, row in enumerate(order, start=1):
        row["position"] = index
    players = list(
        Player.objects.filter(group=me.group).exclude(id=me.id)
        .order_by("alias").values_list("alias", flat=True)
    )
    return JsonResponse({"table": order, "players": players})
