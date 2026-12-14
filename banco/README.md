# Banco de pruebas

Sesiones etiquetadas sobre las que se comparan las estrategias de reconstrucción.

**Enfoque actual (ADR-013, 2026-12-14):** el banco principal son de 20 a 40 sesiones humanas reales de 4 o 5 procesos de oficina basados en procesos reales. Las graban voluntarios que siguen el guion de cada proceso y comentan en voz alta lo que hacen, y las proporciona el tutor. Cada sesión se verifica (resultado final, grabación completa, variante cubierta) y se anota a mano con su diagrama de referencia y los intervalos de cada caso, actividad, decisión o variante, fricción y bloque de ruido.

**Todavía no han llegado sesiones humanas.** Lo que hay en el banco es la **simulación** anterior (ADR-001, 002 y 006): P1, P2 y P4 en un mini-ERP propio, grabados por un reproductor determinista dentro de Windows Sandbox. Esas sesiones (`origen = agente` en el manifiesto) sirven para desarrollar el pipeline, no para la evaluación final.

| Carpeta | Contenido | ¿Se publica? |
| --- | --- | --- |
| `procesos/erp-base.json` | Simulación: datos comunes del mini-ERP (ADR-006) | Sí |
| `procesos/<proceso>/` | Simulación: `proceso.json`, `datos/` (un caso por variante, con su resultado esperado), `trazas/` (acciones del reproductor) y el BPMN de referencia (`referencia.bpmn`, `.json` y `.png`, ADR-008). Los procesos de las sesiones humanas tendrán aquí su guion y su BPMN de referencia | Sí |
| `sesiones/` | Grabaciones de SnapProcess (capturas, audio) | No: solo `manifiesto.csv` |
| `resultados/AAAA-MM-DD-<estrategia>/` | Configuración de la ejecución, versiones de modelos y prompts, métricas, tiempo y coste | Sí |
| `analisis/` | Notebooks de análisis de los resultados | Sí |

`sesiones/manifiesto.csv` relaciona cada sesión con su proceso, variante y datos, e incluye un hash para comprobar que la sesión local no ha cambiado.

**Pendiente de decidir** (ADR-013): los procesos y guiones de las sesiones del tutor, la guía de anotación, la herramienta y el formato de la anotación, y dónde se guardan las anotaciones.
