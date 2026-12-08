# smock2022pubtables · PubTables-1M: Towards comprehensive table extraction from unstructured documents

**Referencia:** Smock, B., Pesala, R. y Abraham, R. (2022). PubTables-1M: Towards comprehensive table extraction from unstructured documents. CVPR 2022. arXiv:2110.00061. Código (Table Transformer): https://github.com/microsoft/table-transformer
**Tipo:** artículo (congreso)
**Fases del proyecto:** 3, evaluación

## Resumen
Presenta PubTables-1M, casi un millón de tablas de artículos científicos con anotación detallada de cabeceras y posiciones. Corrige una fuente de incoherencia de conjuntos previos (la sobresegmentación) con un procedimiento de canonización. Muestra que modelos de detección basados en transformers (Table Transformer) logran muy buenos resultados en las tres tareas de extracción de tablas.

## Ideas clave para el TFG
- **Tres subtareas de la extracción de tablas** (p. 1):
  - detección: dónde está la tabla;
  - reconocimiento de la estructura: filas, columnas y celdas;
  - análisis funcional: claves (cabeceras) y valores.
- **La tabla presentada no muestra su estructura lógica,** y sin ella los datos no se pueden usar después (p. 1).
- **Modelos genéricos de detección bastan** para las tres tareas, sin adaptaciones especiales (p. 1).

## Páginas o secciones relevantes
- §1 Introducción y definición de las subtareas (pp. 1–2).

## Citas breves
- La estructura se reconoce "in terms of rows, columns, and cells" (p. 1).

## Cómo lo usaríamos
Marco para leer y evaluar tablas en #31: separar si se encuentra la tabla, si se reconstruyen bien filas y columnas, y si cada celda tiene el texto correcto con su cabecera. Table Transformer queda como alternativa entrenada si las reglas sobre el OCR no bastan.
