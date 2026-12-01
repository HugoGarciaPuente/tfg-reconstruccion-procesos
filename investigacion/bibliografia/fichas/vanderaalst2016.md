# vanderaalst2016 · Process Mining: Data Science in Action (2.ª ed.)

**Referencia:** Van der Aalst, W. (2016). *Process Mining: Data Science in Action* (2.ª ed.). Springer, Berlín/Heidelberg. ISBN 978-3-662-49850-7. doi:10.1007/978-3-662-49851-4
**Tipo:** libro (manual de referencia de la disciplina)
**Fases del proyecto:** 2, 3, 5, 6, 7, 9, evaluación

**Nota de páginas:** en el texto extraído, página del PDF = página del libro + 15. Las páginas de esta ficha son las del libro.

## Resumen
Manual de referencia de la minería de procesos, escrito por su fundador y considerado "la biblia" del área. Parte del registro de eventos (caso, actividad, marca de tiempo) y recorre la obtención y calidad de los datos, el descubrimiento de procesos (alfa, heurístico, genético, regiones, inductivo), la conformidad, otras perspectivas (organizativa, temporal, decisiones), el soporte operacional, las herramientas y la aplicación a procesos estructurados ("lasaña") y poco estructurados ("espagueti"). Solo se ha leído el índice y las secciones citadas abajo; el resto se consulta por búsqueda en el texto.

## Ideas clave para el TFG
- **GL12 · Privacidad sin perder correlaciones** (p. 153): eliminar los datos sensibles lo antes posible, sin perder correlaciones útiles; el *hashing* es una buena herramienta para ese equilibrio. **Respalda directamente nuestro nivel de anonimización con seudónimos estables** (fase 3).
- **GL10–GL11 · No agregar ni borrar eventos y conservar la procedencia** (p. 153): marcar como no relevante ("borrado lógico") en lugar de borrar. **Respalda marcar el ruido sin borrarlo** (fase 2) y la trazabilidad.
- **Directrices de registro y calidad de datos** (§5.4, pp. 144–153).
- **Aplanar la realidad en registros de eventos** (§5.5, p. 153 y ss.): los modelos convencionales asumen que cada evento pertenece a un único caso, pero los procesos reales no son "planos" (pedidos, líneas, entregas…). Base teórica del enfoque centrado en objetos de las fases 5 y 6.
- **Cuatro criterios de calidad del modelo** (§6.4.3, p. 188): ajuste, simplicidad, precisión y generalización. Validación cruzada con registros de prueba (pp. 187–188).
- **Evaluar algoritmos de descubrimiento con conformidad** (§8.5.2, p. 269). Para nuestra evaluación.
- **Minería de decisiones** (§9.5, p. 294) y árboles de decisión (§4.2, p. 94): cómo explicar las bifurcaciones del proceso. Para la fase 5.
- **Procesos "espagueti"** (cap. 14, p. 411): procesos poco estructurados y muy variables, probablemente el tipo de proceso que observaremos en el trabajo de oficina.
- **Mapas de procesos: abstracción, agregación y personalización** (cap. 15, p. 431). Para el manual y la presentación de resultados (fase 9).

## Páginas o secciones relevantes
- Cap. 5 · Obtención de datos: registros de eventos, XES, calidad, aplanamiento (pp. 125–161).
- Cap. 6–7 · Descubrimiento y criterios de calidad; minería inductiva en §7.5 (pp. 163–240).
- Cap. 8 · Conformidad (pp. 243–273).
- §9.5 · Minería de decisiones (pp. 294–297).
- §3.2.5 · BPMN (p. 68).
- Cap. 14–15 · Procesos espagueti y mapas de procesos (pp. 411–446).

## Citas breves
- "Event data should be as 'raw' as possible." (GL10, p. 153)
- "Hashing can be a powerful tool in the trade-off between privacy and analysis." (GL12, p. 153)

## Cómo lo usaríamos
Como referencia principal del marco teórico de minería de procesos y para justificar varias decisiones: la anonimización con seudónimos (GL12), marcar el ruido sin borrarlo (GL10–11), el problema de los casos (§5.5) y las métricas de evaluación (§6.4.3 y §8.5.2).
