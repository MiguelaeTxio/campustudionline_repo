# /home/MiguelAeTxio/PROJECTS/CampuStudiOnline/DOCS/MAINS/CAMPUSTUDIONLINE_ANNEX_ROUTER.md
# Enrutador de Anexos — Proyecto CampuStudiOnline

---

## 1. Función

**Modelo de trabajo vigente desde S033 (29/11/2026), decisión de Miguel
Ángel: sesiones por tarea, no por hito.** Ya no hay un hito «EN
PROGRESO»: todos los hitos están abiertos y cada sesión trabaja en una
tarea (y sus tareas relacionadas), que puede caer en uno o varios
hitos, o ser transversal al proyecto (sin hito — ver sección 4). Varias
sesiones pueden estar abiertas a la vez (las antiguas «invasoras»).

Este archivo es ahora:

1. **El índice de hitos** (tabla de abajo): qué anexo corresponde a
   cada hito. `CAMPUSTUDIONLINE_MASTER_DOCUMENT.md` sigue siendo la
   descripción de cada hito.
2. **El puntero a las sesiones abiertas:** las sesiones abiertas son
   las bitácoras de `DOCS/SESSION/BITACORAS/` (una por sesión, ver su
   `README.md`). La carpeta es la «bitácora general»: no hay un
   archivo compartido que editen todas, para que dos sesiones a la
   vez no choquen en git.

Al arrancar, cada sesión clasifica su tarea en el hito que le toca;
cada tarea relacionada que surja, en el suyo (existente o nuevo, ver
sección 5), aunque sea distinto del de la tarea inicial.

---

## 2. Tabla de Enrutamiento

