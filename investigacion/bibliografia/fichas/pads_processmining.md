# pads_processmining · Process Mining (processmining.org)

**Referencia:** Process and Data Science Group (PADS), RWTH Aachen University. *Process Mining*. https://processmining.org (consultado el 18/11/2026).
**Tipo:** web (portal divulgativo)
**Fases del proyecto:** 2 (formato de eventos), 5–6 (casos y agregación), 7 (automatización), evaluación

**Textos guardados** (`texto/`): `pads_processmining.txt` (portada) y `pads_processmining__<página>.txt` para introduction, overview, process-discovery, conformance, event-data, extract-filter-clean-event-data, rpa, automation y software.

## Resumen
Portal del grupo de Wil van der Aalst (RWTH Aachen), pionero de la disciplina, que presenta la minería de procesos como puente entre la ciencia de procesos y la ciencia de datos. Explica los conceptos básicos (registro de eventos, descubrimiento, conformidad, rendimiento), los formatos estándar (XES, OCEL, CSV), la preparación de datos, la relación con RPA y automatización, y lista herramientas. Es divulgativo y en parte desactualizado (novedades de 2021–2022), útil como introducción; para citar conviene ir a las fuentes primarias que enlaza.

## Ideas clave para el TFG
- **Registro de eventos:** cada evento tiene caso, actividad y marca de tiempo; un caso es una secuencia de eventos (event-data). Es justo lo que entrega la fase 2.
- **OCEL, registros centrados en objetos:** abandona la idea de un único caso por evento; cada evento se relaciona con cualquier número de objetos de distintos tipos (pedidos, clientes, productos…) (event-data). **Respalda directamente nuestra idea de definir los casos por objetos de negocio** (fases 5 y 6) y es candidato a formato exportable de la fase 2.
- **XES:** formato estándar IEEE (2016) para intercambiar registros entre herramientas; CSV como formato intermedio habitual (event-data).
- **Preparación de datos:** los datos pueden venir de *screen scraping*, que es nuestro caso; la extracción debe guiarse por preguntas, el filtrado es iterativo y la limpieza consiste en relacionar eventos con casos (extract-filter-clean-event-data). Encaja con las fases 2 y 5.
- **Descubrimiento:** de los algoritmos descritos, la minería inductiva se considera de los enfoques líderes por flexibilidad, garantías formales y escalabilidad; el grafo de seguimiento directo (DFG) es la representación más simple; BPMN es la más comprensible para negocio (process-discovery). Orienta la elección del formato del modelo en la fase 6.
- **Calidad de un modelo descubierto:** cuatro dimensiones, *fitness*, simplicidad, generalización y precisión (process-discovery). Métricas candidatas para la evaluación.
- **Conformidad:** compara el comportamiento real con el modelo; uno de sus usos es evaluar algoritmos de descubrimiento con datos no vistos (validación cruzada). Técnicas: *token replay* (rápida, heurística) y alineamientos (óptima, más costosa) (conformance). Útil para la evaluación.
- **RPA:** robots que imitan la interacción humana con el ordenador; el ejemplo típico es copiar la misma información entre varios sistemas (rpa), que coincide con el hallazgo "traspaso manual de datos" de la fase 7.
- **Herramientas abiertas:** PM4Py (Python), ProM, bupaR (R), Cortado y RapidProM (software). PM4Py es la candidata para la fase 6.
- **Conjuntos de datos públicos:** registros XES y CSV de las BPI Challenges (event-data). Son registros de sistemas, no de interfaz de usuario, así que solo servirían para probar la fase 6.

## Páginas o secciones relevantes
- process-discovery — algoritmos, representaciones y dimensiones de calidad (fase 6, evaluación).
- event-data — registro de eventos, XES y OCEL (fases 2, 5 y 6).
- conformance — conformidad y evaluación de algoritmos (evaluación).
- extract-filter-clean-event-data — preparación de datos (fases 2 y 5).
- rpa — automatización de tareas repetitivas (fase 7).

## Citas breves
- "The bridge between process science and data science." (portada)
- "Data extraction should be driven by questions rather than the availability of lots of data." (extract-filter-clean-event-data)

## Cómo lo usaríamos
- Para presentar la minería de procesos y sus conceptos en el anteproyecto.
- Para justificar con un estándar (OCEL) el enfoque de casos por objetos de negocio.
- Para elegir técnicas y métricas de las fases 6 y de evaluación.

**Fuentes primarias que conviene añadir:** W. van der Aalst, *Process Mining: Data Science in Action* (Springer, 2016), al que el sitio llama "la biblia" de la minería de procesos; el *Process Mining Handbook* (Springer, 2022, doi:10.1007/978-3-031-08848-3); y la especificación de OCEL.
