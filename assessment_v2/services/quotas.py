# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/assessment_v2/services/quotas.py
import logging
from datetime import timedelta

from django.db.models import Q
from django.utils import timezone

from assessment_v2.models.main import Exam
from assessment_v2.models.plans import SubscriptionPlan, UserSubscription

logger = logging.getLogger(__name__)

PENALTY_REASON = (
    "PENALIZACIÓN TOTAL: Has dejado caducar una evaluación sin realizarla. "
    "Has perdido toda tu cuota semanal."
)


class QuotaService:
    """
    Service to manage exam quotas and automatic subscription assignments.
    ---
    Servicio para gestionar las cuotas de exámenes y la asignación
    automática de suscripciones.
    """

    @classmethod
    def get_or_create_default_subscription(cls, user):
        """
        Returns the active subscription, assigning FREE (or DIOS for
        superusers) when the user has none.
        ---
        Devuelve la suscripción activa; asigna FREE (o DIOS a los
        superusuarios) si el usuario no tiene ninguna.

        [S034] UserSubscription es OneToOne con el usuario: con una fila
        inactiva, crear otra reventaba con IntegrityError. Una suscripción
        inactiva cae al plan por defecto sin tocar su fila: se devuelve una
        instancia sin guardar, solo para calcular la cuota.
        """
        sub = UserSubscription.objects.filter(user=user).first()
        if sub and sub.is_active:
            return sub

        if user.is_superuser:
            target_code = SubscriptionPlan.CODE_DIOS
        else:
            target_code = SubscriptionPlan.CODE_FREE
        # Default limits if the plan doesn't exist in DB yet
        # Límites por defecto si el plan aún no existe en la BD
        defaults = {
            'daily_exam_limit': 9999 if user.is_superuser else 1,
            'weekly_exam_limit': 9999 if user.is_superuser else 3,
            'description': 'Asignación automática por sistema.'
        }
        plan, _ = SubscriptionPlan.objects.get_or_create(
            name=target_code, defaults=defaults
        )
        if sub:
            return UserSubscription(user=user, plan=plan, is_active=False)

        sub = UserSubscription.objects.create(user=user, plan=plan)
        logger.info(
            f"Auto-assigned {target_code} plan to user {user.username}"
        )
        return sub

    @classmethod
    def _evaluate(cls, user):
        """
        Single source of truth for the sliding-window rules. Returns
        (allowed, reason, next_available, daily_count, daily_limit).
        ---
        Fuente única de verdad de las reglas de ventana móvil. Devuelve
        (permitido, motivo, próxima_disponibilidad, uso_diario,
        límite_diario).

        [S034] Antes, la interfaz (get_quota_details) y el backend
        (check_exam_eligibility) calculaban la cuota por separado: la
        interfaz contaba los exámenes en ERROR (bloqueaba a quien el
        backend dejaba pasar) e ignoraba el límite semanal y la
        penalización FREE (ofrecía «Solicitar nueva evaluación» a quien el
        backend iba a rechazar). Ahora ambos salen de aquí.
        """
        plan = cls.get_or_create_default_subscription(user).plan
        now = timezone.now()
        day_start = now - timedelta(hours=24)
        week_start = now - timedelta(days=7)

        # ERROR exams never consume quota: the failure email tells the
        # user so. / Los exámenes en ERROR nunca consumen cuota: el email
        # de fallo se lo dice expresamente al usuario.
        counted = Exam.objects.filter(user=user).exclude(status='ERROR')
        daily = list(counted.filter(created_at__gte=day_start)
                     .order_by('created_at')
                     .values_list('created_at', flat=True))
        weekly = list(counted.filter(created_at__gte=week_start)
                      .order_by('created_at')
                      .values_list('created_at', flat=True))

        blocks = []  # (reason, next_available)
        if len(daily) >= plan.daily_exam_limit:
            # The window frees a slot 24h after the exam that must drop out
            # / La ventana libera hueco 24h después del examen que debe salir
            oldest = daily[len(daily) - plan.daily_exam_limit]
            blocks.append((
                f"Límite diario alcanzado "
                f"({len(daily)}/{plan.daily_exam_limit}).",
                oldest + timedelta(hours=24)
            ))

        # CRITICAL RULE: Zero Tolerance Penalty for Free Plan (Anti-Abuse)
        # REGLA CRÍTICA: Penalización de Tolerancia Cero para Plan Gratuito
        # Lazy check kept as defence in depth for the READY limbo between
        # expiry and the hourly expire_untaken_assessments run.
        # Lazy-check mantenido como defensa en profundidad para el limbo
        # READY entre la caducidad y la pasada horaria de
        # expire_untaken_assessments.
        if plan.name == SubscriptionPlan.CODE_FREE:
            expired = Exam.objects.filter(
                user=user, created_at__gte=week_start
            ).filter(
                Q(status='EXPIRED_UNTAKEN')
                | (Q(status='READY') & Q(expiration_date__lt=now))
            ).order_by('-created_at').values_list('created_at', flat=True)
            latest_expired = expired.first()
            if latest_expired:
                blocks.append(
                    (PENALTY_REASON, latest_expired + timedelta(days=7))
                )

        if len(weekly) >= plan.weekly_exam_limit:
            oldest = weekly[len(weekly) - plan.weekly_exam_limit]
            blocks.append((
                f"Límite semanal alcanzado "
                f"({len(weekly)}/{plan.weekly_exam_limit}).",
                oldest + timedelta(days=7)
            ))

        if not blocks:
            return True, "OK", None, len(daily), plan.daily_exam_limit
        # The reported reason is the first rule that blocks (same order as
        # before); availability is when ALL blocking rules have lifted.
        # El motivo es la primera regla que bloquea (mismo orden que antes);
        # la disponibilidad, cuando se han levantado TODAS.
        next_available = max(b[1] for b in blocks)
        return (False, blocks[0][0], next_available, len(daily),
                plan.daily_exam_limit)

    @classmethod
    def check_exam_eligibility(cls, user):
        """
        Checks if the user can generate an exam based on a sliding window.
        ---
        Verifica si el usuario puede generar un examen basado en una
        ventana móvil.
        """
        allowed, reason, _, _, _ = cls._evaluate(user)
        return allowed, reason

    @classmethod
    def get_quota_details(cls, user):
        """
        Returns detailed timing and availability for the UI Dashboard.
        ---
        Devuelve tiempos detallados y disponibilidad para el Dashboard de
        la UI.
        """
        allowed, reason, next_available, daily_count, daily_limit = (
            cls._evaluate(user)
        )
        return {
            'daily_usage': daily_count,
            'daily_limit': daily_limit,
            'next_available': next_available,
            'can_generate': allowed,
            'reason': None if allowed else reason,
        }
