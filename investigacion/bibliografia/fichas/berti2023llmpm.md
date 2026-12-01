# berti2023llmpm · Abstractions, Scenarios, and Prompt Definitions for Process Mining with LLMs: A Case Study

**Referencia:** Berti, A., Schuster, D. y van der Aalst, W. M. P. (2023). Abstractions, Scenarios, and Prompt Definitions for Process Mining with LLMs: A Case Study. arXiv:2307.02194.
**Tipo:** artículo (preprint)
**Fases del proyecto:** 5, 6, 7

## Resumen
Un registro de eventos completo no cabe en el contexto de un LLM. Los autores proponen resumir en texto los artefactos de minería de procesos (variantes con frecuencia y duración, relaciones del grafo de seguimiento directo, modelos como redes de Petri) e incluirlos en el *prompt*. Definen dos estrategias: respuesta directa y formulación de hipótesis que el LLM traduce a consultas SQL para verificarlas contra los datos reales. Lo implementan en PM4Py y lo prueban con GPT-4 sobre registros públicos.

## Ideas clave para el TFG
- **Límite de contexto:** no se puede pasar un registro entero al LLM; hay que resumirlo en texto (pp. 1–2). Es el mismo problema de las fases 5 y 7 con sesiones largas.
- **Abstracciones textuales** (pp. 4–5): variantes con frecuencia y rendimiento, las relaciones más frecuentes del grafo de seguimiento directo y modelos de proceso en texto. Mencionan también registros centrados en objetos. Ideas reutilizables para pasar sesiones y modelos al LLM.
- **Dos estrategias de *prompt*** (p. 5): respuesta directa, o generar hipótesis y verificarlas con consultas sobre los datos originales. La segunda reduce el riesgo de alucinación, coherente con nuestra exigencia de evidencias.
- **Variabilidad de las respuestas** del LLM ante la misma pregunta (p. 5). A tener en cuenta en la evaluación.
- **Privacidad:** muchas empresas no subirán sus datos a LLMs públicos; proponen LLMs privados (p. 11). Respalda nuestro diseño con modelos locales y anonimización previa.
- **Herramienta:** PM4Py integra estas abstracciones, refuerzo para elegirla en la fase 6.
- **Limitación:** es un caso de estudio preliminar con criterios de aceptación subjetivos (p. 11).

## Páginas o secciones relevantes
- §3 Abstracciones y estrategias de *prompt* (pp. 3–6).
- §5 Caso de estudio (pp. 6–11).
- §6 Conclusiones y privacidad (p. 11).

## Citas breves
- No es posible pasar "a complete database or event log as an input prompt" por límites de tamaño (p. 1, resumen).

## Cómo lo usaríamos
Para diseñar cómo se pasan sesiones, casos y modelos al LLM en las fases 5–7, y para justificar la verificación de lo que dice el LLM contra los datos.
