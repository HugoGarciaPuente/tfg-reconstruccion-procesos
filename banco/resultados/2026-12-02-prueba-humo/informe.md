# Prueba de humo: ¿SnapProcess registra las acciones de un agente? (#3)

**Fecha:** 2026-12-02 · **SnapProcess:** 0.6.4 (formato `session.json` versión 4) · **Equipo:** Windows 11, pantalla 1920×1080 al 125 %

## Pregunta

El banco de pruebas se generará con un agente que ejecuta guiones mientras SnapProcess graba. SnapProcess detecta la entrada simulada (campo `InputInjected` en cada paso) y podría descartarla (riesgo R1). Además, su cola de eventos tiene capacidad 16 y un contador `Dropped`.

## Método

- **Reproductor** (`codigo/spikes/snapprocess_smoke/replay.py`): ejecuta una traza con entrada real del sistema (pyautogui → `SendInput`), tecleando carácter a carácter, y guarda lo ejecutado en `acciones.jsonl` como referencia.
- **Traza** (`trace_notepad.json`): Bloc de notas (clic, escribir 28 caracteres, `Ctrl+A`, `Ctrl+C`, clic, doble clic, clic derecho, `Esc`, rueda), Calculadora (clic, escribir 5 caracteres, `Intro`) y vuelta al Bloc de notas (clic, `Ctrl+V`).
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
