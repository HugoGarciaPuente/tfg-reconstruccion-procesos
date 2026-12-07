# Código

Proyecto Python único (código en inglés) con el pipeline, el banco de pruebas y el visor: paquete `snap2bpmn` en `src/`, pruebas en `tests/`.

Estructura prevista del paquete:

| Módulo | Fase del concepto |
| --- | --- |
| `ingest/` | Fase 1 · Captura y envío. Ya existe la lectura de sesiones en el formato de SnapProcess (ADR-004); falta el servicio que vigila la carpeta de SnapProcess |
| `preparation/` | Fase 2 · Preparación. Ya existe la línea temporal de eventos (ADR-007): códigos estables, calidad del control, evidencias (captura y tramo de voz), ruido marcado y secretos tapados en los textos. Uso: `uv run python -m snap2bpmn.preparation <sesión> -o timeline.json` |
| `interpretation/` | Fase 3 · Interpretación por tipo de entrada (`events/`, `image/`, `voice/`) |
| `reconstruction/` | Fase 4 · Reconstrucción (actividades, casos, variantes, decisiones, fricciones → BPMN) |
| `strategies/` | Combinaciones intercambiables de entrada y modelo |
| `bench/` | Banco de pruebas. Ya existen los casos (`cases`: une los datos comunes con los de un caso y genera los datos del mini-ERP, el correo y la hoja de Calc) y las trazas del reproductor (`traces`); falta la evaluación |
| `viewer/` | Fase 5 · Visor navegable |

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

`minierp/` es el mini-ERP de los procesos del banco (ADR-006): una página estática (`index.html`, `app.js`, `styles.css`) que se abre en Edge sin servidor. Los datos de cada caso van en `minierp/datos.js`, que genera `snap2bpmn.bench.cases` y no se sube a git:

```powershell
uv run python -m snap2bpmn.bench.cases ..\banco\procesos\p1-facturas\datos\v3-incidencia.json <carpeta>
uv run python -m snap2bpmn.bench.traces   # vuelve a generar las trazas de banco/procesos/*/trazas/
```
