# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/migrations/0002_duel.py
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("mia2f_ranking", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Duel",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("duel_id", models.CharField(max_length=32, unique=True, verbose_name="id")),
                ("group", models.CharField(max_length=40, verbose_name="grupo")),
                ("course", models.CharField(max_length=60, verbose_name="curso")),
                ("status", models.CharField(choices=[("searching", "buscando rival"), ("challenged", "reto pendiente"), ("playing", "en juego"), ("finished", "terminado"), ("cancelled", "cancelado"), ("expired", "caducado")], max_length=12, verbose_name="estado")),
                ("a_offer", models.JSONField(default=dict, verbose_name="juegos de A")),
                ("game", models.CharField(blank=True, max_length=80, verbose_name="juego")),
                ("unit", models.PositiveSmallIntegerField(default=1, verbose_name="hasta la unidad")),
                ("seed", models.BigIntegerField(default=0, verbose_name="semilla")),
                ("rounds", models.JSONField(default=list, verbose_name="rondas")),
                ("a_seen", models.DateTimeField(blank=True, null=True, verbose_name="A visto")),
                ("b_seen", models.DateTimeField(blank=True, null=True, verbose_name="B visto")),
                ("result", models.CharField(blank=True, max_length=20, verbose_name="final")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="creado")),
                ("matched_at", models.DateTimeField(blank=True, null=True, verbose_name="emparejado")),
                ("finished_at", models.DateTimeField(blank=True, null=True, verbose_name="terminado")),
                ("player_a", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="duels_as_a", to="mia2f_ranking.player", verbose_name="jugador A")),
                ("player_b", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="duels_as_b", to="mia2f_ranking.player", verbose_name="jugador B")),
                ("target", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="duels_targeted", to="mia2f_ranking.player", verbose_name="retado")),
                ("winner", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="duels_won", to="mia2f_ranking.player", verbose_name="ganador")),
            ],
            options={
                "verbose_name": "duelo",
                "verbose_name_plural": "duelos",
                "indexes": [models.Index(fields=["status", "group", "course"], name="mia2f_duel_lookup_idx")],
            },
        ),
    ]
