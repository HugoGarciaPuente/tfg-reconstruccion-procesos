# zhang2025vicrop · MLLMs Know Where to Look: Training-free Perception of Small Visual Details with Multimodal LLMs

**Referencia:** Zhang, J., Khayatkhoei, M., Chhikara, P. e Ilievski, F. (2025). MLLMs Know Where to Look: Training-free Perception of Small Visual Details with Multimodal LLMs. ICLR 2025. arXiv:2502.17422. Código: https://github.com/saccharomycetes/mllms_know
**Tipo:** artículo (congreso)
**Fases del proyecto:** 3

## Resumen
Los modelos multimodales aciertan menos cuanto más pequeño es lo que se les pregunta, y los autores muestran que el efecto es causal. Al mirar su atención, ven que suelen saber dónde mirar aunque respondan mal: el problema es percibir el detalle, no localizarlo. Proponen ViCrop: recortar la zona importante (según la atención o los gradientes del propio modelo) y dársela al modelo junto a la imagen entera. Mejora el acierto en pruebas de detalle sin entrenar y sin empeorar en las demás.

## Ideas clave para el TFG
- **El tamaño importa:** en TextVQA, el acierto baja al reducirse la caja de la respuesta; 24 y 23 puntos entre respuestas grandes y pequeñas en BLIP-2 e InstructBLIP, y 7 puntos incluso en GPT-4o entre pequeñas y medianas (p. 4).
- **Recortar a mano ya ayuda:** el recorte con la caja verdadera (human-CROP) mejora mucho el acierto (p. 3, tabla 1).
- **Saben dónde mirar:** la atención se concentra en la zona de la respuesta aunque la respuesta sea errónea (pp. 5–6, fig. 3).
- **Recorte además de la imagen:** la ventana recortada se reescala a la resolución de entrada y se da al modelo además de la imagen y la pregunta (p. 7).
- **Cifras:** en LLaVA-1.5, TextVQA pasa de 47,80 a 55,17 y V* de 42,41 a 62,30 con el recorte por atención (p. 9, tabla 2).
- **Lectura sin OCR:** en TextVQA no dan al modelo el texto de un OCR externo, para medir su percepción real (p. 8, nota 2).

## Páginas o secciones relevantes
- §3 Sensibilidad al tamaño (pp. 3–4).
- §4 ¿Saben dónde mirar? (pp. 5–6).
- §5 Métodos de recorte (p. 7); §6 Resultados (pp. 8–9).

## Citas breves
- "they consistently know where to look, even when they provide the wrong answer" (p. 1).

## Cómo lo usaríamos
Justifica el recorte alrededor del clic en todas las configuraciones de #31. En nuestro caso la zona no hay que adivinarla: es el punto del clic, como el recorte manual del artículo. El recorte va junto a la captura entera, no en su lugar.
