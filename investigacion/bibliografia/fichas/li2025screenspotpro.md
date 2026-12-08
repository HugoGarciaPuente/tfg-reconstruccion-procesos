# li2025screenspotpro · ScreenSpot-Pro: GUI Grounding for Professional High-Resolution Computer Use

**Referencia:** Li, K., Meng, Z., Lin, H., Luo, Z., Tian, Y., Ma, J., Huang, Z. y Chua, T.-S. (2025). ScreenSpot-Pro: GUI Grounding for Professional High-Resolution Computer Use. arXiv:2504.07981.
**Tipo:** artículo (preprint; primera versión de enero de 2025)
**Fases del proyecto:** 3, evaluación

## Resumen
Benchmark para localizar elementos de interfaz a partir de una instrucción, en capturas de alta resolución de 23 aplicaciones profesionales (cinco sectores, tres sistemas operativos). Los modelos existentes rinden mal: el mejor llega al 18,9 %. Reducir la zona de búsqueda mejora el acierto; con ese principio proponen ScreenSeekeR, una búsqueda en cascada con recortes, que llega al 48,1 % sin entrenar.

## Ideas clave para el TFG
- **Objetivos diminutos:** los elementos ocupan de media el 0,07 % de la captura, frente al 2,01 % en ScreenSpot (p. 5).
- **Reducir la zona ayuda:** recortar progresivamente quita distracciones; OS-Atlas-7B pasa del 18,9 % al 48,1 % (pp. 1–2).
- **Texto frente a iconos:** clasifican cada objetivo como texto o icono; un objetivo con etiqueta de texto cuenta como texto (p. 4). Los iconos se aciertan mucho menos: OS-Atlas-7B, 28,1 % en texto y 4,0 % en iconos de media (p. 7, tabla 2).
- **Capturas completas:** evaluar con recortes locales, como el primer ScreenSpot, es poco realista (p. 2).

## Páginas o secciones relevantes
- §3 Construcción del benchmark y tipos de objetivo (pp. 3–5).
- §4 ScreenSeekeR (p. 5); §5 Resultados por aplicación (p. 7).

## Citas breves
- "strategically reducing the search area enhances accuracy" (p. 1).

## Cómo lo usaríamos
Respalda el recorte alrededor del clic (#31) y explica el 0/12 en la barra de tareas de #29: los iconos sin texto son el caso difícil también en el estado del arte. Su separación texto/icono sirve para desglosar nuestros resultados.
