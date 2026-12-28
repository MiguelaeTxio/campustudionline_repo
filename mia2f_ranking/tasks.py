# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/mia2f_ranking/tasks.py
from celery import shared_task

from . import streak


@shared_task(name="mia2f_ranking.tasks.send_streak_reminders")
def send_streak_reminders():
    """
    Daily streak reminders of miA2F (runs at :00 and :30).
    ---
    Recordatorios diarios de racha de miA2F (corre a :00 y :30).
    """
    return streak.send_due()
