# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/admin.py
from django.contrib import admin

from .models import Duel, Player, Score, StreakState


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("alias", "group", "tier", "created_at", "updated_at")
    list_filter = ("group", "tier")
    search_fields = ("alias",)
    exclude = ("token_hash", "push_token")


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ("player", "game", "score", "updated_at")
    list_filter = ("game",)
    search_fields = ("player__alias", "game")


@admin.register(Duel)
class DuelAdmin(admin.ModelAdmin):
    list_display = ("__str__", "group", "game", "status", "result",
                    "created_at")
    list_filter = ("status", "group")


@admin.register(StreakState)
class StreakStateAdmin(admin.ModelAdmin):
    list_display = ("player", "reminders", "zone", "updated_at")
    readonly_fields = ("active_days", "earned_days", "sent")
