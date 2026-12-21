# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/apps.py
from django.apps import AppConfig


class Mia2fRankingConfig(AppConfig):
    """
    Leaderboards of the miA2F Android app (miA2F S8, H16).
    ---
    Clasificaciones de la app Android miA2F (miA2F S8, H16).
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mia2f_ranking"
    verbose_name = "Clasificaciones de miA2F"
