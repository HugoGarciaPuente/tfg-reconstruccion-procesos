# ADR-001 · Cómo se graban las sesiones del banco de pruebas

**Fecha:** 2026-12-02
**Estado:** sustituida por ADR-013 (2026-12-14). El banco principal pasa a ser de sesiones humanas de voluntarios; el reproductor en el Sandbox queda como simulación opcional y sus sesiones, solo para desarrollar.
**Issue:** #4

## Contexto

El banco de pruebas necesita sesiones de SnapProcess etiquetadas: cada una sigue un guion conocido (proceso, variante, decisiones) cuyo BPMN de referencia está hecho a mano. Para comparar tipos de entrada y de modelo (acierto, tiempo y coste), las sesiones deben ser repetibles, tener tiempos creíbles y no delatar que las hizo un agente.

Pruebas del 2026-12-01 y el 2026-12-02 (`banco/resultados/2026-12-02-prueba-humo/informe.md`):

- En el escritorio del equipo, SnapProcess registra los clics simulados (marcados con `InputInjected=true`), pero **no registra el teclado simulado**.
- **Dentro de Windows Sandbox**, con la entrada enviada desde el equipo anfitrión, SnapProcess registra clics, escritura y atajos con `InputInjected=false`: 17 de 18 acciones, todas salvo `Ctrl+A`, con 0 px de error en los clics y `Dropped=0`.
- La herramienta de control del escritorio de un agente generalista (Haiku) escribía pegando y enviaba atajos de forma poco fiable. Además, tardaba de 5 a 8 s por acción.
- Haiku con un ejecutor propio (`act.py`) dentro del Sandbox completó el guion sin errores. Entre acciones dejó de 2,7 a 3,9 s, y de 8,8 a 11,9 s cuando hizo captura. El reproductor con tiempos KLM deja de 0 a 3,5 s.
- UI-TARS Desktop con UI-TARS-1.5-7B en local se probó y funcionó mal.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Agente en directo (Haiku + `act.py`) en cada sesión | No hay que calibrar nada; se adapta a la pantalla | Su latencia queda grabada como pausas; cada ejecución es distinta; coste y supervisión en cada sesión |
| B. Reproductor con trazas calibradas a mano | Reproducible y con tiempos controlados (KLM y semilla) | Calibrar coordenadas a mano no escala a varios procesos con variantes |
| **C. Híbrido: el agente prepara la traza y el reproductor graba** | Reproducible, tiempos controlados y sin coste por sesión; el agente solo actúa al preparar cada guion | Las trazas dependen de la resolución y la disposición fijas del Sandbox |
| D. Modelo local de control del ordenador (UI-TARS) | Gratuito y local | Funcionó mal en la prueba; en 8 GB de VRAM, la primera imagen tardaba de 67 a 87 s |

## Decisión

Se elige la **C**. Claude Code prepara la traza de cada guion: comprueba cada paso dentro del Sandbox con `act.py` y deja la traza en JSON. Las sesiones del banco se graban siempre con `replay.py` dentro de Windows Sandbox, a ritmo KLM y con semilla. Para obtener varias sesiones de la misma variante con tiempos distintos se cambia la semilla.

Condiciones de grabación: Sandbox sin red ni portapapeles compartido, ventana maximizada a 1920×1080, SnapProcess dentro del Sandbox y protección de ventana activa (`--window "Windows Sandbox"`).

Control de calidad de cada sesión: `compare.py --offset 0 40` debe dar todas las acciones registradas (salvo `Ctrl+A`), 0 px de error en los clics y `Dropped=0`. Si no, la sesión se repite. Cada sesión válida va al manifiesto con su `sha256`, y su `acciones.jsonl` es la verdad de referencia.

## Consecuencias

- Los guiones no deben depender de `Ctrl+A`. Queda por confirmar si SnapProcess lo ignora a propósito.
- pyautogui no escribe tildes ni algunos símbolos con el teclado español; ahora el reproductor los rechaza. Antes de grabar guiones en castellano hace falta otro método de escritura, y comprobar qué registra SnapProcess con él.
- El Sandbox no tiene micrófono ni las aplicaciones de la Store. La entrada de voz y las aplicaciones de oficina (#5) se deciden aparte.
- Si cambia la resolución o la disposición de una aplicación, la traza se vuelve a preparar.
- `InputInjected` deja de delatar al agente, pero el pipeline lo seguirá ignorando.
- Se comprobará que la decisión fue acertada si las sesiones del banco pasan el control de calidad sin repeticiones frecuentes.
