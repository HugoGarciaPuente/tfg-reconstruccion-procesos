# Reproductor y control de calidad de las grabaciones (#3, #4)

Código provisional. El reproductor definitivo del banco de pruebas se escribirá en el paquete de `codigo/` a partir de lo que se aprenda aquí. El protocolo de grabación está decidido en [ADR-001](../../../gestion/decisiones/ADR-001-ejecutor-de-guiones.md): el agente prepara la traza de cada guion y el reproductor graba la sesión dentro de Windows Sandbox.

| Fichero | Qué hace |
| --- | --- |
| `replay.py` | Ejecuta una traza con entrada real del sistema (pyautogui, tecla a tecla) y tiempos del modelo KLM con semilla. Guarda la referencia en `acciones.jsonl` |
| `act.py` | Herramienta para preparar trazas paso a paso: `shot` hace una captura y cada orden prueba una acción, que queda anotada en `acciones.jsonl` |
| `compare.py` | Cruza `acciones.jsonl` con el `session.json` de SnapProcess y genera un informe en Markdown |
| `common.py` | Protecciones comunes: la ventana objetivo debe estar delante antes de cada acción, y el texto solo puede llevar caracteres que pyautogui escribe bien con el teclado español |
| `trace_sandbox.json` | Traza del formulario de facturas dentro de Windows Sandbox (ventana maximizada; posiciones calibradas a 1920×1080) |
| `trace_sandbox_voz.json` | La misma traza con cinco frases de narración (orden `say`) |
| `trace_apps.json` | Proceso corto entre aplicaciones: abrir el correo de la factura en Thunderbird, registrarla en el formulario de Edge y anotarla en Calc (Sandbox con `-Aplicaciones`) |
| `voice.py` | Sintetiza las frases con una voz de Windows y las reproduce sin detener las acciones (#13) |
| `audio_check.py` | Busca cada frase en el `audio.m4a` de SnapProcess y mide su desfase respecto a `Audio.Started` (usa PyAV) |

El entorno aislado está en [`../sandbox/`](../sandbox/).

## Cómo se graba una sesión

```powershell
# entorno (una vez)
cd codigo && uv sync && cd ..   # crea codigo/.venv con las dependencias de los spikes (grupo «spikes»)

# 1. Abrir el Sandbox (ver ../sandbox/README.md), maximizarlo e iniciar la grabación en SnapProcess dentro
# 2. Lanzar el reproductor (mover el ratón a una esquina lo aborta)
codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/replay.py codigo/spikes/snapprocess_smoke/trace_sandbox.json --out banco/sesiones/<sesión> --pace klm --seed 1 --window "Windows Sandbox"
# 3. Detener y guardar la grabación; mover el ZIP de banco/sesiones/sandbox/SnapProcess/ a banco/sesiones/<sesión>/grabacion.zip
#    y borrar la copia de recuperación (banco/sesiones/sandbox/SnapProcess/Recuperables/)
# 4. Control de calidad
codigo/.venv/Scripts/python codigo/spikes/snapprocess_smoke/compare.py banco/sesiones/<sesión>/acciones.jsonl banco/sesiones/<sesión>/grabacion.zip --offset 0 40 --report banco/resultados/<fecha>-<prueba>/informe.md
```

La sesión vale si todas las acciones aparecen registradas (salvo `Ctrl+A`, que SnapProcess no registra), el error de los clics es de 0 px y `Dropped` es 0.
