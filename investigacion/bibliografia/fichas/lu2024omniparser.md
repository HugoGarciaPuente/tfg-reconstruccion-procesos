# lu2024omniparser · OmniParser for Pure Vision Based GUI Agent

**Referencia:** Lu, Y., Yang, J., Shen, Y. y Awadallah, A. (2024). OmniParser for Pure Vision Based GUI Agent. arXiv:2408.00203.
**Tipo:** artículo (preprint, Microsoft Research)
**Fases del proyecto:** 3

## Resumen
OmniParser convierte una captura de pantalla en elementos estructurados para que un modelo de visión (GPT-4V) actúe sobre la interfaz. Combina un detector de zonas pulsables, un modelo que describe iconos y un módulo de OCR. Dibuja cajas numeradas sobre la captura (Set-of-Mark) y añade al texto de la petición el contenido de cada caja. Solo con la captura, mejora a GPT-4V en ScreenSpot, Mind2Web y AITW.

## Ideas clave para el TFG
- **OCR + detector + marcas:** fusiona las cajas del OCR y del detector de iconos, quita las que se solapan más del 90 % y numera cada caja (p. 3).
- **Texto de cada caja en la petición («semántica local»):** con el texto de las cajas y una descripción de los iconos, GPT-4V elige la caja correcta en el 93,8 % de las tareas, frente al 70,5 % solo con las marcas (p. 5, tabla 1).
- **Las marcas solas fallan con muchas cajas:** sin el texto, GPT-4V asigna mal el número cuando hay muchas cajas en pantalla (p. 5); el acierto baja de 0,913 (menos de 10 cajas) a 0,620 (más de 40) (p. 5, tabla 1).
- **Repartir el trabajo:** extraer la semántica en una etapa de análisis de la pantalla descarga al modelo, que se centra en decidir (p. 3).

## Páginas o secciones relevantes
- §3 Método: detección de zonas, OCR y semántica local (pp. 3–4).
- §4.1 SeeAssign: elegir la caja con y sin semántica local (pp. 4–5).

## Citas breves
- "it is helpful to incorporate the semantics of local bounding boxes in the form of text prompt along with the UI screenshot visual prompt" (p. 4).

## Cómo lo usaríamos
Respalda la configuración 2a (#31): marcas numeradas sobre las líneas del OCR más su texto en la petición, y pocas candidatas (solo las cercanas al clic). Es también el antecedente de combinar OCR y modelo de visión para leer pantallas.
