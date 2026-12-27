# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/migrations/0003_player_push_token.py
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("mia2f_ranking", "0002_duel"),
    ]

    operations = [
        migrations.AddField(
            model_name="player",
            name="push_token",
            field=models.CharField(blank=True, default="", max_length=255, verbose_name="identificador de avisos"),
        ),
    ]
