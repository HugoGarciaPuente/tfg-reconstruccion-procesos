# Código

Proyecto Python único (código en inglés) con el pipeline, el banco de pruebas y el visor. Pendiente de crear en el Sprint 0–1.

Estructura prevista del paquete:

| Módulo | Fase del concepto |
| --- | --- |
| `ingest/` | Fase 1 · Captura y envío (servicio que vigila la carpeta de SnapProcess) |
| `preparation/` | Fase 2 · Preparación (línea temporal única, ruido, secretos) |
| `interpretation/` | Fase 3 · Interpretación por tipo de entrada (`events/`, `image/`, `voice/`) |
| `reconstruction/` | Fase 4 · Reconstrucción (actividades, casos, variantes, decisiones, fricciones → BPMN) |
| `strategies/` | Combinaciones intercambiables de entrada y modelo |
| `bench/` | Ejecutor de guiones y evaluación |
| `viewer/` | Fase 5 · Visor navegable |

Herramientas: `uv`, `ruff`, `pytest`.
