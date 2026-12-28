# Hito 40 — Servicio de Clasificaciones de la App miA2F

---

## 1. Objetivo del Hito

Alojar en CampuStudiOnline la API de las clasificaciones de los juegos
de miA2F (app Android de Miguel Ángel, repositorio
`MiguelaeTxio/miA2F`, hito H16 de ese proyecto). Decisión de Miguel
Ángel (2026-12-21): no hay sitio en la cuenta de PythonAnywhere para
otra web app, así que va como una app Django más de este proyecto
(`mia2f_ranking`), sin tocar nada del resto.

## 2. Contexto técnico

- App `mia2f_ranking`: modelos `Player` (id de instalación, alias
  único sin distinguir mayúsculas ni tildes, grupo, versión, hash del
  token) y `Score` (mejor puntuación por jugador y juego).
- Rutas bajo `/mia2f/api/`: `register/`, `scores/` (POST JSON, sin
  CSRF) y `ranking/` (GET). Exentas del modo mantenimiento
  (`core/maintenance_middleware.py`).
- Prueba de que la petición viene de miA2F (`credentials.py`): la
  misma clave pública ECDSA P-256 de los QR de acceso de la app. La
  versión TOTAL firma `miA2F-ranking:<player_id>` con su clave privada;
  alumnos y profesorado mandan su QR firmado, que solo se comprueba
  (nunca se guarda ni se registra: el QR de la versión MEDIA lleva la
  clave de Gemini de la Escuela).
- Grupos: `familia` (TOTAL) y `escuela-<fecha de caducidad>` (todos los
  QR del mismo año lectivo). Clasificación por grupo y general.
- Solo se publica el alias (puede haber alumnos menores).
- `overall/`: clasificación conjunta de los juegos que manda la app (los
  de su curso activo): en cada juego 10, 8, 6, 5, 4, 3, 2 y 1 puntos
  por puesto más el nivel alcanzado, sumados (Miguel Ángel: «puntos por
  puesto y suma de niveles, conjuntándolo»).
- Duelos (`duels.py`, modelo `Duel`): búsqueda de rival del mismo
  grupo y curso (60 s), reto directo a un alias, juego al azar entre los
  que los dos tienen abiertos con las unidades del menos avanzado, misma
  semilla para las mismas preguntas, 3 rondas (gana quien llegue a 2),
  abandono a los 2 min sin consultar el estado, y clasificación de
  duelos del grupo. Sin websockets: la app consulta el estado.
- Avisos push (`push.py`): Firebase Cloud Messaging HTTP v1 con la
  cuenta de servicio del proyecto Firebase «miA2F», cuya ruta va en
  `MIA2F_FCM_CREDENTIALS` (`.env`; el archivo vive en
  `/home/MiguelAeTxio/secrets/`, nunca en el repositorio). La app
  manda su identificador a `push-token/`; el servidor avisa de reto
  recibido, duelo en marcha, turno, resultado y abandono, en un hilo
  tras el commit. Sin clave, no se envía nada.
- Recordatorios de racha (`streak.py`, `StreakState`): la app sube sus
  días de racha a `streak/`; la tarea Celery `send_streak_reminders`
  (Beat, a :00 y :30, cola `high_priority`) avisa a las 20:00 y 22:30
  si hoy no hay actividad y a las 9:00 del comodín gastado o la racha
  perdida, en la zona horaria de cada jugador. La respuesta de
  `streak/` dice a la app si deja de avisar ella.
- Admin: «Clasificaciones de miA2F» (jugadores, récords, duelos y
  rachas).

## 3. Hoja de ruta

1. Verificar en producción, tras el despliegue, que
   `GET https://www.campustudionline.com/mia2f/api/ranking/?game=x`
   responde JSON (200) y que la migración `mia2f_ranking.0001` está
   aplicada (Comando S con `showmigrations mia2f_ranking`).
2. Seguir el uso real desde miA2F; cualquier fallo se corrige con
   evidencia.

## 4. Registro de sesiones

### S035 (2026-12-21)

- App `mia2f_ranking` creada, probada en local (sqlite, Django 5.0.7)
  con firmas reales generadas con una clave de prueba: alta TOTAL y
  por QR, QR caducado y QR manipulado rechazados (403), alias repetido
  sin distinguir tildes (409), récords que solo suben, clasificación
  general y por grupo con el puesto propio, y `makemigrations --check`
  sin cambios.

- 2026-12-23: `overall/` (recordman de todos los juegos, por grupo y
  general), probado en local con tres jugadores en dos grupos.
- 2026-12-23: duelos (migración 0002), probados en local.
