# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/models.py
from django.db import models


class Player(models.Model):
    """
    A miA2F install that takes part in the leaderboards. Only the alias
    is shown; the token is stored hashed.
    ---
    Una instalación de miA2F que participa en las clasificaciones. Solo
    se muestra el alias; el token se guarda con hash.
    """

    player_id = models.CharField(
        "id de instalación", max_length=64, unique=True
    )
    alias = models.CharField("alias", max_length=20)
    alias_key = models.CharField(
        "alias normalizado", max_length=20, unique=True
    )
    group = models.CharField("grupo", max_length=40)
    tier = models.CharField("versión", max_length=20)
    token_hash = models.CharField("hash del token", max_length=64)
    # Identificador de Firebase del móvil, para los avisos push (miA2F
    # S8). Vacío sin avisos.
    push_token = models.CharField(
        "identificador de avisos", max_length=255, blank=True, default=""
    )
    created_at = models.DateTimeField("alta", auto_now_add=True)
    updated_at = models.DateTimeField("última actividad", auto_now=True)

    class Meta:
        verbose_name = "jugador"
        verbose_name_plural = "jugadores"

    def __str__(self):
        return "%s (%s)" % (self.alias, self.group)


class Score(models.Model):
    """
    Best score of a player in one game (level * 10000 + answers).
    ---
    Mejor puntuación de un jugador en un juego (nivel * 10000 +
    aciertos).
    """

    player = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="scores",
        verbose_name="jugador",
    )
    game = models.CharField("juego", max_length=80)
    score = models.PositiveIntegerField("puntuación")
    updated_at = models.DateTimeField("fecha", auto_now=True)

    class Meta:
        verbose_name = "récord"
        verbose_name_plural = "récords"
        constraints = [
            models.UniqueConstraint(
                fields=["player", "game"], name="mia2f_one_score_per_game"
            ),
        ]
        indexes = [
            models.Index(fields=["game", "-score"], name="mia2f_score_game_idx"),
        ]

    def __str__(self):
        return "%s · %s · %d" % (self.player.alias, self.game, self.score)


class Duel(models.Model):
    """
    A best-of-3 duel between two players of the same group (miA2F S8):
    same game, same questions (seed) and same units for both.
    ---
    Un duelo al mejor de 3 entre dos jugadores del mismo grupo (miA2F
    S8): mismo juego, mismas preguntas (semilla) y mismas unidades para
    los dos.
    """

    SEARCHING = "searching"
    CHALLENGED = "challenged"
    PLAYING = "playing"
    FINISHED = "finished"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    STATUSES = [
        (SEARCHING, "buscando rival"),
        (CHALLENGED, "reto pendiente"),
        (PLAYING, "en juego"),
        (FINISHED, "terminado"),
        (CANCELLED, "cancelado"),
        (EXPIRED, "caducado"),
    ]

    duel_id = models.CharField("id", max_length=32, unique=True)
    group = models.CharField("grupo", max_length=40)
    course = models.CharField("curso", max_length=60)
    status = models.CharField("estado", max_length=12, choices=STATUSES)
    player_a = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="duels_as_a",
        verbose_name="jugador A",
    )
    player_b = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="duels_as_b",
        null=True, blank=True, verbose_name="jugador B",
    )
    target = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="duels_targeted",
        null=True, blank=True, verbose_name="retado",
    )
    a_offer = models.JSONField("juegos de A", default=dict)
    game = models.CharField("juego", max_length=80, blank=True)
    unit = models.PositiveSmallIntegerField("hasta la unidad", default=1)
    seed = models.BigIntegerField("semilla", default=0)
    rounds = models.JSONField("rondas", default=list)
    a_seen = models.DateTimeField("A visto", null=True, blank=True)
    b_seen = models.DateTimeField("B visto", null=True, blank=True)
    winner = models.ForeignKey(
        Player, on_delete=models.SET_NULL, related_name="duels_won",
        null=True, blank=True, verbose_name="ganador",
    )
    result = models.CharField("final", max_length=20, blank=True)
    created_at = models.DateTimeField("creado", auto_now_add=True)
    matched_at = models.DateTimeField("emparejado", null=True, blank=True)
    finished_at = models.DateTimeField("terminado", null=True, blank=True)

    class Meta:
        verbose_name = "duelo"
        verbose_name_plural = "duelos"
        indexes = [
            models.Index(fields=["status", "group", "course"],
                         name="mia2f_duel_lookup_idx"),
        ]

    def __str__(self):
        rival = self.player_b.alias if self.player_b else "?"
        return "%s ⚔ %s (%s)" % (self.player_a.alias, rival, self.status)


class StreakState(models.Model):
    """
    Copy of a player's streak days, uploaded by the app, so the server
    can send the daily streak reminders as push notices (miA2F S8).
    ---
    Copia de los días de racha de un jugador, que sube la app, para que
    el servidor mande los recordatorios diarios de racha como avisos
    push (miA2F S8).
    """

    player = models.OneToOneField(
        Player, on_delete=models.CASCADE, related_name="streak",
        verbose_name="jugador",
    )
    active_days = models.JSONField("días con actividad", default=list)
    earned_days = models.JSONField(
        "días con comodín ganado", default=list
    )
    reminders = models.BooleanField("avisos de racha", default=True)
    zone = models.CharField(
        "zona horaria", max_length=40, default="Europe/Madrid"
    )
    # {momento: "AAAA-MM-DD"} del último envío, para no repetir.
    sent = models.JSONField("últimos avisos", default=dict, blank=True)
    updated_at = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "racha"
        verbose_name_plural = "rachas"

    def __str__(self):
        return "Racha de %s" % self.player.alias
