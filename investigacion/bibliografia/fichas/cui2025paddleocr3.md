# cui2025paddleocr3 · PaddleOCR 3.0 Technical Report

**Referencia:** Cui, C., Sun, T., Lin, M., et al. y Ma, Y. (2025). PaddleOCR 3.0 Technical Report. arXiv:2507.05595. https://github.com/PaddlePaddle/PaddleOCR
**Tipo:** informe técnico (Baidu)
**Fases del proyecto:** 3

## Resumen
Presenta PaddleOCR 3.0, un conjunto de código abierto (Apache) para OCR y análisis de documentos, con tres soluciones:
- PP-OCRv5, para reconocer texto en varios idiomas;
- PP-StructureV3, para analizar documentos (maquetación, tablas, fórmulas);
- PP-ChatOCRv4, para extraer información clave.

Con menos de 100 millones de parámetros, compiten con modelos de visión de miles de millones.

## Ideas clave para el TFG
- **Modelos pequeños frente a VLM:** con menos de 100 M de parámetros, compiten en acierto y eficiencia con VLM de miles de millones (p. 1).
- **Métrica 1 − distancia de edición:** comparan con 1 − distancia de edición normalizada, mayor es mejor (p. 1, fig. 1).
- **Tablas como sistema de varios modelos:** PP-TableMagic clasifica la orientación y el tipo de marco de la tabla, detecta las celdas y reconoce la estructura en HTML (p. 10).
- **El OCR va antes que el análisis:** en PP-StructureV3, el OCR (PP-OCRv5) y la maquetación preceden al reconocimiento de tablas (p. 9, fig. 8).

## Páginas o secciones relevantes
- Resumen y fig. 1: comparación con VLM (p. 1).
- §3 PP-StructureV3 y PP-TableMagic (pp. 9–10).

## Citas breves
- "these models with fewer than 100 million parameters achieve competitive accuracy and efficiency, rivaling billion-parameter VLMs" (p. 1).

## Cómo lo usaríamos
Referencia del estado del arte en OCR y tablas, y de la métrica de similitud de caracteres que usaremos en #31. Es la alternativa natural si el OCR de Windows se queda corto, o para que el pipeline no dependa de Windows (ADR-009).
