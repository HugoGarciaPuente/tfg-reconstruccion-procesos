# wornow2024wonderbread · WONDERBREAD: A Benchmark for Evaluating Multimodal Foundation Models on Business Process Management Tasks

**Referencia:** Wornow, M., Narayan, A., Viggiano, B., et al., Shah, N. H. y Ré, C. (2024). WONDERBREAD: A Benchmark for Evaluating Multimodal Foundation Models on Business Process Management Tasks. arXiv:2406.13264. Datos y código: https://github.com/HazyResearch/wonderbread
**Tipo:** artículo (preprint, Stanford)
**Fases del proyecto:** 4, 7, 9, evaluación

## Resumen
La investigación con modelos multimodales en BPM se ha centrado casi solo en la automatización de extremo a extremo, aunque documentar el flujo de trabajo ocupa el 60 % de un proyecto típico de mejora de procesos. WONDERBREAD es un benchmark con 2.928 demostraciones grabadas de 598 flujos web (cada una con intención, grabación de pantalla, traza de acciones y guía escrita o SOP) y seis tareas: documentación, transferencia de conocimiento y mejora. Evalúan GPT-4, Claude 3 y Gemini Pro.

## Ideas clave para el TFG
- **Las cuatro etapas de un proyecto BPM** (p. 1): documentación, transferencia de conocimiento, mejora y automatización. Encajan con nuestras fases 5–6 (documentar), 9 (transferir con el manual) y 7 (mejorar).
- **Los modelos multimodales ya documentan bien:** a partir de grabaciones generan guías con F1 de 0,82 y recuerdan el 88 % de los pasos (pp. 1 y 3). Respalda la viabilidad del manual de la fase 9.
- **Pero fallan en lo fino:** comprobar si una demostración siguió exactamente unos pasos (F1 máx. 0,27) y ordenar demostraciones por calidad o eficiencia (p. 3). Señala dónde no fiarse del modelo: justifica la revisión humana (fase 8) y la cautela en los hallazgos (fase 7).
- **Evaluación:** combinan métricas automáticas (F1, precisión) con evaluadores basados en LLM que correlacionan con humanos (ρ > 0,8) (p. 3). Modelo para evaluar el manual y las descripciones.
- **Contexto:** la minería de procesos automática es rápida pero menos precisa que las entrevistas; hay un "hueco semántico" entre la comprensión de la máquina y la humana (p. 3). Es el hueco que intenta cubrir nuestra propuesta.
- **Diferencia con nuestro caso:** son flujos web cortos y controlados, sin voz; nuestras sesiones son de escritorio, más largas y mezcladas.

## Páginas o secciones relevantes
- §1 Introducción y contribuciones (pp. 1–3).
- §2 Antecedentes: minería de procesos y modelos multimodales (pp. 3–4).
- Tareas, evaluación y resultados (cuerpo principal); apéndices con ejemplos de datos.

## Citas breves
- Documentar el flujo "takes 60% of the time of the typical process optimization project" (p. 1, resumen).

## Cómo lo usaríamos
Como respaldo de usar modelos multimodales para documentar procesos (fase 9) y como referencia de métricas y evaluadores con LLM para la evaluación. También como argumento para la revisión humana, por sus fallos en tareas finas.
