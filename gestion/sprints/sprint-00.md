# Sprint 0 · 30 nov – 6 dic 2026

**Objetivo:** dejar listo el entorno de trabajo y comprobar que el plan de datos es viable (SnapProcess registra las acciones de un agente).

## Planificación

| Issue | Estimación (h) |
| --- | --- |
| #2 Montar el repositorio, el Project y la CI | 4 |
| #3 Prueba de humo: ¿SnapProcess registra las acciones de un agente? | 4 |
| #4 Decisión: tipo de agente (ADR-001) | 2 |
| #5 Decisión: aplicaciones de oficina para los guiones | 2 |
| #6 Adaptar la plantilla de la memoria | 3 |
| #7 Lista de procesos candidatos para el banco de pruebas | 3 |

Añadidas durante el sprint: #13 (entrada de voz, surgida de la prueba de humo) y #18 (proyecto Python e ingesta, adelantada del Sprint 1).

## Revisión

Cerrado el 2026-12-04. **Objetivo cumplido:** SnapProcess registra las acciones de un agente si se graba dentro de Windows Sandbox.

| Issue | Resultado | Evidencia |
| --- | --- | --- |
| #2 Repositorio, Project y CI | Hecho. Después se simplificó: sin GitHub Actions ni Dependabot (#9) y licencia MIT (#10) | PR #1, #8, #9, #10 |
| #3 Prueba de humo | Hecho. Fuera del Sandbox, el teclado simulado no se registra; dentro, sí (17/18 acciones, 0 px de error, `Dropped=0`) | PR #12; `banco/resultados/2026-12-02-prueba-humo/` |
| #4 Tipo de agente | Hecho. El agente prepara la traza y un reproductor con tiempos KLM la graba en el Sandbox | ADR-001 |
| #13 Entrada de voz | Hecho. Con VB-CABLE como micrófono del Sandbox, 5/5 frases limpias; la pista empieza ~0,43 s después de `Audio.Started` | PR #14; ADR-002; `banco/resultados/2026-12-02-voz-sandbox/` |
| #5 Aplicaciones de oficina | Hecho. LibreOffice Calc y Thunderbird preinstalados (Sandbox listo en 38 s); prueba limitada correo → formulario → hoja registrada entera. El núcleo de cada proceso será un mini-ERP web (#16) | PR #15, #17; ADR-003; `banco/resultados/2026-12-04-aplicaciones-sandbox/` |
| #18 Proyecto Python e ingesta | Hecho. Paquete `snap2bpmn` con uv, ruff y pytest; la fase 1 lee `session.json` tal cual (42 pruebas en verde con las 11 sesiones grabadas) | PR #19; ADR-004 |
| #7 Procesos candidatos | No empezada; pasa al Sprint 1 | — |
| #6 Plantilla de la memoria | No empezada; pasa al Sprint 2 | — |

- **Horas:** las reales se registran a posteriori en `horas.csv`.
- **Tutores:** no se les ha enseñado nada todavía. Queda pendiente avisarles de los fallos de SnapProcess detectados: control registrado de otro momento, `Ctrl+A` sin registrar y desfase de `Audio.Started`.

## Retrospectiva

_Borrador a partir de la bitácora; lo revisa y completa el estudiante._

- **Bien:**
  - Las pruebas cortas antes de decidir: cada decisión de diseño (ADR-001 a ADR-004) sale de una prueba medida.
  - El Sandbox resolvió el riesgo principal (R1) en el segundo día.
  - Se adelantó trabajo del Sprint 1 (#18).
- **Mal:**
  - #5, estimada en 2 h, se convirtió en tres rondas de pruebas en el Sandbox (instalación lenta, DLL que faltaban, memoria insuficiente).
  - #6 y #7 se quedaron sin empezar: el sprint se fue a la parte técnica.
  - Hubo que corregir una cifra del ADR-004 antes de fusionar (número de sesiones).
- **Cambio para el próximo sprint:**
  - Estimar las pruebas con el Sandbox con margen, o partirlas en issues más pequeñas.
  - Empezar por #7, que desbloquea el mini-ERP (#16) y el diseño del banco.
  - Contrastar cada cifra de la documentación con `banco/resultados/` o con las sesiones antes de abrir la PR.
