# Prueba de humo: ¿SnapProcess registra las acciones de un agente? (#3)

**Fecha:** 2026-12-02 · **SnapProcess:** 0.6.4 (formato `session.json` versión 4) · **Equipo:** Windows 11, pantalla 1920×1080 al 125 %

## Pregunta

El banco de pruebas se generará con un agente que ejecuta guiones mientras SnapProcess graba. SnapProcess detecta la entrada simulada (campo `InputInjected` en cada paso) y podría descartarla (riesgo R1). Además, su cola de eventos tiene capacidad 16 y un contador `Dropped`.

## Método

- **Reproductor** (`codigo/spikes/snapprocess_smoke/replay.py`): ejecuta una traza con entrada real del sistema (pyautogui → `SendInput`), tecleando carácter a carácter, y guarda lo ejecutado en `acciones.jsonl` como referencia.
- **Traza** ([`trace_notepad.json`](https://github.com/HugoGarciaPuente/tfg-reconstruccion-procesos/blob/1f5c9db/codigo/spikes/snapprocess_smoke/trace_notepad.json); ya no está en el repositorio porque se sustituyó por la traza del Sandbox): Bloc de notas (clic, escribir 28 caracteres, `Ctrl+A`, `Ctrl+C`, clic, doble clic, clic derecho, `Esc`, rueda), Calculadora (clic, escribir 5 caracteres, `Intro`) y vuelta al Bloc de notas (clic, `Ctrl+V`).
- **Dos ritmos:** `klm` (tiempos del Keystroke-Level Model con variación, semilla 1; unos 55 s) y `fast` (sin pausas; unos 10 s).
- **Comparación** (`compare.py`): cruza `acciones.jsonl` con `session.json` por tiempo, tipo de evento, botón y posición. Detalle en [`informe-klm.md`](informe-klm.md) e [`informe-fast.md`](informe-fast.md).
- **Antecedente (2026-12-01):** un agente generalista (Haiku con la herramienta de control del escritorio) hizo dos intentos interrumpidos. Sus clics se registraron con `InputInjected=true`; la herramienta escribe pegando desde el portapapeles y tarda 5–8 s por acción.

## Resultados

| Entrada simulada | Ritmo KLM | Sin pausas |
| --- | --- | --- |
| Clics izquierdo, derecho y doble (7 eventos esperados) | 7/7, `InputInjected=true`, error 0 px | 7/7, `InputInjected=true`, error 0 px |
| Rueda | Registrada, pero con `InputInjected=false` | Igual |
| Escritura (28 y 5 caracteres) | **No registrada** | **No registrada** |
| Atajos (`Ctrl+A`, `Ctrl+C`, `Ctrl+V`) y teclas (`Esc`, `Intro`) | **No registrados** | **No registrados** |
| Eventos perdidos (`Dropped`) | 0 | 0 |
| Retraso de la captura tras el clic (mediana / máx.) | 51 / 199 ms | 59 / 343 ms |

Otros detalles:

- Cada clic simulado trae su captura y el elemento de UI Automation (`Document`, `List`, `ListItem`, `Text`…), igual que los humanos.
- El doble clic se registra como dos `MouseButtonDown`.
- Los clics humanos de la misma grabación (iniciar y detener SnapProcess) salen con `InputInjected=false`.
- En las sesiones humanas del 16-11 sí aparecen `TypingBurst` y `Hotkey`, así que el teclado humano se registra.

## Conclusiones

1. **SnapProcess acepta los clics simulados** (los marca con `InputInjected=true`) **y descarta el teclado simulado**. Con un agente que solo simule entrada no habría ráfagas de escritura ni atajos, y eso empobrece la reconstrucción (actividades de introducción de datos, copiar y pegar entre aplicaciones).
2. **No hay pérdidas por ritmo** en una traza corta, ni siquiera sin pausas. Habrá que vigilar `Dropped` en sesiones largas.
3. **`InputInjected` revela el origen de la sesión** (agente o persona) y además es incoherente (la rueda nunca se marca). El pipeline debe ignorarlo en la fase de preparación para no contaminar la evaluación.
4. **Un agente generalista que maneje el escritorio no sirve como ejecutor** del banco: escribe pegando y su latencia (5–8 s por acción) quedaría grabada como esperas. El reproductor con tiempos controlados sí sirve, a falta de resolver el teclado.

## Opciones para el teclado

| Opción | Cómo | A favor | En contra |
| --- | --- | --- | --- |
| **A. Cambio en SnapProcess** | Que los tutores hagan que el teclado simulado se registre y se marque como ya se hace con los clics | El cambio debería ser pequeño; no hace falta nada más | Depende de los tutores y de cuándo puedan hacerlo |
| **B. Teclado USB emulado** | Un microcontrolador barato (p. ej. Raspberry Pi Pico) que se presenta como teclado USB y teclea lo que le manda el reproductor por el puerto serie | Pulsaciones de hardware reales, indistinguibles de una persona; no depende de nadie | Comprar la placa y programarla (≈1 día) |
| C. Controlador de entrada a nivel de kernel | Instalar un driver que inyecta por debajo de la marca de Windows | Sin hardware | Driver de terceros con permisos de administrador y reinicio: riesgo para el equipo personal. No recomendado |

**Recomendación:** pedir A a los tutores ya y, si no es viable antes del 9-12-2026, pasar a B.

## Segunda ronda: grabar dentro de Windows Sandbox (2026-12-02)

**Hipótesis.** Si SnapProcess graba dentro de Windows Sandbox y el reproductor actúa desde el anfitrión, la entrada llega a la máquina aislada a través del cliente de escritorio remoto, ya sin la marca de entrada inyectada. Entonces el teclado se registraría.

**Método.** Se usó Windows Sandbox sin red ni portapapeles compartido (`codigo/spikes/sandbox/`), con la ventana maximizada. Dentro del Sandbox estaban SnapProcess 0.6.4 y un formulario de registro de facturas en Edge. Se ejecutó la traza `trace_sandbox.json` (17 acciones de entrada: clics, doble clic, clic derecho, desplegable, escritura, `Ctrl+A`/`C`/`V`, `Esc` y rueda) a ritmo KLM con semilla 1. Antes de cada acción, el reproductor comprueba que la ventana del Sandbox está en primer plano. Detalle en [`informe-sandbox.md`](informe-sandbox.md). Las coordenadas grabadas están desplazadas 40 px en vertical: es la barra de título de la ventana del Sandbox, y se compensa con `compare.py --offset 0 40`.

| Entrada simulada | Resultado dentro del Sandbox |
| --- | --- |
| Clics izquierdo, derecho, doble y en el desplegable (10 eventos esperados) | 10/10, error 0 px, con captura y elemento de UI Automation |
| Escritura (5, 6 y 21 caracteres) | **3/3 ráfagas `TypingBurst` registradas** |
| Atajos y teclas (`Ctrl+C`, `Ctrl+V`, `Esc`) | **Registrados** como `Hotkey` |
| `Ctrl+A` | No aparece en la sesión |
| Rueda | 2/2 |
| `InputInjected` | `false` en los 18 pasos |
| Eventos perdidos (`Dropped`) | 0 |

Las ráfagas de escritura miden en SnapProcess entre 0,27 y 0,33 s menos que la escritura real (1,23 frente a 1,50 s; 1,67 frente a 1,96 s; 5,75 frente a 6,08 s). Cuadra con que SnapProcess cuente desde la primera hasta la última pulsación. Hay un paso que no corresponde a la traza: el clic humano para detener la grabación.

**Conclusiones de la segunda ronda.**

1. **El problema del teclado queda resuelto sin depender de terceros.** Dentro del Sandbox se registran la escritura y los atajos simulados, y toda la entrada llega con `InputInjected=false`, igual que la de una persona. Las opciones A y B dejan de ser necesarias para el banco de pruebas, aunque A sigue siendo útil como alternativa.
2. **La sesión ya no delata al agente** por `InputInjected`. Aun así, el pipeline seguirá ignorando ese campo.
3. **`Ctrl+A` no se registra.** Como `Ctrl+C`, `Ctrl+V` y `Esc` sí aparecen y no se perdió ningún evento, lo más probable es que SnapProcess no incluya `Ctrl+A` entre los atajos que reconoce. Hay que confirmarlo con una persona tecleándolo, o preguntar a los tutores. Los guiones no deben depender de ese atajo.
4. **Agente Haiku dentro del Sandbox.** Con un prompt específico ([`prompt_haiku.md`](https://github.com/HugoGarciaPuente/tfg-reconstruccion-procesos/blob/1f5c9db/codigo/spikes/snapprocess_smoke/prompt_haiku.md), ya retirado) y el ejecutor `act.py`, Haiku completó el guion de 16 acciones sin errores, y la captura final muestra la confirmación de la factura. SnapProcess registró lo mismo que con el reproductor: 9/9 clics con error de 0 px, 3/3 ráfagas, `Ctrl+C`, `Ctrl+V` y `Esc`, todo con `InputInjected=false`. Volvió a faltar `Ctrl+A`. Detalle en [`informe-sandbox-haiku.md`](informe-sandbox-haiku.md). Entre el final de una acción y el inicio de la siguiente pasan de 2,7 a 3,9 s cuando Haiku no hace captura, y de 8,8 a 11,9 s cuando la hace. Con el reproductor KLM son de 0 a 3,5 s. Esas esperas quedan en la grabación como tiempo de reflexión del «usuario».
5. **Limitaciones para el banco.** pyautogui no escribe caracteres con tilde (`ó`) y, con el teclado español, escribe mal algunos símbolos (`=`, `*`, `/`). El reproductor ahora los rechaza en lugar de escribirlos mal. Para guiones realistas en castellano hará falta un método de escritura que genere esas pulsaciones (teclas muertas o entrada Unicode), y comprobar qué registra SnapProcess en ese caso.
