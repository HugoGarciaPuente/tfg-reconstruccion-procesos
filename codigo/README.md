# Código

Proyecto Python único (código en inglés) con el pipeline, el banco de pruebas y el visor: paquete `snap2bpmn` en `src/`, pruebas en `tests/`.

Estructura del paquete (los módulos sin crear aún van en cursiva):

| Módulo | Fase del concepto |
| --- | --- |
| `ingest/` | Fase 1 · Captura y envío. Lectura de sesiones en el formato de SnapProcess (ADR-004); falta el servicio que vigila la carpeta de SnapProcess (#21) |
| `preparation/` | Fase 2 · Preparación. Línea temporal de eventos (ADR-007): códigos estables, calidad del control, evidencias (captura y tramo de voz), ruido marcado y secretos tapados en los textos. Uso: `uv run python -m snap2bpmn.preparation <sesión> -o timeline.json` |
| `reading/` | Lectores de captura (ADR-010): OCR de Windows, modelo de visión local por Ollama (`vlm-4b`, `vlm-8b`), modelo anclado al OCR, borrado de la marca del clic (`marker`) y reconstrucción de tablas. La fase 3 usa solo `vlm-4b`; los demás quedan para repetir la comparación de #31 |
| `interpretation/` | Fase 3 · Interpretación de las capturas con `vlm-4b` (ADR-009, ADR-011): pantalla, elemento pulsado, campos, tablas, objetos de negocio y lo tecleado. Uso: `uv run python -m snap2bpmn.interpretation <sesión> -o interpretacion.json`. La voz aún no se interpreta |
| `annotation/` | Anotación manual de las sesiones del banco (ADR-014): formato `snap2bpmn-annotation/1`, su validación contra la línea temporal y la referencia, y una página local para anotar. Uso: `uv run python -m snap2bpmn.annotation <sesión>` |
| _`reconstruction/`_ | Fase 4 · Reconstrucción (actividades, casos, variantes, decisiones, fricciones → BPMN) |
| _`strategies/`_ | Combinaciones intercambiables de entrada y modelo |
| `bench/` | Banco de pruebas: casos (`cases`), trazas del reproductor (`traces`), BPMN de referencia (`reference`), evaluación de los lectores (`reading`) y de la fase 3 (`interpretation`). Los casos, las trazas y las evaluaciones actuales usan la referencia del reproductor (simulación); con las sesiones humanas (ADR-013) la referencia saldrá de la anotación manual |
| _`viewer/`_ | Fase 5 · Visor navegable |

Los módulos se crean a medida que se necesitan.

## Uso

Desde `codigo/`, con [uv](https://docs.astral.sh/uv/) instalado:

```powershell
uv sync                 # entorno en .venv con las dependencias, incluidos los grupos dev y spikes
uv run pytest           # pruebas
uv run ruff check       # análisis estático
uv run ruff format      # formato
```

Python 3.14. Grupos de dependencias:

| Grupo | Para qué |
| --- | --- |
| `dev` | `pytest` y `ruff` |
| `spikes` | Herramientas de `spikes/` para grabar y comprobar sesiones: reproductor (`pyautogui`, `pygetwindow`, `pillow`), voz y análisis de audio (`av`, `sounddevice`) |

`spikes/` contiene los experimentos del Sprint 0 (reproductor, comparador, Sandbox). No forma parte del paquete.

`minierp/` es el mini-ERP de los procesos de la simulación (ADR-006): una página estática (`index.html`, `app.js`, `styles.css`) que se abre en Edge sin servidor. Los datos de cada caso van en `minierp/datos.js`, que genera `snap2bpmn.bench.cases` y no se sube a git:

```powershell
uv run python -m snap2bpmn.bench.cases ..\banco\procesos\p1-facturas\datos\v3-incidencia.json <carpeta>
uv run python -m snap2bpmn.bench.traces   # vuelve a generar las trazas de banco/procesos/*/trazas/
```

Evaluaciones del banco (necesitan Ollama con `qwen3-vl:4b-instruct`; las cifras quedan en `resultados.json` de la carpeta de salida):

```powershell
uv run python -m snap2bpmn.bench.reading --reader vlm-4b -o ..\banco\resultados\<fecha>-lectores   # lectores de ADR-010
uv run python -m snap2bpmn.bench.interpretation -o ..\banco\resultados\<fecha>-fase3               # fase 3 completa
```

Las dependencias `winrt-*` son el OCR de Windows: solo las usan los lectores `ocr` y `anchored-*` de la comparación.

`.claude/settings.json` y `../githooks/pre-commit` son los guardarraíles del agente (ADR-012); `tests/test_githooks.py` prueba el hook.
