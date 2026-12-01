# Índice de bibliografía

Una línea por fuente. La clave coincide con la de `referencias.bib`, con el nombre de la ficha (`fichas/<clave>.md`), del texto (`texto/<clave>.txt`) y del PDF (`pdf/<clave>.pdf`).

**Cómo añadir fuentes:** deja los PDF en `pendientes/` y las páginas web en `pendientes/enlaces.md` (una URL por línea), y pide "procesa las fuentes nuevas". De cada web se guarda una copia del texto en `texto/<clave>.txt` con la fecha de consulta, porque las páginas cambian. Las fuentes encontradas pero aún no procesadas están en `candidatas.md`.

| Clave | Fuente | Tipo | Fases | En una línea |
| --- | --- | --- | --- | --- |
| pads_processmining | PADS, RWTH Aachen. *Process Mining* (web, portada + 9 subpáginas, consultada 18/11/2026) | web | 2, 5, 6, 7, evaluación | Conceptos básicos, OCEL (respalda casos por objetos), métricas de calidad de modelos, PM4Py |
| martinezrojas2024 | Martínez-Rojas et al. (2024). A screenshot-based task mining framework… *Information Systems* 121 | artículo | 4, 5, 7, evaluación | Trabajo más cercano: capturas por evento para explicar decisiones en registros de interfaz |
| vanderaalst2011manifiesto | Van der Aalst et al., IEEE TFPM (2012). *Manifiesto sobre Minería de Procesos* | artículo | 2, 5, 6, 9, evaluación | Principios (trazabilidad, calidad de datos) y desafíos (datos centrados en objetos, benchmarks) |
| vanderaalst2016 | Van der Aalst (2016). *Process Mining: Data Science in Action*, 2.ª ed. | libro | 2, 3, 5, 6, 7, 9, evaluación | Manual de referencia; justifica seudónimos (GL12), no borrar eventos y criterios de calidad |
| dumas2022rpm | Dumas, La Rosa, Leno, Polyvyanyy y Maggi (2022). Robotic Process Mining. *Process Mining Handbook*, LNBIP 448 | capítulo | 1, 2, 5, 7 | Marco de task mining y RPM: registros de interfaz sin caso, segmentación, automatizabilidad |
| leno2020segment | Leno et al. (2020). Identifying Candidate Routines for RPA From Unsegmented UI Logs. ICPM 2020 | artículo | 2, 5, evaluación | Segmentar una grabación continua en rutinas; normalizar por contexto; métricas de segmentación |
| vanzelst2021abstraction | Van Zelst, Mannhardt, de Leoni y Koschmider (2021). Event abstraction in process mining. *Granular Computing* 6(3) | artículo | 5 | Revisión y taxonomía para pasar de eventos de bajo nivel a actividades |
| berti2023llmpm | Berti, Schuster y van der Aalst (2023). Abstractions, Scenarios, and Prompt Definitions for Process Mining with LLMs | artículo | 5, 6, 7 | Resumir registros y modelos en texto para el LLM; verificar hipótesis contra los datos |
| wornow2024wonderbread | Wornow et al. (2024). WONDERBREAD: benchmark de modelos multimodales en tareas BPM | artículo | 4, 7, 9, evaluación | Los modelos multimodales documentan bien flujos grabados pero fallan en validación fina |
