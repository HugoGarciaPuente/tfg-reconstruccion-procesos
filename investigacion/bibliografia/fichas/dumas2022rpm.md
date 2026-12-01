# dumas2022rpm · Robotic Process Mining

**Referencia:** Dumas, M., La Rosa, M., Leno, V., Polyvyanyy, A. y Maggi, F. M. (2022). Robotic Process Mining. En W. M. P. van der Aalst y J. Carmona (Eds.), *Process Mining Handbook* (LNBIP 448, pp. 468–491). Springer. doi:10.1007/978-3-031-08848-3_16 (acceso abierto, CC BY).
**Tipo:** capítulo de libro
**Fases del proyecto:** 1–2 (registro de interfaz), 5 (segmentación y casos), 7 (automatización)

**Nota:** es la versión ampliada, en el *Process Mining Handbook*, del artículo "Robotic Process Mining: Vision and Challenges" (Leno et al., BISE 2021), que sería la candidata original. Páginas: PDF = libro − 466 (la p. 468 del libro es la p. 2 del PDF).

## Resumen
Presenta la minería robótica de procesos (RPM): técnicas que analizan registros de interacción de usuario (*UI logs*) para descubrir rutinas repetitivas automatizables con RPA. Distingue *task mining* (analizar cómo se hacen las tareas) de RPM (encontrar rutinas automatizables y generar su especificación), compara registros de interfaz con registros de eventos clásicos y propone una cadena de pasos: grabación, segmentación en trazas de tarea, simplificación, descubrimiento de rutinas candidatas, evaluación de automatizabilidad y síntesis de scripts. Termina con retos abiertos.

## Ideas clave para el TFG
- **Registro de interfaz frente a registro de eventos** (p. 474): el de interfaz tiene decenas o cientos de entradas por tarea, con datos de bajo nivel (coordenadas, capturas), **no tiene identificador de caso** y hay que segmentarlo antes de usarlo. Describe exactamente los datos de SnapProcess y justifica las fases 2 y 5.
- **Tres usos del *task mining*** (p. 472): descubrir y optimizar tareas (cuellos de botella, retrabajo, diferencias entre trabajadores), optimizar recursos y automatizar. Encaja con las fases 6–7.
- **Cadena RPM** (p. 479, fig. 3): grabar → segmentar → simplificar → descubrir rutinas → especificar → agregar rutinas equivalentes → compilar a RPA.
- **Tipos de interacción** (p. 478, tabla 2): navegación, lectura (copiar) y escritura (pegar, editar). Útil para normalizar eventos (fase 2) y detectar traspasos de datos (fase 7).
- **Criterios de automatizabilidad** (p. 484): frecuencia y determinismo (saber siempre el siguiente paso y que cada dato venga de un paso anterior). Base para valorar las propuestas de la fase 7. El ejemplo de rellenar un formulario mirando la hoja sin copiar muestra que, sin el dato, la rutina es solo parcialmente automatizable: igual que nuestra limitación de teclado.
- **Los modelos de control de flujo no bastan para automatizar** (p. 485): no recogen qué datos usa cada paso.
- **Reto abierto:** rutinas solo parcialmente deterministas y condiciones en que un bot debe pasar el control a una persona (p. 488).

## Páginas o secciones relevantes
- §2.2–2.3 *Task mining* y su relación con la minería de procesos (pp. 472–475).
- §3 Marco RPM: registros de interfaz, rutinas y fases (pp. 475–487).
- §4 Retos (pp. 487–488).

## Citas breves
- Los registros de interfaz "do not come with a notion of case identifier" (p. 474).

## Cómo lo usaríamos
Marco teórico para situar el proyecto dentro del *task mining* y la RPM, y para justificar segmentar las sesiones (fase 5) y valorar la automatizabilidad de las propuestas (fase 7). Nuestra propuesta se diferencia en que no busca generar bots, sino reconstruir el proceso de negocio con evidencias multimodales.
