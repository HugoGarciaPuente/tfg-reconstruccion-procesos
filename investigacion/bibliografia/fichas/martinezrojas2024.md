# martinezrojas2024 · A screenshot-based task mining framework for disclosing the drivers behind variable human actions

**Referencia:** Martínez-Rojas, A., Jiménez-Ramírez, A., Enríquez, J. G. y Reijers, H. A. (2024). A screenshot-based task mining framework for disclosing the drivers behind variable human actions. *Information Systems*, 121, 102340. doi:10.1016/j.is.2023.102340 (acceso abierto, CC BY-NC-ND).
**Tipo:** artículo de revista
**Fases del proyecto:** 4 (capturas), 5 (decisiones), 7 (automatización/RPA), evaluación

## Resumen
En *task mining* se graba la interacción del usuario (clics, teclas) en un registro de interfaz (*UI log*) y se descubre el modelo del proceso. Cuando el modelo tiene variantes, es difícil saber qué decide que el usuario siga una u otra, porque esa información suele estar en la pantalla y no en el registro. Los autores (Universidad de Sevilla y Utrecht) proponen usar la captura de cada evento: detectan y clasifican los elementos de la interfaz, extraen características, entrenan un árbol de decisión (CHAID) por cada punto de decisión y señalan en la captura los elementos que explican la decisión. Lo evalúan con capturas reales: con más de 100 eventos acierta en la mayoría de configuraciones.

## Ideas clave para el TFG
- **Es el trabajo más cercano a nuestro proyecto:** registro de interfaz con una captura por evento, descubrimiento del proceso y explicación de decisiones a partir de lo que se ve (pp. 1–2).
- **Decisiones ocultas en la pantalla:** las condiciones que gobiernan una decisión a menudo solo son visibles en pantalla y no dejan rastro en el registro (p. 2). Respalda usar las capturas para detectar decisiones (fases 4 y 5).
- **Cuándo usar capturas:** en entornos virtualizados (Citrix, TeamViewer) no hay acceso a la API de Windows ni al DOM, y las capturas son la fuente preferida (p. 3). SnapProcess detecta sesiones remotas (TSplus, RDP).
- **Proceso del marco** (p. 4, fig. 5): monitorizar → extraer características de la interfaz → descubrir el proceso → aprender un árbol por punto de decisión → señalar en la captura los elementos que explican la decisión.
- **Su registro tiene tres partes:** el proceso (caso, actividad), la aplicación (nombre, captura) y la acción del usuario (clic, tecla) (p. 2). Es equivalente a lo que entrega SnapProcess.
- **Decisiones explicables:** usan árboles de decisión porque se pueden leer, y advierten que una precisión alta indica correlación, no causalidad (p. 7).
- **Limitaciones:** el rendimiento cae con muchos elementos en pantalla y con procesos largos, el método es sensible al ruido, depende de la calidad de la detección de elementos, y los registros de la evaluación son sintéticos (pp. 13 y 15).
- **Trabajos relacionados citados:** Agostinelli et al. y Leno et al. (ciclo completo de RPA), Rozinat y Van der Aalst (árboles de decisión en minería de procesos) (p. 15). Candidatos a añadir.

## Páginas o secciones relevantes
- §1–2 Introducción y antecedentes: *task mining*, registros de interfaz, análisis de interfaces (pp. 1–4).
- §3 Marco: elementos de la interfaz, extractores de características, conjunto de datos por punto de decisión, árbol y explicación visual (pp. 4–8).
- §4 Evaluación: diseño, métricas (precisión, F1) y amenazas a la validez (pp. 8–13). Modelo para nuestra evaluación.

## Citas breves
- "A major part of the human decision-making remains hidden." (p. 1, resumen)

## Cómo lo usaríamos
- Como trabajo relacionado principal en el anteproyecto: mismo tipo de datos (capturas por evento) y mismo problema (decisiones).
- **Diferencia con nuestra propuesta:** ellos explican decisiones con aprendizaje automático sobre características visuales; nosotros combinamos capturas, voz, datos de interfaz y un LLM, además de reconstruir casos y procesos. Su evaluación sirve de referencia para la nuestra.
