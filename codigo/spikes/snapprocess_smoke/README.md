# Prueba de humo: ¿SnapProcess registra al agente? (#3)

Código desechable para la prueba de humo. El reproductor definitivo del banco de pruebas se escribirá en el paquete de `codigo/` a partir de lo que se aprenda aquí.

| Fichero | Qué hace |
| --- | --- |
| `replay.py` | Ejecuta una traza de acciones con entrada real del sistema (pyautogui, tecla a tecla) y tiempos del modelo KLM con semilla. Guarda la referencia en `acciones.jsonl` |
| `trace_notepad.json` | Traza de prueba: Bloc de notas (clic, escritura, atajos, clic derecho, doble clic, rueda) y Calculadora. Es la de la primera prueba de humo; con la comprobación de texto actual se rechaza por el `*` |
| `trace_sandbox.json` | Traza del formulario de facturas dentro de Windows Sandbox (ventana maximizada; posiciones calibradas a 1920×1080) |
| `common.py` | Protecciones comunes: la ventana objetivo debe estar delante antes de cada acción y el texto solo puede llevar caracteres que pyautogui escribe bien con el teclado español |
| `compare.py` | Cruza `acciones.jsonl` con el `session.json` de SnapProcess y genera un informe en Markdown |
| `act.py` | Ejecutor para un agente LLM: el agente mira (`shot`) y decide; `act.py` hace cada acción con pyautogui y la anota en `acciones.jsonl` |
| `prompt_haiku.md` | Prompt del agente ejecutor (Haiku) para rellenar el formulario de prueba dentro de Windows Sandbox |

El entorno aislado para grabar está en [`../sandbox/`](../sandbox/).

## Cómo se ejecuta

```powershell
# entorno (una vez)
python -m venv codigo/.venv
codigo/.venv/Scripts/python -m pip install pyautogui

# 1. Iniciar la grabación en SnapProcess (sin micrófono)
# 2. Lanzar el reproductor (mover el ratón a una esquina lo aborta)
codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/replay.py codigo/spikes/snapprocess_smoke/trace_notepad.json --out banco/sesiones/<fecha>-humo-klm --pace klm --seed 1
# 3. Detener la grabación y comparar con la sesión de Documentos/SnapProcess/Recuperables/<sesión>
codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/compare.py banco/sesiones/<fecha>-humo-klm/acciones.jsonl <carpeta de la sesión> --report banco/resultados/<fecha>-prueba-humo/informe-klm.md
```

Se ejecuta dos veces: con `--pace klm` (ritmo humano) y con `--pace fast` (sin pausas, para ver si SnapProcess pierde eventos: contador `Dropped`).
