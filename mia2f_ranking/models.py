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
