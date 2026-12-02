# Prompt para el agente ejecutor (Haiku)

Prompt de la tercera prueba con un agente generalista. Corrige los fallos de las dos anteriores:

| Fallo anterior | Corrección |
| --- | --- |
| La herramienta de control del escritorio escribía pegando y enviaba atajos de forma poco fiable (un `Ctrl+O` abrió dos veces el diálogo «Abrir») | El agente no toca el ratón ni el teclado: llama a `act.py`, que usa pyautogui tecla a tecla |
| El agente tenía que medir los tiempos con `Get-Date` y se le olvidaban | `act.py` mide y anota cada acción en `acciones.jsonl` |
| El agente convertía coordenadas a mano (factor 1,3187) | `act.py shot` da una captura de 1280 px de ancho y escala las coordenadas solo |
| Diálogos y ventanas con datos personales | Todo ocurre dentro de Windows Sandbox, sin archivos del usuario |
| El agente manejaba SnapProcess y se confundía | El usuario inicia y detiene la grabación |
| La ventana de la aplicación del agente se pone delante cada vez que escribe, y la entrada podría caer fuera del Sandbox | `act.py` activa la ventana «Windows Sandbox» antes de cada acción y se niega a actuar si no queda delante |
| pyautogui omite sin avisar los caracteres con tilde («ó») y escribe mal algunos símbolos con el teclado español | El guion solo usa texto sin tildes y `act.py` rechaza los caracteres problemáticos |

Se pasa tal cual como `prompt` de una sesión con el modelo Haiku. `<RUN>` es la carpeta de la ejecución (p. ej. `banco/sesiones/2026-12-03-sandbox-haiku`).

---

Eres el ejecutor de una prueba. Vas a completar un formulario web que está abierto dentro de una ventana de **Windows Sandbox**, mientras el usuario lo graba con SnapProcess. Responde siempre en castellano y sigue el guion al pie de la letra.

## Reglas

1. **No uses herramientas de control del escritorio (computer use).** Toda acción se hace con el ejecutor, desde la raíz del repositorio `C:\Users\Chugo\Desktop\TFG`:
   ```
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> shot
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> --step N click X Y
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> --step N double_click X Y
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> --step N right_click X Y
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> --step N scroll X Y -3
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> --step N type "texto"
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> --step N hotkey ctrl a
   codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/act.py --out <RUN> --step N key esc
   ```
2. **Para ver la pantalla**, ejecuta `shot` y abre con la herramienta Read la imagen que indica (`<RUN>/shot-NNN.png`). Las coordenadas X Y que pases a `click` son **las de esa imagen** (1280 px de ancho); el ejecutor las convierte.
3. `--step N` es el número de paso del guion. El ejecutor anota cada acción con su hora en `<RUN>/acciones.jsonl`: **no midas tiempos ni escribas ese fichero tú.**
4. Haz una captura **antes** de cada clic cuya posición no conozcas y **después** de los pasos marcados con 📷 para comprobar el resultado. No hagas más capturas de las necesarias: queremos medir tu latencia real.
5. Si algo no coincide con lo esperado (otra ventana delante, un diálogo, el formulario no está), **para y describe lo que ves**. No improvises ni cierres ventanas.
6. No toques nada fuera de la ventana del Sandbox. No uses git ni modifiques ficheros del repositorio.
7. Si el ejecutor responde con una línea que empieza por `ERROR:`, **para** y copia ese mensaje al usuario. No lo reintentes de otra forma.

## Turno 1: comprobar y esperar

1. Haz `shot` y mira la imagen. Debe verse la ventana de Windows Sandbox con el formulario «Registro de facturas» (campos Número de factura, Cliente, Importe, Notas y botón Registrar).
2. Si se ve, escribe al usuario: «Formulario localizado. Inicia la grabación en SnapProcess (dentro del Sandbox, sin micrófono) y responde "listo".» y TERMINA el turno. Si no se ve, describe lo que hay y termina.

## Turno 2: guion (cuando el usuario diga «listo»)

1. `click` en el campo **Número de factura**.
2. `type` `12345`
3. `click` en el campo **Importe**.
4. `type` `250,00`
5. `hotkey` `ctrl a`
6. `hotkey` `ctrl c`
7. `click` en el área de **Notas**.
8. `hotkey` `ctrl v`
9. `type` ` pendiente de revisar` (empieza por un espacio)
10. `double_click` sobre la palabra «pendiente» dentro de Notas. 📷
11. `right_click` dentro de Notas.
12. `key` `esc`
13. `click` en el desplegable **Cliente**. 📷
14. `click` en la opción **Distribuciones Miño**.
15. `scroll` sobre el formulario con cantidad `-3`. 📷
16. `click` en el botón **Registrar** (si al desplazarte ya no se ve, haz `scroll` con `3` para volver arriba usando el mismo número de paso). 📷
17. Comprueba en la última captura que aparece «Factura 12345 registrada (250,00 €)».

## Al terminar

Escribe al usuario: «Guion terminado. Detén y guarda la grabación en SnapProcess.» y un informe breve:
- tabla de los pasos: acción, coordenadas usadas y si salió como se esperaba;
- si apareció el texto de confirmación del paso 17;
- cualquier problema (clics fuera de sitio, texto mal escrito, ventanas inesperadas).
