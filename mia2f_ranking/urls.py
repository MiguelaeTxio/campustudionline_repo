# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/urls.py
from django.urls import path

from . import duels, views

app_name = "mia2f_ranking"

urlpatterns = [
    path("api/register/", views.register, name="register"),
    path("api/scores/", views.scores, name="scores"),
    path("api/ranking/", views.ranking, name="ranking"),
    path("api/overall/", views.overall, name="overall"),
    path("api/push-token/", views.push_token, name="push_token"),
    path("api/streak/", views.streak_state, name="streak_state"),
    # Duelos (miA2F S8).
    path("api/duel/search/", duels.search, name="duel_search"),
    path("api/duel/challenge/", duels.challenge, name="duel_challenge"),
    path("api/duel/incoming/", duels.incoming, name="duel_incoming"),
    path("api/duel/accept/", duels.accept, name="duel_accept"),
    path("api/duel/state/", duels.state, name="duel_state"),
    path("api/duel/round/", duels.round_score, name="duel_round"),
    path("api/duel/cancel/", duels.cancel, name="duel_cancel"),
    path("api/duel/ranking/", duels.ranking, name="duel_ranking"),
]
