# ADR-013 · Banco de pruebas con sesiones humanas de voluntarios

**Fecha:** 2026-12-14
**Estado:** aceptada. La decidieron el estudiante y el tutor el 2026-12-13, tras la respuesta de la Comisión al anteproyecto. Sustituye a ADR-001 y, en parte, a ADR-002, ADR-005 y ADR-006.
**Issue:** #41

## Contexto

El primer anteproyecto decía que las sesiones del banco las grababa «un agente que ejecuta guiones». La Comisión Xestora de TFGs del GCED no lo aprobó y pidió aclarar cuatro puntos:

1. cómo será el banco: número aproximado de procesos y sesiones, y si se comparará con sesiones humanas o con algún conjunto público de registros de interfaz;
2. cómo se obtiene la voz en las sesiones que ejecuta un agente;
3. cómo se verifica que la ejecución coincide con el guion;
4. cómo se etiquetan las grabaciones.

El tutor explicó el 2026-12-13 que la Comisión no cuestiona el trabajo y que todo viene de un malentendido: SnapProcess no es un agente, solo graba, y la voz grabada es la del usuario. Propuso un banco de sesiones humanas reales, grabadas por voluntarios siguiendo guiones de procesos reales. Las sesiones las proporcionará el tutor (resumen en `gestion/reuniones/2026-12-13.md`).

Hasta ahora el banco se había construido como una simulación. Un agente preparaba la traza de cada guion y un reproductor determinista la ejecutaba dentro de Windows Sandbox, con voz sintética y un mini-ERP propio (ADR-001, 002, 005 y 006). Hay 4 sesiones válidas de P1, P2 y P4 grabadas así.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Seguir con la simulación (reproductor y voz sintética) | Ya funciona; reproducible y con etiquetas automáticas | Es justo lo que la Comisión no entendió; las sesiones son más limpias que las reales (sin dudas ni errores, voz sintética) |
| **B. Sesiones humanas de voluntarios como banco principal** | Sesiones y voz reales; responde a los cuatro puntos de la Comisión; es lo que propone el tutor | Depende de que lleguen las sesiones; el etiquetado es manual; las sesiones tienen datos personales (voz) |
| C. Conjunto público de registros de interfaz | No hay que grabar | No se encontró ninguno con el formato de SnapProcess ni con voz. Los más cercanos son los de la Universidad de Sevilla (capturas con decisiones, sin voz, generados sintéticamente) [martinezrojas2024] |

## Decisión

**Alternativa B.**

- **Tamaño:** 4 o 5 procesos de oficina basados en procesos reales, con 2 a 4 variantes cada uno, decisiones de negocio y fricciones conocidas, y su diagrama BPMN de referencia. Del orden de 20 a 40 sesiones.
- **Grabación:** voluntarios que siguen paso a paso el guion (o checklist) de cada proceso, graban con SnapProcess y comentan en voz alta lo que hacen. El tutor proporciona las sesiones. No hay agente: SnapProcess solo captura, y la voz es la del propio usuario.
- **Verificación de cada sesión:**
  1. el resultado final del proceso es el esperado;
  2. la grabación está completa en SnapProcess, sin cortes ni fallos de captura;
  3. la sesión cubre la variante planificada.

  Si hubo un error, la sesión se descarta y se repite. Si el usuario se desvió del guion, la desviación se anota como fricción o como variante real.
- **Etiquetado:** manual asistido, con una guía de anotación común, apoyándose en el guion, las capturas, los eventos y la transcripción. Cada sesión lleva su diagrama BPMN de referencia y los intervalos temporales de cada caso, actividad, decisión o variante, fricción y bloque de ruido. Las etiquetas sirven solo como referencia de evaluación (ground truth) del pipeline.
- **Comparación de entradas:** sobre las mismas sesiones, porque todas tienen la voz del usuario. «Solo eventos» y «eventos e imagen» se obtienen quitando entradas.
- **Simulación:** el reproductor, el Sandbox, el mini-ERP y la voz sintética dejan de ser el banco. Si interesa, pueden aparecer en la memoria como una simulación opcional, para mostrar cómo se generarían sesiones etiquetadas de forma automática.

## Consecuencias

- **ADR-001** queda sustituido. **ADR-002** queda sustituido en lo que toca a la voz sintética y al cable de audio. Su punto 2 sigue vigente, porque el desfase de `Audio.Started` también afecta a la voz real. **ADR-005** y **ADR-006** quedan pendientes de revisar cuando se conozcan los procesos de las sesiones del tutor. Las convenciones de modelado de ADR-008 se mantienen para los nuevos diagramas de referencia.
- **Sesiones grabadas hasta ahora:** las 4 sesiones válidas de P1, P2 y P4 y las pruebas del Sandbox siguen en el manifiesto (`origen = agente`). Sirven para desarrollar el pipeline, no para la evaluación final.
- **Evaluaciones de la fase 3 (#29, #31, #36):** usan la referencia del reproductor (`acciones.jsonl` y las trazas). Con sesiones humanas, la referencia sale de la anotación manual. Hay que adaptar esas evaluaciones cuando haya sesiones anotadas.
- **Pendiente:** recibir y verificar las sesiones (#43); los procesos, sus guiones y su diagrama de referencia (#44); la guía, la herramienta y el formato de la anotación (#45, aplazada hasta ver las sesiones reales); y la anotación con el reparto entre desarrollo y evaluación (#46, que sustituye a #32).
- **Datos personales:** las sesiones tienen la voz y la pantalla de los voluntarios. No se publican (`banco/sesiones/` sigue fuera de git), cada voluntario debe dar su consentimiento, y hay que vigilar qué se envía a modelos por API (riesgo R13).
- **Riesgos:** R1, R5, R6 y R9 dejan de aplicar al banco principal. Se abren R13 (datos personales), R14 (las sesiones llegan tarde o son pocas) y R15 (coste y coherencia de la anotación manual).
- La decisión será acertada si la Comisión aprueba el anteproyecto revisado (`Anteproyecto/anteproyecto.md`) y si las sesiones del tutor permiten anotar el banco antes de cerrar los experimentos (31-01-2027).
