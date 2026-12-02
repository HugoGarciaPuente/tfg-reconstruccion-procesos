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
