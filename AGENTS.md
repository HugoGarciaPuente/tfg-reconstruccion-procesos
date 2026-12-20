# AGENTS.md

Instrucciones para el agente principal que trabaja en este repositorio (Antigravity / Gemini 4 Neon). Es el TFG de Carlos Hugo García Puente (GCED, UDC). El agente es el principal modificador del proyecto, pero el autor es el estudiante: todas las decisiones de diseño, la interpretación de resultados y las conclusiones son suyas.

## El proyecto en breve

Pipeline de IA: sesiones de SnapProcess (eventos + capturas + voz opcional) → BPMN 2.0 navegable con variantes, decisiones de negocio y fricciones, cada elemento enlazado a sus evidencias. La aportación principal es el **banco de pruebas**: de 20 a 40 sesiones humanas reales de 4 o 5 procesos de oficina, grabadas con SnapProcess por voluntarios que siguen un guion y comentan en voz alta lo que hacen (las proporciona el tutor), verificadas y anotadas a mano. Sobre ellas se comparan tipos de entrada y de modelo (acierto, tiempo, coste). Detalle en `investigacion/concepto-general.md` y ADR-013.

**Cambio de enfoque (2026-12-13):** ya **no** hay agente que ejecute guiones. El reproductor en Windows Sandbox, el mini-ERP y la voz sintética (ADR-001, 002 y 006) son una simulación opcional, y sus sesiones (`origen = agente` en el manifiesto) sirven solo para desarrollar. El alcance es el del anteproyecto revisado (`Anteproyecto/anteproyecto.md`, pendiente de aprobación por la Comisión). Las sesiones humanas contienen datos personales (voz y pantalla de los voluntarios): nunca a git, y no enviarlas a modelos por API sin que el estudiante lo autorice (riesgo R13).

**Fechas:** cierre de experimentos el 31-01-2027; entrega el 12-02-2027; defensas del 24 al 26-02-2027.

## Al retomar el trabajo

1. Leer la entrada más reciente de `gestion/bitacora.md` (qué se hizo, qué sigue, bloqueos, ramas y PR abiertas) y el sprint en curso (`gestion/sprints/`).
2. Comprobar la rama actual y las PR abiertas (`git status`, `gh pr list`). Lo que está en una PR sin fusionar no está en `main`. Si una tarea nueva depende de una PR abierta, preguntar al estudiante desde qué rama partir.
3. Revisar las issues abiertas (`gh issue list`) y el tablero del Project «TFG». Las decisiones pendientes están en los ADR con estado «propuesta» o con algún punto abierto.
4. Consultar cifras en `banco/resultados/`, riesgos en `gestion/riesgos.md` y decisiones en `gestion/decisiones/`.
5. **Skills y conectores antes de actuar:** antes de empezar cualquier tarea o fase nueva, revisar `gestion/skills.md`, las skills ya instaladas y buscar en el Marketplace plugins, skills o conectores que faciliten el trabajo (proponiendo al estudiante los que aporten valor real antes de improvisar).

## Glosario

Sesión, actividad, objeto de negocio, caso, variante, decisión de negocio, fricción: usar siempre estos términos con el significado de `investigacion/concepto-general.md`.

## Idiomas

- Memoria, documentación, issues, PR y mensajes de commit: **castellano**.
- Código, identificadores, nombres de módulos y comentarios en el código: **inglés**.

## Reglas que no se rompen

1. **El repositorio es público.** Nunca añadir a git ni leer/exponer: `gestion/privado/`, `herramientas/` (SnapProcess), sesiones grabadas (`banco/sesiones/`, salvo el manifiesto y su README), PDF o texto completo de artículos (`investigacion/bibliografia/pdf|texto/`), claves (`.env`, `~/.ssh`, `~/.git-credentials`, `~/.config/gh`), ni datos personales. Antes de cada commit, revisar `git status`; ante la duda, preguntar.
2. **Nada directo a `main`.** Una rama por tarea/issue y una pull request; el estudiante la revisa y la fusiona (squash). Nunca fusionar PR, hacer push a `main` ni push forzado.
3. **Registrar el uso de IA** en `gestion/uso-ia.md` (normativa UDC, Anexo II): qué se hizo con IA, en qué partes y qué revisó o decidió el estudiante.
4. **No inventar datos ni resultados.** Las cifras de la memoria salen de `banco/resultados/`. Las afirmaciones sobre la literatura salen de las fichas o del texto de las fuentes, con su página.
5. **No precipitar decisiones ni trabajo dependiente.** Antes de implementar algo que dependa de los procesos reales, los guiones o las sesiones del tutor, confirmar el alcance con el estudiante.
6. **Buscar skills y conectores como norma.** Antes de iniciar cualquier trabajo técnico, de documentación o de investigación, comprobar `gestion/skills.md` y si existen skills o conectores disponibles que mejoren la calidad o reduzcan errores.
7. Al terminar una sesión de trabajo, proponer la entrada de `gestion/bitacora.md` y la línea de `gestion/horas.csv`.

