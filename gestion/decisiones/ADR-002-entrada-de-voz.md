# ADR-002 · Cómo se graba la voz de las sesiones

**Fecha:** 2026-12-02
**Estado:** sustituida en parte por ADR-013 (2026-12-14). La voz del banco es la del propio usuario, así que el punto 1 (cable de audio) y los puntos 3 a 5 (narración y voz sintéticas) solo valen para la simulación opcional. **El punto 2 sigue vigente**: el desfase de `Audio.Started` también afecta a la voz real.
**Issue:** #13

## Contexto

Una de las entradas que compara el banco de pruebas es «+voz»: el «usuario» narra lo que hace mientras trabaja. SnapProcess graba el micrófono en un único `audio.m4a` y anota en `session.json` la hora de inicio y de fin de la pista (`Audio.Started`, `Audio.Ended`). No transcribe nada. Las sesiones se graban dentro de Windows Sandbox con el reproductor (ADR-001), que con la orden `say` reproduce frases sintetizadas sin detener las acciones.

Pruebas del 2026-12-02 (`banco/resultados/2026-12-02-voz-sandbox/informe.md`):

- **Prueba 0, altavoces → micrófono del portátil:** la voz no llega a la pista. Se queda en silencio digital, en torno a −93 dBFS, y solo hay chasquidos al empezar algunas frases. Lo más probable es que la cancelación de eco de la matriz de micrófonos lo elimine.
- **Prueba 1, cable de audio virtual (VB-CABLE):** 5/5 frases en la pista, con correlación entre 0,84 y 0,98 y relación señal/ruido de 73,9 dB. La captura de eventos no cambia.
- **Desfase en la prueba 1:** cada frase aparece en la pista entre 0,48 y 0,65 s antes de lo que indica `Audio.Started`. Un ajuste lineal da −0,431 s − 4,14 ms por segundo, con residuos de 50 ms como máximo. Es decir, la pista empieza unos 0,43 s tarde y su reloj avanza un 0,4 % más despacio. Hay una sola medición.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Altavoces → micrófono del portátil | No hay que instalar nada | La voz no llega a la pista |
| **B. Cable de audio virtual (VB-CABLE) como micrófono del Sandbox** | Voz limpia y repetible, grabada por SnapProcess como el resto de la sesión | Depende de un controlador de terceros; hay que cambiar el micrófono predeterminado del equipo antes de grabar |
| C. Montar `audio.m4a` después de grabar, a partir de `acciones.jsonl` | Sincronía perfecta; no hay que instalar nada | La pista ya no la graba SnapProcess, así que no se prueba su captura de audio y habría que declararlo |

## Decisión

1. **Camino B.** Las sesiones con voz se graban dentro de Windows Sandbox con el micrófono activado (`crear_wsb.ps1 -Microfono`). En el equipo anfitrión, «CABLE Output (VB-Audio Virtual Cable)» queda como micrófono predeterminado, y el reproductor manda la narración solo a «CABLE Input» (`replay.py --audio-device "CABLE Input"`).
2. **Alineación.** La verdad de referencia de la voz es la hora real en que empieza cada frase, que el reproductor anota en `acciones.jsonl`. No se usa `Audio.Started`. El pipeline no debe dar por buena `Audio.Started` para situar lo que se dice respecto a los pasos. Antes de decidir cómo corregirlo, se medirá el desfase en 3 o 4 sesiones más. Si es constante, bastará con una corrección fija; si no, habrá que alinear por contenido. Además, se comunicará a los tutores, autores de SnapProcess, por si se puede corregir en origen.

## Puntos abiertos

3. **Contenido de la narración:** niveles de información (sin voz, comentario sin información, implícita, explícita) como factor del experimento. Se decide con el diseño de los guiones (#7).
4. **Voz sintética:** voz de Windows o una voz neuronal local (una o varias), tras escuchar una prueba.
5. **Realismo:** un grupo pequeño de sesiones narradas por una persona y/o ruido de fondo controlado, para medir cuánto se aleja la voz sintética de la real.

## Consecuencias

- Grabar con voz requiere VB-CABLE instalado y el micrófono predeterminado cambiado; sin voz, el Sandbox se abre sin micrófono, como hasta ahora. El README del Sandbox lo documenta.
- `audio_check.py` sirve de control de calidad de la voz: todas las frases deben localizarse en la pista.
- La voz sintética sale más limpia que la real, y eso puede inflar el beneficio de «+voz» (punto 5).
- La decisión será acertada si las sesiones con voz pasan el control de calidad y si el desfase de `Audio.Started` queda caracterizado antes de construir la alineación del pipeline.
