# Riesgos

Probabilidad e impacto: alta, media o baja. Se revisa al cerrar cada sprint.

| # | Riesgo | Prob. | Impacto | Mitigación | Estado |
| --- | --- | --- | --- | --- | --- |
| R1 | SnapProcess no registra las acciones simuladas por un agente | — | Alto | Prueba de humo (#3, 2026-12-02): los clics simulados se registran (marcados con `InputInjected`), **el teclado simulado no**. Pedir a los tutores que lo registren; si no, teclado USB emulado con un microcontrolador | **Materializado en parte (teclado)** |
| R2 | No hay tiempo para todo antes del 12-02-2027 | Alta | Alto | Prioridad al banco de pruebas y a la evaluación; recortar procesos o modelos comparados, nunca la evaluación; experimentos cerrados el 31-01 | Abierto |
| R3 | Los modelos locales no caben o son lentos en 8 GB de VRAM y 16 GB de RAM | Media | Medio | Modelos cuantizados y de un tipo cada vez; comparar con modelos por API | Abierto |
| R4 | El coste de las APIs supera lo asumible | Media | Medio | Planes gratuitos, caché de respuestas, medir el coste desde el primer experimento | Abierto |
| R5 | Las sesiones del agente no se parecen a las de una persona | Alta | Medio | Introducir las fricciones desde el guion; algunas sesiones grabadas a mano para contrastar | Abierto |
| R6 | No hay voz natural en las sesiones del agente | Alta | Medio | Narración sintética (TTS) por un cable de audio virtual; algunas sesiones narradas a mano | Abierto |
| R7 | Publicar por error datos privados o con derechos de autor | Baja | Alto | `.gitignore` estricto, revisión antes de cada commit, push protection de GitHub | Abierto |
