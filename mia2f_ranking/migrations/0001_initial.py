# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/migrations/0001_initial.py
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Player",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("player_id", models.CharField(max_length=64, unique=True, verbose_name="id de instalación")),
                ("alias", models.CharField(max_length=20, verbose_name="alias")),
                ("alias_key", models.CharField(max_length=20, unique=True, verbose_name="alias normalizado")),
                ("group", models.CharField(max_length=40, verbose_name="grupo")),
                ("tier", models.CharField(max_length=20, verbose_name="versión")),
                ("token_hash", models.CharField(max_length=64, verbose_name="hash del token")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="alta")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="última actividad")),
            ],
            options={
                "verbose_name": "jugador",
                "verbose_name_plural": "jugadores",
            },
        ),
        migrations.CreateModel(
            name="Score",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("game", models.CharField(max_length=80, verbose_name="juego")),
                ("score", models.PositiveIntegerField(verbose_name="puntuación")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="fecha")),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scores", to="mia2f_ranking.player", verbose_name="jugador")),
            ],
            options={
                "verbose_name": "récord",
                "verbose_name_plural": "récords",
                "indexes": [models.Index(fields=["game", "-score"], name="mia2f_score_game_idx")],
                "constraints": [models.UniqueConstraint(fields=("player", "game"), name="mia2f_one_score_per_game")],
            },
        ),
    ]
