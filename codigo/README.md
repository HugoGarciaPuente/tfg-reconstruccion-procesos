# Código

Proyecto Python único (código en inglés) con el pipeline, el banco de pruebas y el visor: paquete `snap2bpmn` en `src/`, pruebas en `tests/`.

Estructura prevista del paquete:

| Módulo | Fase del concepto |
| --- | --- |
| `ingest/` | Fase 1 · Captura y envío. Ya existe la lectura de sesiones en el formato de SnapProcess (ADR-004); falta el servicio que vigila la carpeta de SnapProcess |
| `preparation/` | Fase 2 · Preparación (línea temporal única, ruido, secretos) |
| `interpretation/` | Fase 3 · Interpretación por tipo de entrada (`events/`, `image/`, `voice/`) |
| `reconstruction/` | Fase 4 · Reconstrucción (actividades, casos, variantes, decisiones, fricciones → BPMN) |
| `strategies/` | Combinaciones intercambiables de entrada y modelo |
| `bench/` | Ejecutor de guiones y evaluación |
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