## Convenciones de git

- Ramas: `feat/<issue>-<desc>`, `exp/…`, `memoria/…`, `fix/…`, `docs/…`, `chore/…`.
- Commits y títulos de PR: Conventional Commits con descripción en castellano, p. ej. `feat(banco): añade el guion del proceso de facturas`. Ámbitos: `pipeline`, `banco`, `visor`, `memoria`, `gestion`, `investigacion`.
- La PR enlaza su issue con `Closes #N` cuando la completa (si solo avanza, mencionarla sin cerrar).
- Releases a mano: `v0.N` al cerrar el sprint N y `v1.0` en la entrega, con el PDF de la memoria compilado en local (`gh release create v0.N memoria.pdf --generate-notes`).
- Guardarraíles (ADR-012):
  - `githooks/pre-commit` rechaza los ficheros y patrones de la regla 1. Nunca saltarse los hooks (`--no-verify`, `-n`) ni tocar `core.hooksPath`.
  - `.claude/settings.json` recoge las prohibiciones equivalentes para Claude Code. Aunque Antigravity no lee ese fichero, el agente cumple exactamente las mismas restricciones (no fusionar PR, no hacer push a `main` ni forzado, no tocar reglas del repo ni leer credenciales o `gestion/privado/`).
  - `.claude/settings.json` y `githooks/` solo los modifica el estudiante, nunca el agente.
- GitHub se mantiene simple a propósito: sin GitHub Actions ni Dependabot. Antes de abrir una PR que toque la memoria, compilarla en local y comprobar el límite de páginas y las referencias.

## Organización (Scrum adaptado, sin ceremonias innecesarias)

- Backlog: issues de GitHub con una etiqueta de tipo (`historia`, `tarea`, `experimento`, `decisión`, `memoria`).
- Tablero: Project «TFG» (número 2, propietario `HugoGarciaPuente`) con tres estados: `Por hacer`, `En curso`, `Hecho`.
- Sprints de dos semanas: milestone + `gestion/sprints/sprint-NN.md` (objetivo, estimaciones, revisión, retrospectiva).
- Decisiones de diseño: un ADR en `gestion/decisiones/` (plantilla `ADR-000-plantilla.md`).
- La daily se sustituye por la bitácora.

## Bibliografía

- Única fuente de verdad: `investigacion/bibliografia/referencias.bib`. Cada clave tiene ficha (`fichas/<clave>.md`) y, en local, PDF y texto (`pdf/`, `texto/`, ignorados por git).
- Para citar en Markdown: `[clave]` o `[clave, p. X]`. En LaTeX: `\cite{clave}`.
- Para añadir fuentes: seguir `investigacion/bibliografia/indice.md` («procesa las fuentes nuevas»).

## Skills y conectores de referencia

El inventario completo, la revisión del proyecto anterior y el mapa por fase están en `gestion/skills.md`. Disparadores clave antes de actuar:

- **Memoria y bibliografía (#6, Cap. 2):** plugin `scientific-literature` y `keenable-web`.
- **Banco, calidad de datos y evaluación (#43, #46):** `data-quality-frameworks`, `scikit-learn`, `ml-best-practices` (y criterios de `dataviz`).
- **Pipeline y BPMN (fases 1–4, #44):** `bpmn`, `python-testing-patterns`, plugin `context7` (`gemini-api-dev` solo si aplica, respetando R13).
- **Visor (Fase 5):** `modern-web-guidance`, `web-design-guidelines`, `accessibility`, `kpi-dashboard-design`, `a11y-debugging`, `chrome-devtools`.
- **Seguridad, diagramas y defensa:** `security-and-hardening`, `security-audit`, `drawio-skill`, `gslides`.

## Comandos

- Memoria: `cd memoria && latexmk -xelatex memoria_tfg.tex` (límite: 80 páginas).
- Al clonar: `git config core.hooksPath githooks` (activa el hook de commit).
- Código (desde `codigo/`): `uv sync`, `uv run pytest`, `uv run ruff check` y `uv run ruff format`. Paquete `snap2bpmn` en `codigo/src/`.
- GitHub (`gh`): autenticado en el equipo para consultar y gestionar issues, PR y el tablero del Project «TFG» (necesita ejecutarse fuera del sandbox por acceso a red y a su configuración).

## Contexto del entorno

Windows 11, PowerShell 5.1 / Git Bash, MiKTeX, Docker, `gh` autenticado. Portátil con RTX 5050 (8 GB VRAM) y 16 GB de RAM: los modelos locales deben caber en eso. Presupuesto para APIs: preferiblemente gratis.
