# ADR-004 · Formato de los datos en cada fase del pipeline

**Fecha:** 2026-12-04
**Estado:** aceptada
**Issue:** #18

## Contexto

SnapProcess deja cada sesión en una carpeta o en un zip con estos ficheros:

- `session.json` (versión 4), que contiene los metadatos y la lista de pasos;
- `clicks.jsonl` y `events.csv`, con la misma información en otros formatos;
- `report.html`;
- las capturas en `screenshots/`;
- `audio.m4a`, si se grabó voz. En ese caso, `session.json` tiene un bloque `Audio` con el fichero y la hora de inicio y fin de la pista.

Las 11 sesiones completas grabadas hasta el 2026-12-04 son todas de la versión 4 y tienen los mismos 26 campos por paso (el manifiesto tiene 12; la que falta es una prueba interrumpida sin `session.json`).

El formato tiene rarezas que afectan a las fases siguientes:

- El campo `Button` lleva texto en el idioma del sistema (`"Izquierdo"`, `"Rueda abajo"`, `"Actividad de teclado"`) o, en los atajos, la tecla (`"Ctrl+C"`).
- La pista de audio no empieza en `Audio.Started` (ADR-002).
- El control registrado puede faltar o ser de otro momento (ADR-003).

El concepto y el anteproyecto dividen el pipeline en fases:

1. Captura y envío.
2. Preparación: una línea temporal única, con formato propio e independiente de la versión del cliente, con evidencias y con el ruido marcado.
3. Interpretación de cada tipo de entrada: eventos, imagen y voz.
4. Reconstrucción.
5. Visor.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Formato propio desde la ingesta | Todo el pipeline trabaja con un único formato | Se decide el formato antes de conocer lo que necesitan las fases siguientes |
| **B. `session.json` tal cual en la fase 1; línea temporal propia desde la fase 2** | Respeta la arquitectura del anteproyecto; la ingesta es sencilla y fiel al cliente; el formato propio se diseña cuando se construye la fase que lo usa | Las rarezas de SnapProcess hay que resolverlas en la fase 2 |
| C. `session.json` en todo el pipeline | No hay que diseñar ningún formato | Todas las fases dependen de la versión del cliente y de sus rarezas |

## Decisión

**Alternativa B**, siguiendo la arquitectura del anteproyecto:

1. **Fase 1 (ingesta):**
   - lee la sesión tal como la escribe SnapProcess (`session.json`, versión 4), sin cambiar nombres ni valores;
   - comprueba que la sesión está cerrada y que la versión es conocida;
   - da acceso a las evidencias (capturas y audio), venga la sesión en carpeta o en zip.
2. **Fase 2 (preparación):** convierte la sesión en una línea temporal de eventos con formato propio. Aquí se resuelven las rarezas del cliente: códigos estables en lugar de textos traducidos, desfase del audio y calidad del control. El formato se decidirá al construir esta fase.
3. **Fase 3 (interpretación):** enriquece cada evento de la línea temporal con lo que aporta la imagen y la voz. Cada tipo de entrada se puede activar o desactivar.

## Consecuencias

- La ingesta es una capa fina y fácil de probar.
- Si SnapProcess cambia de versión, la ingesta rechaza la sesión hasta que se revise. El cambio se adapta en la fase 2.
- El formato de la línea temporal queda pendiente; será otro ADR o una ampliación de este cuando se construya la fase 2.
- La decisión será acertada si las fases 3 y 4 no necesitan leer `session.json` directamente.
