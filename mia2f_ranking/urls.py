# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/urls.py
from django.urls import path

from . import views

app_name = "mia2f_ranking"

urlpatterns = [
    path("api/register/", views.register, name="register"),
    path("api/scores/", views.scores, name="scores"),
    path("api/ranking/", views.ranking, name="ranking"),
    path("api/overall/", views.overall, name="overall"),
]
