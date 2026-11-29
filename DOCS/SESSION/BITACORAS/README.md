# Bitácoras de sesión — CampuStudiOnline

Modelo de trabajo vigente desde S033 (29/11/2026), decisión de Miguel
Ángel: **cada sesión se orienta a una tarea** (y a sus tareas
relacionadas), no a un hito. Puede haber **varias sesiones abiertas a
la vez** (las antiguas «invasoras»).

Esta carpeta es la **bitácora general**: hay un archivo por cada sesión
abierta y nada más. La propia carpeta dice qué sesiones hay abiertas;
no existe un archivo común que editen todas, para que dos sesiones a la
vez no choquen en git.

## Para qué sirve

- Si la conversación se compacta o se comparte y se pierde el PAH, la
  bitácora tiene todo lo necesario para seguir y para cerrar: PAH,
  tareas, hitos, commits y decisiones.
- Al arrancar, una sesión lista esta carpeta para saber qué número de
  sesión y qué centena de SWAP le tocan.
- Al cerrar, cada sesión **borra su propia bitácora** en el commit de
  cierre (queda en el historial de git y en el mensaje de ese commit).

Tocar solo esta carpeta **no despliega** (`deploy.yml`,
`paths-ignore`).

## Nombre del archivo

`S{N}.md` — p. ej. `S033.md`.

## Número de sesión y centena de SWAP

- **Número de sesión:** el siguiente al mayor de (a) las bitácoras de
  esta carpeta y (b) la última sesión registrada en los anexos (en
  este proyecto, las entradas `RESULTADO DE S…`/`COMPLETADAS EN S…` de
  `DOCS/MAINS/ATTACHEDS/`).
- **Centena de SWAP:** la primera libre entre las bitácoras abiertas:
  1 (`CampuStudiOnline_001`…`099`), 2 (`101`…`199`), 3 (`201`…`299`)…
  Los archivos de SWAP de la sesión usan solo su centena.

## Formato

```markdown
# Bitácora S{N} — CampuStudiOnline

| Campo | Valor |
|---|---|
| Sesión | S{N} |
| Centena SWAP | {c} (CampuStudiOnline_{c}01…{c}99) |
| Abierta | AAAA-MM-DD HH:MM |
| Última actualización | AAAA-MM-DD HH:MM |
| Commit de arranque | {hash} |
| Tarea inicial | … |
| Hito de la tarea inicial | H{xx} — {anexo} (o «transversal (protocolo)» / «fuera de hitos» si no aplica) |

## PAH (Momento 1)
{caja de texto tal cual se entregó: prefijo --- título --- descripción}

## Tareas
| # | Tarea | Hito | Estado | Commits |
|---|---|---|---|---|
| 1 | … | H{xx} | hecha / en curso / pendiente | abc1234, … |

## Registro
- AAAA-MM-DD HH:MM — qué se hizo, qué se decidió (con palabras de
  Miguel Ángel si es una decisión suya), qué queda.

## Pendiente para el cierre
- Anexos a actualizar: V{xx}, V{yy}…
- Lo que haya que comprobar antes de cerrar.
```

## Reglas

- Se crea en el arranque y se actualiza tras cada bloque de trabajo
  (commit propio `docs(bitácora):`, con `git pull --rebase` antes del
  push).
- Una bitácora sin tocar en más de 2 días es sospechosa de sesión
  abandonada: la sesión que arranque lo avisa a Miguel Ángel, que
  decide si se cierra.
- Nunca datos personales (DNI, nombres de alumnos con datos sensibles,
  contraseñas): la bitácora va al repositorio.
