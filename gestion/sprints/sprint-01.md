# Sprint 1 · 7 dic – 20 dic 2026

**Objetivo:** elegir los procesos de desarrollo, construir las fases 2 y 3 del pipeline, documentar el cambio a sesiones humanas (ADR-013) y cerrar el sprint con un primer borrador compilable de la memoria (#6).

## Planificación

| Issue | Estimación (h) |
| --- | --- |
| #7 Lista de procesos candidatos para el banco de pruebas (viene del Sprint 0) | 3 |
| #20 Línea temporal de eventos (fase 2 · Preparación) | 8 |
| #16 Mini-ERP web para los guiones del banco | Por estimar cuando se cierre #7 |

- **Orden:** #7 primero, porque desbloquea #16 y el diseño del banco. #20 no depende de #7 y avanza con las sesiones de prueba que ya hay.
- **Fuera del sprint:** #21 (servicio que vigila la carpeta de SnapProcess) queda en el backlog. El banco procesa sesiones por lotes y no lo necesita todavía.
- **Tutores:** enviarles la propuesta de procesos (#7) y los fallos de SnapProcess detectados en el Sprint 0.

### Entraron durante el sprint

Sin estimación previa; las horas reales (aproximadas a partir del historial de commits y PRs) están en `gestion/horas.csv`.

| Issue | Estado |
| --- | --- |
| #27 BPMN de referencia de P1, P2 y P4 | Cerrada (PR #28) |
| #29 Interpretación de las capturas (fase 3) | Cerrada (PR #30) |
| #31 Lectores de captura con recorte | Cerrada (PR #35) |
| #36 Integrar `vlm-4b` en la fase 3 | Cerrada (PR #37) |
| #38 Guardarraíles para el agente | Cerrada (PR #39) |
| #41 Banco de pruebas con sesiones humanas de voluntarios (ADR-013) | Cerrada (PR #42) |
| #6 Adaptar la plantilla de la memoria y primer borrador (traída del Sprint 2 el 15-12) | Cerrada (PR #51) |

Abiertas a raíz de #31 y llevadas al Sprint 2: #32 (sustituida después por #46) y #33 (valores tecleados en tablas).

### Cambio de enfoque del banco (2026-12-13)

La Comisión de TFG pidió aclarar el anteproyecto: tamaño del banco, voz, verificación y etiquetado. Con el tutor (`reuniones/2026-12-13.md`) se decidió que el banco principal sean de 20 a 40 sesiones humanas de voluntarios, que proporcionará el tutor, en vez de sesiones del reproductor (ADR-013). El anteproyecto revisado está en `Anteproyecto/anteproyecto.md`. Consecuencias para el plan:

- #32 ya no trata de grabar más sesiones en el Sandbox: el reparto entre desarrollo y evaluación se hará con las sesiones humanas (#46).
- Issues nuevas: #43 (recibir y verificar las sesiones del tutor), #44 (procesos, guiones y BPMN de referencia), #45 (guía, herramienta y formato de la anotación) y #46 (anotar las sesiones y repartir desarrollo / evaluación).
- El 15-12 se decide avanzar con cautela hasta recibir respuesta de la Comisión y del tutor: se cierra sin fusionar la PR #47 (adelanto de #45), se mueve #45 al Sprint 3 (hasta ver sesiones reales) y se incorpora #6 para cerrar el Sprint 1 con un primer borrador de la memoria y la release `v0.1`.
- El reproductor, el mini-ERP y la voz sintética quedan como simulación opcional.

## Revisión

Cerrado el 2026-12-20. **Release:** `v0.1` (con `memoria_tfg.pdf`, 43 páginas totales).

| Issue | Resultado | Evidencia |
| --- | --- | --- |
| #7 Procesos candidatos | Hecho. 5 candidatos y selección provisional P1, P2 y P4 (ahora para simulación/desarrollo) | PR #23; ADR-005 |
| #16 Mini-ERP web y casos | Hecho. Mini-ERP estático, 12 casos, 3 trazas y 4 sesiones válidas de desarrollo | PR #24; ADR-006; `banco/resultados/2026-12-07-minierp-sandbox/` |
| #20 Línea temporal (fase 2) | Hecho. Formato `snap2bpmn-timeline/1`, calidad de control, ruido y secretos en texto | PR #25, #26; ADR-007; `banco/resultados/2026-12-07-linea-temporal/` |
| #27 BPMN de referencia P1, P2, P4 | Hecho. Diagramas validados con `bpmn-cli` y condiciones evaluables | PR #28; ADR-008 |
| #29 Interpretación de capturas (fase 3) | Hecho. Primeros intérpretes OCR/VLM y deducción de texto tecleado | PR #30; ADR-009; `banco/resultados/2026-12-07-interpretacion/` |
| #31 Lectores de captura con recorte | Hecho. Comparativa de 5 lectores + prueba de borrado de marca; elegido `vlm-4b` | PR #35; ADR-010; `banco/resultados/2026-12-08-lectores/` |
| #36 Integrar `vlm-4b` en fase 3 | Hecho. Formato `snap2bpmn-interpretation/2` con tablas y objetos por forma | PR #37; ADR-011; `banco/resultados/2026-12-08-fase3-vlm4b/` |
| #38 Guardarraíles para el agente | Hecho. Hook `pre-commit`, reglas de permisos y pruebas; ampliado en relevo a Antigravity | PR #39, #40, #48; ADR-012 |
| #41 Sesiones humanas (ADR-013) | Hecho. Nuevo enfoque documentado y anteproyecto revisado | PR #42; ADR-013; `Anteproyecto/anteproyecto.md` |
| #6 Plantilla y borrador de memoria | Hecho. Plantilla FIC adaptada, `referencias.bib` conectado, 7 capítulos + anexo de IA (43 págs. totales) | PR #51; release `v0.1` |
| #45 Guía y herramienta de anotación | Iniciada (PR #47) y revertida por cautela; aplazada al Sprint 3 hasta recibir sesiones reales | PR #47 (cerrada sin fusionar) |

- **Horas:** reconstruidas aproximadamente desde el historial git y PRs en `gestion/horas.csv` (pendientes de ajuste fino por el estudiante).
- **Comisión y tutores:** reunión del 13-12 con el tutor y envío del anteproyecto revisado; a 20-12 sigue pendiente la aprobación de la Comisión y el calendario de guiones/sesiones del tutor.

## Retrospectiva

_El estudiante ajusta o completa estos puntos si lo desea en la PR de cierre._

- **Bien:**
  - Pipeline sólido en fases 1–3, con decisiones basadas en experimentos medidos (`vlm-4b`, lectores, línea temporal) y pruebas automatizadas.
  - Reacción rápida ante la respuesta de la Comisión y la reunión con el tutor (ADR-013 y anteproyecto revisado).
  - Guardarraíles técnicos implantados (`githooks/pre-commit`, reglas y relevo limpio a Antigravity con `AGENTS.md`).
- **Mal:**
  - Entraron seis issues sobre la marcha sin estimación previa.
  - Se adelantó `#45` (PR #47) antes de ver sesiones humanas reales y hubo que revertirla para no precipitarse.
  - La memoria (`#6`) se arrastró desde el Sprint 0 y `horas.csv` estuvo sin rellenar hasta el final del sprint.
- **Cambio para el próximo sprint:**
  - No diseñar formatos ni programar piezas dependientes de los procesos/sesiones reales sin confirmación previa.
  - Priorizar trabajo sin riesgo de retrabajo (memoria, estado del arte, diseño teórico de evaluación) mientras sigan los bloqueos externos.
  - Buscar skills y conectores útiles antes de iniciar cada tarea nueva (regla fija en `AGENTS.md`).
