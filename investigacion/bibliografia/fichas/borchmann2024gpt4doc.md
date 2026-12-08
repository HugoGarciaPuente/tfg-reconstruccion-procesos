# borchmann2024gpt4doc · Notes on Applicability of GPT-4 to Document Understanding

**Referencia:** Borchmann, Ł. (2024). Notes on Applicability of GPT-4 to Document Understanding. arXiv:2405.18433.
**Tipo:** artículo (preprint, Snowflake)
**Fases del proyecto:** 3

## Resumen
Evaluación reproducible de los modelos GPT-4 en preguntas sobre documentos (DocVQA, InfoVQA, SlideVQA, DUDE). Los modelos solo de texto no llegan a resultados satisfactorios. GPT-4 Vision Turbo funciona bien cuando recibe a la vez la imagen del documento y el texto de un OCR externo. También observan una caída notable con documentos largos.

## Ideas clave para el TFG
- **Imagen + OCR mejor que solo imagen:** GPT-4 Vision Turbo con OCR pasa de 84,6 a 87,4 en DocVQA y de 67,3 a 71,9 en InfoVQA (p. 2, tabla 1).
- **Solo texto, peor:** el modelo solo de texto con OCR se queda en 78,2 en DocVQA (p. 2, tabla 1).
- **Documentos largos:** el rendimiento cae mucho con documentos largos (p. 1).

## Páginas o secciones relevantes
- Tabla 1: resultados por modalidad (p. 2).

## Citas breves
- "GPT-4 Vision Turbo performs well when one provides both text recognized by an external OCR engine and document images on the input" (p. 1).

## Cómo lo usaríamos
Respalda la configuración 2a (#31): dar al modelo de visión el texto del OCR junto a la imagen. El caso es de documentos, no de pantallas, y con un modelo comercial grande; el banco dirá si se cumple con modelos locales pequeños.
