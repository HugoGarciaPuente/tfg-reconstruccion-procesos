# Entrada de voz dentro de Windows Sandbox (#13)

**Fecha:** 2026-12-02 · **SnapProcess:** 0.6.4 · **Sesión:** `2026-12-02-sandbox-voz` (grabación `20261202-142906`)

## Qué graba SnapProcess

SnapProcess graba el micrófono en un único `audio.m4a` (AAC; en esta sesión, 44,1 kHz y mono). En `session.json` anota la hora de inicio y de fin de la pista (`Audio.Started`, `Audio.Ended`) y no transcribe nada. Para alinear lo que se dice con los pasos hay que contar el tiempo desde `Audio.Started`; transcribir es tarea del pipeline.

## Prueba 0: altavoces → micrófono del portátil

**Método.** El micrófono del Sandbox se activó (`crear_wsb.ps1 -Microfono`); el Sandbox recibe el micrófono del equipo anfitrión. El reproductor ejecutó la traza del formulario con cinco frases (`trace_sandbox_voz.json`). Las frases se sintetizaron con la voz de Windows «Microsoft Helena Desktop» y sonaron por los altavoces del portátil, con el volumen en torno al 70 %, sin detener las acciones. `audio_check.py` busca cada frase en la pista correlacionando envolventes de energía de 10 ms ([`audio-prueba0.md`](audio-prueba0.md)).

**Resultados.**

| Medida | Valor |
| --- | --- |
| Acciones de la traza registradas | Igual que sin voz: todas salvo `Ctrl+A`, 0 px de error, `InputInjected=false` ([`acciones-prueba0.md`](acciones-prueba0.md)) |
| Nivel de la pista | Casi silencio digital: ruido de fondo en torno a −93 dBFS y pico de 0,0015 sobre 1 |
| Frases localizadas | Ninguna: las correlaciones son de 0,20 a 0,30, con desfases sin coherencia (de −5,5 a +1,2 s) |
| Restos de señal | Tres chasquidos de 30 a 70 ms que superan −80 dBFS, en 19,47, 30,92 y 55,66 s. Coinciden con el comienzo de las frases 1, 3 y 5, que se esperaban en 19,92, 31,60 y 56,37 s |
| Duración | La pista dura 80,50 s y `Audio.Ended − Audio.Started` da 83,91 s: faltan 3,41 s |

**Interpretación.**

1. **El camino del micrófono al Sandbox y a SnapProcess funciona**: los chasquidos aparecen cuando empieza a sonar cada frase.
2. **La voz no llega a la pista.** El ruido de fondo es demasiado bajo para un micrófono abierto en una habitación, y solo sobreviven fragmentos de unos 50 ms al empezar algunas frases. Encaja con el procesado del micrófono del portátil, la matriz de micrófonos Intel Smart Sound: su cancelación de eco elimina lo que suena por los propios altavoces, y su supresión de ruido deja el resto en silencio. Es una hipótesis: no se ha comprobado desactivando ese procesado.
3. **Los chasquidos aparecen entre 0,45 y 0,71 s antes de lo esperado.** Eso sugiere que la pista empieza a grabar algo después de `Audio.Started`. Junto con los 3,41 s que faltan, hay que medirlo con una señal limpia antes de fiarse de `Audio.Started` para alinear la voz con los pasos.

**Conclusión.** El camino A (altavoces → micrófono) no sirve con este portátil. Para el banco hace falta una entrada de audio limpia: un cable de audio virtual (camino B) que el Sandbox reciba como micrófono.

## Prueba 1: cable de audio virtual (VB-CABLE)

**Método.** Se instaló VB-CABLE en el equipo anfitrión y «CABLE Output» quedó como micrófono predeterminado; el Sandbox lo recibe como su micrófono. El reproductor manda las frases solo a «CABLE Input» (`replay.py --audio-device "CABLE Input"`, con `sounddevice` y conversión de frecuencia de WASAPI), así que no suenan por los altavoces. Antes de grabar se comprobó el cable en el propio anfitrión: la frase llegó entera (pico 0,77 sobre 1) con 30 ms de retardo. La traza y las frases son las mismas que en la prueba 0. Sesión: `2026-12-02-sandbox-voz-cable`, grabación `20261202-160619`.

**Resultados** ([`audio-cable.md`](audio-cable.md), [`acciones-cable.md`](acciones-cable.md)):

| Medida | Valor |
| --- | --- |
| Acciones de la traza | Todas registradas salvo `Ctrl+A`, 0 px de error, `InputInjected=false`, `Dropped=0`. La voz no afecta a la captura de eventos |
| Frases localizadas | **5/5**, correlación entre 0,84 y 0,98 |
| Relación señal/ruido | 73,9 dB (pista limpia) |
| Desfase de cada frase (pista frente a lo esperado desde `Audio.Started`) | −0,48, −0,51, −0,55, −0,65 y −0,61 s |
| Duración | Pista de 79,95 s frente a 80,88 s de `Audio.Ended − Audio.Started` (faltan 0,93 s) |

Un ajuste lineal del desfase da **−0,431 s − 4,14 ms por segundo de grabación**, con residuos de 50 ms como máximo. Ese modelo predice una pista de 80,11 s, cerca de los 79,95 s reales. Interpretación: la pista empieza a grabar unos 0,43 s después de `Audio.Started`, y el reloj del audio avanza un 0,4 % más despacio que el del sistema. Las dos cosas explican los 0,93 s que faltan.

**Conclusiones.**

1. **El camino B funciona.** SnapProcess graba dentro del Sandbox una voz limpia, completa y repetible, y la captura de eventos no cambia.
2. **`Audio.Started` no basta para alinear la voz con los pasos.** Sin corregir, el error es de 0,5 a 0,65 s, y crece con la duración de la sesión. El banco puede guardar la hora real de cada frase (`acciones.jsonl`) como verdad de referencia. Para el pipeline, hay que estudiar si basta con corregir el desfase o si conviene alinear por contenido. Con una sola sesión no se puede afirmar que los valores (0,43 s; 0,4 %) sean constantes: hay que medirlos en más sesiones.
3. **Validez.** La voz sintética es más limpia que la de una persona (73,9 dB de relación señal/ruido, sin titubeos). Sigue pendiente comparar con un grupo pequeño de sesiones narradas por una persona.
