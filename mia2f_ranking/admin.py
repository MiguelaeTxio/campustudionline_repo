# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/admin.py
from django.contrib import admin

from .models import Player, Score


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("alias", "group", "tier", "created_at", "updated_at")
    list_filter = ("group", "tier")
    search_fields = ("alias",)
    exclude = ("token_hash",)


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ("player", "game", "score", "updated_at")
    list_filter = ("game",)
    search_fields = ("player__alias", "game")
