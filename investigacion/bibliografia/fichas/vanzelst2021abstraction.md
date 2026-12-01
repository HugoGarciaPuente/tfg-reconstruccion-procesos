# vanzelst2021abstraction · Event abstraction in process mining: literature review and taxonomy

**Referencia:** Van Zelst, S. J., Mannhardt, F., de Leoni, M. y Koschmider, A. (2021). Event abstraction in process mining: literature review and taxonomy. *Granular Computing*, 6(3), 719–736. doi:10.1007/s41066-020-00226-2 (acceso abierto, CC BY; en línea desde 2020).
**Tipo:** artículo de revista (revisión de literatura)
**Fases del proyecto:** 5 (de eventos a actividades)

## Resumen
La mayoría de técnicas de minería de procesos suponen que los eventos tienen la granularidad adecuada, pero en la práctica muchos son de grano muy fino (por ejemplo, clics) y producen modelos ilegibles. La abstracción de eventos agrupa eventos de bajo nivel en actividades de negocio. El artículo revisa la literatura y propone una taxonomía de siete dimensiones para clasificar las técnicas, y señala líneas abiertas.

## Ideas clave para el TFG
- **El problema que resolvemos en la fase 5 tiene nombre: abstracción de eventos.** Aplicar descubrimiento directamente sobre clics da modelos de enorme complejidad; hay que agrupar los eventos de bajo nivel en actividades de alto nivel (p. 2, ejemplo de datos de clics).
- **Quedarse con los eventos más frecuentes no sirve:** produce modelos que se ajustan mal a los datos (p. 2).
- **Taxonomía de siete dimensiones** (pp. 7–9): estrategia de supervisión (supervisada o no), si admite eventos intercalados de varias actividades, resultado determinista o probabilístico, datos discretos o continuos, uso de otras perspectivas (tiempo, recursos, datos), relación entre clases de eventos y de actividades, y relación entre instancias. Sirve para **posicionar nuestra fase 5**: supervisión débil (catálogo de actividades), con intercalado (varios casos en una sesión), usa otras perspectivas (capturas, voz, interfaz).
- **Pocas técnicas usan atributos de datos** además del orden de los eventos (p. 16); nuestra propuesta usa precisamente información multimodal.
- **Las técnicas tienden a ser específicas de dominio** y, sin supervisión, no hay garantía de que los patrones encontrados correspondan a actividades reales (p. 16). Justifica la revisión humana (fase 8).

## Páginas o secciones relevantes
- §1 Introducción y motivación (pp. 1–2).
- §3 Taxonomía de abstracción de eventos (pp. 6–9).
- §4 Revisión de la literatura por dimensiones (pp. 9–14).
- §5 Discusión, campos relacionados y limitaciones (pp. 14–17).

## Citas breves
- Las técnicas de preprocesado que abstraen eventos "are vital for the successful application of process mining" (p. 1, resumen).

## Cómo lo usaríamos
Para dar nombre y marco teórico a la fase 5 (paso de eventos a actividades y tareas) y posicionar nuestra propuesta con su taxonomía.
