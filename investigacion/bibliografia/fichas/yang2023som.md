# yang2023som · Set-of-Mark Prompting Unleashes Extraordinary Visual Grounding in GPT-4V

**Referencia:** Yang, J., Zhang, H., Li, F., Zou, X., Li, C. y Gao, J. (2023). Set-of-Mark Prompting Unleashes Extraordinary Visual Grounding in GPT-4V. arXiv:2310.11441. Código: https://github.com/microsoft/SoM
**Tipo:** artículo (preprint, Microsoft Research)
**Fases del proyecto:** 3

## Resumen
Propone Set-of-Mark (SoM): dividir la imagen en regiones con un modelo de segmentación y dibujar encima marcas (números, máscaras, cajas). Con la imagen marcada, GPT-4V puede responder preguntas que exigen localizar cosas, nombrando la marca en lugar de dar coordenadas. En RefCOCOg, sin entrenar, supera al mejor modelo especializado.

## Ideas clave para el TFG
- **Marcas que el modelo puede «decir»:** se superponen marcas alfanuméricas, máscaras o cajas a las regiones, y el modelo responde con la marca (p. 1).
- **Por qué no pedir coordenadas:** pedir al modelo texto con coordenadas numéricas perjudica su fluidez y desaprovecha la comprensión espacial del codificador visual (p. 2).
- **Las marcas no van en el texto:** la pregunta no menciona las marcas; solo están en la imagen (p. 1, fig. 1).

## Páginas o secciones relevantes
- §1 Introducción y motivación (pp. 1–2).
- §2 Método: partición de la imagen y diseño de las marcas (pp. 3–5).

## Citas breves
- Las marcas previas "are not easily “speakable” by LLMs" (p. 2).

## Cómo lo usaríamos
Base de la configuración 2a (#31): las líneas del OCR cercanas al clic se marcan con números sobre el recorte, y el modelo de visión elige un número en lugar de transcribir el texto.
