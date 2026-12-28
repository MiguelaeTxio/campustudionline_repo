# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/migrations/0004_streakstate.py
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("mia2f_ranking", "0003_player_push_token"),
    ]

    operations = [
        migrations.CreateModel(
            name="StreakState",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("active_days", models.JSONField(default=list, verbose_name="días con actividad")),
                ("earned_days", models.JSONField(default=list, verbose_name="días con comodín ganado")),
                ("reminders", models.BooleanField(default=True, verbose_name="avisos de racha")),
                ("zone", models.CharField(default="Europe/Madrid", max_length=40, verbose_name="zona horaria")),
                ("sent", models.JSONField(blank=True, default=dict, verbose_name="últimos avisos")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="actualizada")),
                ("player", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="streak", to="mia2f_ranking.player", verbose_name="jugador")),
            ],
            options={"verbose_name": "racha", "verbose_name_plural": "rachas"},
        ),
    ]