| Hito | Título resumido | Anexo |
|---|---|---|
| H01 | Migración del Sistema de Mensajería y Chat a WSGI | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V01.md` |
| H02 | Optimización para Motores de Búsqueda (SEO) | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V02.md` |
| H03 | Ecosistema de Salas de Chat Globales y Contextuales | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V03.md` |
| H04 | Gestión Avanzada de Cuentas de Usuario | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V04.md` |
| H05 | Mantenimiento y Mejoras Generales | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V05.md` |
| H06 | Sistema de Autoevaluaciones con IA | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V06.md` |
| H07 | Mejoras de Usabilidad y Feedback de Usuario | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V07.md` |
| H08 | Estandarización de Imagen Corporativa en Emails | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V08.md` |
| H10 | Depuración: Sistema de Notificaciones Push | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V10.md` |
| H11 | Estabilización: Generador de Contenido v5 | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V11.md` |
| H12 | Migración a Python 3.9+ y SDK de Google Gen AI | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V12.md` |
| H13 | Final 2: Documentación de Proyecto | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V13.md` |
| H14 | Final 1: Refinamiento y Coherencia del Código | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V14.md` |
| H18 | Re-arquitectura del Generador de Contenido | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V18.md` |
| H19 | Re-arquitectura de los Directorios de Navegación | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V19.md` |
| H20 | Refinamiento del Proceso de Scraping de Datos | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V20.md` |
| H21 | Refactorización del Orquestador de Tareas Asíncronas | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V21.md` |
| H22 | Refactorización de Navegación de Sala de Estudio | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V22.md` |
| H23 | Cumplimiento Normativo y Legal | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V23.md` |
| H24 | Sistema de Ruegos y Preguntas | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V24.md` |
| H25 | Estrategia de Campaña Meta Ads | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V25.md` |
| H26 | Cumplimiento Regla de Oro del Idioma | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V26.md` |
| H27 | Optimización de UX y Onboarding para Evaluaciones | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V27.md` |
| H28 | Implementación de Asistente Contextual 'UniversIA' | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V28.md` |
| H29 | Extensión de UniversIA a la Plataforma | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V29.md` |
| H30 | Estrategia Comercial de Recomendación y Gestión de Afiliados | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V30.md` |
| H31 | Sistema de Agenda Académica Personal (Schedule) | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V31.md` |
| H32 | Sistema de Visitas Guiadas e Integración de Onboarding | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V32.md` |
| H33 | Optimización de Comunicaciones Administrativas | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V33.md` |
| H34 | Optimización de Redes Sociales y Metadatos de Compartición | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V34.md` |
| H35 | Optimización de Infraestructura Redis y Gestión de Tareas | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V35.md` |
| H36 | Implementación de la Sala de Traducción | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V36.md` |
| H37 | Migración a Gemini 3 Flash y Estandarización de SDK | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V37.md` |
| H38 | Adquisición y Licenciamiento de Imágenes para Evaluaciones | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V38.md` |
| H39 | Motor de Refinamiento por IA para Ítems PENDING_AI_ANALYSIS | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V39.md` |
| H40 | Servicio de Clasificaciones de la App miA2F | `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V40.md` |

Todos los anexos viven en `DOCS/MAINS/ATTACHEDS/`. Numeración con
huecos (H09, H15, H16, H17 no existen) heredada del proyecto
original — no se renumera, se respeta tal cual estaba.

---

## 3. Histórico del modelo anterior (hito EN PROGRESO, hasta S032)

Solo como registro: desde S033 no hay hito EN PROGRESO (ver sección 1).
Este sistema binario `EN PROGRESO`/`PAUSADO` fue en sí mismo una
migración, hecha el 2026-07-24, de un sistema de tres estados anterior
(`EN PROGRESO`/`PAUSADO`/`COMPLETADO`, mencionados directamente en el
master document); los hitos ya terminados nunca llevaron ninguna marca
de estado — su propia existencia en la tabla, con anexo cerrado,
bastaba.

**Último hito EN PROGRESO (hasta el cierre de S032):** H06 — Sistema de
Autoevaluaciones con IA → `CAMPUSTUDIONLINE_ATTACHED_MILESTONE_V06.md`.
Reactivado en S028 (2026-07-31): H38 quedó cerrado en S027 con sus
siete puntos verificados en producción, el bloqueo sobre ARCH_HEALTH
desapareció, y Miguel Ángel confirmó explícitamente la reanudación. La
hoja de ruta de reanudación, redactada en S026, llegó sin tocar hasta
S032, cuyo cierre reescribió la hoja de ruta por completo: cambio de
fase explícito (fin de la secuencia de PASOs numerados, entrada en
búsqueda activa de bugs contra producción real) — ver el propio anexo
V06, "HOJA DE RUTA AL REANUDAR H06", para el detalle completo.

H38 quedó sin marca de estado: sus siete puntos de hoja de ruta
cerrados y verificados con datos reales de producción, sin trabajo
pendiente propio del hito.

**Hitos PAUSADO al cierre de S032:**

- H39 — Motor de Refinamiento por IA para Ítems PENDING_AI_ANALYSIS —
  hito nuevo creado en S029 (no heredado de la migración de 2026-07-24).
  El motor en sí ya estaba construido y verificado end-to-end en
  producción (trabajo real hecho como desvío durante una sesión de H06,
  al desbloquear su PASO 4) — el anexo documenta ese trabajo ya hecho y
  dos puntos de hoja de ruta pendientes: verificación E2E con examen
  generado desde cero, y decisión de alcance sobre `ILC-CONTEXT` en los
  cuatro arquetipos que lo usan (ARCH_HEALTH, ARCH_SCI, ARCH_SOC,
  ARCH_TECH).

**Hitos PAUSADO heredados de la migración de sistema de estados
(2026-07-24 — no fueron un desvío de ninguna sesión concreta, sino el
estado real en que estaban marcados en el master document antes de la
migración):**

- H20 — Refinamiento del Proceso de Scraping de Datos
- H24 — Sistema de Ruegos y Preguntas
- H29 — Extensión de UniversIA a la Plataforma
- H31 — Sistema de Agenda Académica Personal (Schedule) — nota
  heredada: funcionalidad técnica completa, pendiente integración
  futura con IA.
- H34 — Optimización de Redes Sociales y Metadatos de Compartición

El resto de hitos de la tabla no llevaban marca de estado porque
estaban terminados — nunca se anotó "COMPLETADO" en ningún sitio del
sistema (ver directriz en sección 6), solo aquí, con carácter
puramente informativo e irrepetible desde S033.

---

## 4. Protocolo de Enrutamiento (desde S033)

1. Miguel Ángel abre la sesión indicando la tarea.
2. El modelo la clasifica en su hito (tabla de la sección 2 y
   descripciones de `CAMPUSTUDIONLINE_MASTER_DOCUMENT.md`) y lee el
   anexo de ese hito. Si la tarea no encaja en ningún hito (trabajo de
   plataforma, infraestructura o protocolo que no pertenece a ningún
   hito concreto), se clasifica como **transversal (protocolo)** o
   **fuera de hitos**, sin forzarla a un anexo que no le corresponde.
3. Cada tarea relacionada que surja durante la sesión se clasifica por
   separado: va al hito que le corresponda, aunque no sea el de la
   tarea inicial, o a uno nuevo (sección 5).
4. Todo queda en la bitácora de la sesión (tarea → hito → commits).
5. Al cierre se añade una entrada de la sesión en el anexo de **cada**
   hito tocado, y la hoja de ruta de cada uno de esos hitos se
   actualiza solo en lo que esa sesión trabajó.

---

## 5. Hito nuevo

Si una tarea no encaja en ningún hito, el modelo lo crea sin cambiar
de sesión:

1. Añadir el hito a la tabla de anexos y su descripción en
   `CAMPUSTUDIONLINE_MASTER_DOCUMENT.md`.
2. Añadirlo a la tabla de la sección 2 de este archivo (número
   correlativo siguiente al último existente, H40).
3. Crear el anexo en `DOCS/MAINS/ATTACHEDS/` con objetivo, contexto
   técnico y hoja de ruta ejecutable de forma autónoma.
4. Un commit `docs:` con los tres archivos, con `git pull --rebase`
   justo antes (otra sesión puede haber creado un hito con el mismo
   número).
5. Anotarlo en la bitácora de la sesión.

---

## 6. Reglas de Obligado Cumplimiento

- **QUEDA TERMINANTEMENTE PROHIBIDO** trabajar sobre un anexo que no
  figure en la tabla de la sección 2.
- **QUEDA TERMINANTEMENTE PROHIBIDO** usar la palabra "COMPLETADO" (o
  cualquier marca de estado de hito, heredada del modelo anterior a
  S033) en este archivo o en cualquier otro del sistema — ver origen
  de esta regla en `ENTERPRISEBOT_MASTER_DOCUMENT.md` §REGLA ABSOLUTA
  de hitos.
- Los commits de cierre de sesión añaden la entrada de esa sesión solo
  en los anexos de los hitos realmente tocados — nunca en todos.
