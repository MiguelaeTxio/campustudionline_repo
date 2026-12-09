#!/bin/bash
# Servicio Primario BLINDADO: Beat + Worker HP
# Incluye gestión de zombies para evitar duplicidad de workers al reiniciar.

PROJECT_DIR="/home/MiguelAeTxio/PROJECTS/CampuStudiOnline"
VENV_BIN="/home/MiguelAeTxio/.virtualenvs/campus_pa_env_py3.12/bin"

cd "$PROJECT_DIR" || { echo "ERROR: Directorio no encontrado"; exit 1; }

# Patrón del worker HP en la línea de comandos (Celery no expande %h ahí)
HP_PATTERN="--hostname=hp_worker@"

# Función para matar procesos hijos al reiniciar el bucle
# [S034] Antes: kill -9 $HP_PID. Ese PID es el del envoltorio
# `python -m dotenv run` (python-dotenv 1.0.1 lanza el comando con Popen),
# no el de Celery: el worker quedaba huérfano y vivo, y cada caída de Beat
# dejaba una copia más (7 hp_worker simultáneos desde el 05/12/2026, tarpit
# de CPU). Ahora se para el worker por su nombre de nodo, con parada
# ordenada (TERM) y KILL solo si no ha salido en 15 s.
cleanup_workers() {
    if pgrep -f -- "$HP_PATTERN" >/dev/null; then
        echo ">> [Limpieza] Deteniendo Worker HP anterior ($(pgrep -f -- "$HP_PATTERN" | tr '\n' ' '))..."
        pkill -TERM -f -- "$HP_PATTERN"
        for _ in $(seq 1 15); do
            pgrep -f -- "$HP_PATTERN" >/dev/null || break
            sleep 1
        done
        pkill -KILL -f -- "$HP_PATTERN" 2>/dev/null
    fi
    if [ -n "$HP_PID" ]; then
        kill -9 "$HP_PID" 2>/dev/null
    fi
    rm -f celerybeat.pid beat.pid
}

# Trap para asegurar limpieza si se mata el script manualmente
trap "cleanup_workers; exit" INT TERM EXIT

while true; do
    cleanup_workers
    echo "--- [$(date)] Iniciando Ciclo de Servicio Primario ---"

    # 1. Lanzar Worker High Priority en background (Con límite de memoria)
    "$VENV_BIN/python" -m dotenv run "$VENV_BIN/celery" -A core worker \
        -Q high_priority \
        --loglevel=info \
        --concurrency=1 \
        --max-memory-per-child=250000 \
        --hostname=hp_worker@%h 2>&1 &
    
    HP_PID=$!
    echo ">> Worker High Priority iniciado en background (PID: $HP_PID)"

    sleep 5

    # 2. Lanzar Celery Beat en primer plano (Proceso Bloqueante Principal)
    echo ">> Iniciando Celery Beat (Scheduler)..."
    "$VENV_BIN/python" -m dotenv run "$VENV_BIN/celery" -A core beat \
        --loglevel=info \
        --scheduler django_celery_beat.schedulers:DatabaseScheduler
    
    EXIT_CODE=$?
    echo "!!! CRITICAL: Celery Beat se ha detenido (Código: $EXIT_CODE)."
    echo "!!! Reiniciando ciclo completo en 10 segundos..."
    
    sleep 10
done
