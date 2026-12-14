# Sprint 1 · 7 dic – 20 dic 2026

**Objetivo (propuesta):** elegir los procesos del banco de pruebas y construir la línea temporal de la fase 2 sobre las sesiones de prueba.

## Planificación

_Propuesta; el estudiante ajusta el alcance y las estimaciones._

| Issue | Estimación (h) |
| --- | --- |
| #7 Lista de procesos candidatos para el banco de pruebas (viene del Sprint 0) | 3 |
| #20 Línea temporal de eventos (fase 2 · Preparación) | 8 |
| #16 Mini-ERP web para los guiones del banco | Por estimar cuando se cierre #7 |

- **Orden:** #7 primero, porque desbloquea #16 y el diseño del banco. #20 no depende de #7 y avanza con las sesiones de prueba que ya hay.
- **Fuera del sprint:** #21 (servicio que vigila la carpeta de SnapProcess) queda en el backlog. El banco procesa sesiones por lotes y no lo necesita todavía.
- **Tutores:** enviarles la propuesta de procesos (#7) y los fallos de SnapProcess detectados en el Sprint 0.

### Entraron durante el sprint

Sin estimación previa; las horas reales irán en `gestion/horas.csv`.

| Issue | Estado |
| --- | --- |
| #27 BPMN de referencia de P1, P2 y P4 | Cerrada (PR #28) |
| #29 Interpretación de las capturas (fase 3) | Cerrada (PR #30) |
| #31 Lectores de captura con recorte | Cerrada (PR #35) |
| #36 Integrar `vlm-4b` en la fase 3 | Cerrada (PR #37) |
| #38 Guardarraíles para el agente | Cerrada (PR #39) |
| #41 Banco de pruebas con sesiones humanas de voluntarios (ADR-013) | Cerrada (PR #42) |
| #45 Guía, herramienta y formato de la anotación (ADR-014), adelantada del Sprint 2 porque no depende de las sesiones | En curso |

Abiertas a raíz de #31 y llevadas al Sprint 2: #32 (sesiones nuevas y reparto desarrollo / evaluación) y #33 (valores tecleados en tablas).

### Cambio de enfoque del banco (2026-12-13)

La Comisión de TFG pidió aclarar el anteproyecto: tamaño del banco, voz, verificación y etiquetado. Con el tutor (`reuniones/2026-12-13.md`) se decidió que el banco principal sean de 20 a 40 sesiones humanas de voluntarios, que proporcionará el tutor, en vez de sesiones del reproductor (ADR-013). El anteproyecto revisado está en `Anteproyecto/anteproyecto.md`. Consecuencias para el plan:

- #32 ya no trata de grabar más sesiones en el Sandbox: el reparto entre desarrollo y evaluación se hará con las sesiones humanas.
- Issues nuevas, en el Sprint 2: #43 (recibir y verificar las sesiones del tutor), #44 (procesos, guiones y BPMN de referencia), #45 (guía, herramienta y formato de la anotación) y #46 (anotar las sesiones y repartir desarrollo / evaluación, en lugar de #32).
- El reproductor, el mini-ERP y la voz sintética quedan como simulación opcional.

## Revisión

_Qué se consiguió, qué se enseñó a los tutores y qué dijeron._

## Retrospectiva

- **Bien:**
- **Mal:**
- **Cambio para el próximo sprint:**
