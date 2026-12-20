# Catálogo de skills y conectores del TFG

Registro de las skills y conectores seleccionados para este proyecto, incluyendo la revisión selectiva de las herramientas empleadas en otro proyecto anterior del estudiante (revisión del 2026-12-20).

## 1. Revisión de las skills del proyecto anterior (rescate selectivo)

| Skill / conector | Estado en el entorno | Decisión | Motivo y uso en este TFG |
| --- | --- | --- | --- |
| `data-quality-frameworks` | Instalada (`~/.agents/skills/`) | **Rescatar (alto impacto)** | Verificación y contratos de datos de las sesiones humanas (#43), integridad de `banco/sesiones/manifiesto.csv`, validación de esquemas JSON del pipeline (`timeline/1`, `interpretation/2`, futura anotación) y auditoría de cifras experimentales en `banco/resultados/`. |
| `scikit-learn` | Instalada (`~/.agents/skills/`) | **Rescatar (alto impacto)** | Partición honesta entre desarrollo y evaluación (#46: por voluntario o por proceso, evitando fuga de datos), métricas de evaluación y acuerdo entre anotadores, y comparación frente a líneas base simples. |
| `web-design-guidelines` | Instalada (`~/.agents/skills/`) | **Rescatar (Fase 5)** | Revisión de interfaz y UX del visor BPMN navegable (Fase 5) y de cualquier página local de apoyo (p. ej., futura herramienta de anotación en #45). |
| `accessibility` | Instalada (`~/.agents/skills/`) | **Rescatar (Fase 5)** | Cumplimiento WCAG 2.2 (navegación por teclado, gestión del foco, lectores de pantalla, contraste, movimiento reducido) en el visor BPMN navegable. |
| `kpi-dashboard-design` | Instalada (`~/.agents/skills/`) | **Rescatar (Fase 5 y resultados)** | Diseño de la vista resumen del visor (frecuencia de variantes, tiempo perdido en fricciones, del resumen al detalle) evitando contradicciones entre métricas. |
| `dataviz` | No instalada ni disponible en el Marketplace | **Rescatar como criterio** | Pendiente de instalar solo si el estudiante la conserva de su otro entorno. Mientras tanto, se aplican sus principios en las figuras de la memoria y la defensa: paletas verificadas para daltonismo y contraste (papel y pantalla), gráficos con énfasis y tablas de respaldo junto con `ml-best-practices` y `kpi-dashboard-design`. |
| `docker-compose-patterns` y `multi-stage-dockerfile` | Instaladas (`~/.agents/skills/`) | **Condicional** | No hacen falta en el desarrollo local diario (Python con `uv`, Ollama en GPU local y `winrt` en Windows). Se rescatan por si al final se empaqueta el visor o la demo de la defensa en contenedores reproducibles. |
| Conector del INE (MCP) | No aplica | **Descartar** | Específico de estadísticas oficiales de municipios y turismo; no aplica a este TFG. |
| `anthropic-skills:xlsx` | No instalada | **Descartar** | El TFG almacena resultados y seguimiento en JSON/CSV reproducibles desde Python (`banco/resultados/`, `gestion/horas.csv`), no en hojas de cálculo complejas con fórmulas vivas. |
| `anthropic-skills:deep-research` | No instalada | **Descartar (sustituida)** | Cubierta mejor en este TFG por el plugin **Scientific Literature** ya instalado (`literature-search-openalex`, `literature-search-arxiv`, `citation-checker`, `paper-finder`, `paper-processing`) junto con `keenable-web`. |
| `i18n-expert` | No instalada | **Descartar** | La memoria se redacta en castellano (salvo portada/resumen según la plantilla FIC), el código en inglés y el visor no requiere internacionalización multiidioma. |

## 2. Catálogo activo por fase del TFG

| Área / fase | Skills y conectores activos | Cuándo usarlos |
| --- | --- | --- |
| **Memoria, estado del arte y bibliografía** (#6, Cap. 2 y citas) | Plugin `scientific-literature` (`literature-search-openalex`, `literature-search-arxiv`, `paper-finder`, `paper-processing`, `citation-checker`), plugin `deep-review`, `keenable-web` | Buscar y procesar artículos académicos, verificar metadatos y citas antes de redactar, revisar el PDF de la memoria con comentarios al margen y extraer páginas web limpias en Markdown para `investigacion/bibliografia/texto/`. |
| **Banco de pruebas, calidad de datos y evaluación** (#43, #46, experimentos) | `data-quality-frameworks`, `scikit-learn`, `ml-best-practices` (+ criterios de `dataviz` para figuras) | Validar sesiones e integridad del manifiesto, diseñar particiones sin fuga de datos, calcular métricas y acuerdo, auditar resultados y diseñar gráficas claras y accesibles. |
| **Pipeline Python y modelos BPMN 2.0** (fases 1–4, #44) | `bpmn` (local en `.agents/skills/bpmn/`), `python-testing-patterns`, plugin `context7` (`context7-mcp`), `gemini-api-dev` | Validar y maquetar BPMN 2.0 con `bpmn-cli`; estructurar pruebas con `pytest` y fixtures; consultar documentación actualizada (`pm4py`, `bpmn-js`, Ollama, Python 3.14); usar Gemini por API solo si entra en la comparativa y respetando R13. |
| **Visor navegable** (Fase 5) | `modern-web-guidance` (obligatoria antes de tocar HTML/CSS/JS), `web-design-guidelines`, `accessibility`, `kpi-dashboard-design`, `a11y-debugging`, `chrome-devtools` | Construir y auditar la interfaz web interactiva del diagrama BPMN con foco accesible, contraste, buenas prácticas modernas y métricas coherentes. |
| **Privacidad, seguridad y empaquetado opcional** | `security-and-hardening`, `security-audit`; `docker-compose-patterns` y `multi-stage-dockerfile` (condicionales) | Proteger los datos personales de los voluntarios (R13) y revisar la seguridad del visor; empaquetar solo si se decide containerizar la demo. |
| **Diagramas y defensa** (`diagramas/`, `defensa/`) | `drawio-skill` (`~/.agents/skills/`), `gslides` | Crear o actualizar los diagramas `.drawio` de arquitectura/flujo y preparar la presentación de defensa. |

## 3. Norma de uso

1. Antes de empezar cualquier tarea o fase nueva, leer el `SKILL.md` de las skills aplicables de la tabla anterior.
2. Si aparece una necesidad no cubierta, buscar en el Marketplace plugins, skills o conectores antes de improvisar (`AGENTS.md`).
3. Actualizar este documento cuando se incorpore, sustituya o descarte una skill o un conector relevante.
