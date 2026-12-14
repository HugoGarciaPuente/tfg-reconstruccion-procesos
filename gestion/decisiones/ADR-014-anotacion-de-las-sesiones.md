# ADR-014 · Guía, herramienta y formato de la anotación de las sesiones

**Fecha:** 2026-12-14
**Estado:** aceptada, salvo la medida de la coherencia, que el estudiante decidirá más adelante
**Issue:** #45

## Contexto

ADR-013 decide que las sesiones humanas se anotan a mano, con ayuda, siguiendo una guía común. Cada sesión lleva su BPMN de referencia y los tramos de cada caso, actividad, decisión o variante, fricción y bloque de ruido. Las anotaciones son la referencia de evaluación (ground truth) de todo el pipeline. Hay que decidir cuatro cosas:

- con qué herramienta se anota;
- a qué se ata cada etiqueta;
- dónde se guardan las anotaciones;
- cómo se mide su coherencia (riesgo R15).

Condiciones:

- Las sesiones de SnapProcess no son un vídeo. Son eventos con una captura en cada clic y, si la hay, una pista de voz.
- La fase 4 agrupa eventos en actividades y casos, y la evaluación tiene que comparar su salida con la anotación sin pasos a mano.
- Las sesiones tienen datos personales de los voluntarios (R13).
- Las sesiones todavía no han llegado (R14), así que la herramienta se prueba con las de la simulación.

## Alternativas

**Herramienta**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Página propia sobre la línea temporal** | Muestra cada evento con su captura y su tramo de voz. Viene ya rellena con el guion de la variante y el ruido de la fase 2. Valida y guarda el formato del banco | Hay que programarla y mantenerla |
| B. Hoja de cálculo (CSV generado de la línea temporal) | Casi no hay que programar nada | No se ven las capturas ni se oye la voz en la misma pantalla; errores de escritura |
| C. ELAN | Estándar para anotar audio y vídeo por capas, con medida del acuerdo | Exige montar un vídeo con las capturas y convertir su formato EAF; los tramos son de tiempo, no de eventos |
| D. Label Studio | Etiquetado web configurable | Encaja mal con una secuencia de eventos con capturas sueltas; necesita Docker |

**Unidad de la anotación**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Por evento** | Es la misma unidad que agrupa la fase 4, así que la comparación es directa. Los tiempos se sacan de los eventos | Los tramos en los que solo se habla, sin eventos, no se etiquetan aparte |
| B. Por tiempo (segundos) | No depende de los eventos; sirve para la voz | Hay que pasar los tramos a eventos para puntuar, y los límites son más ambiguos |

**Dónde se guardan**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. En git, sin texto libre | El banco se puede reproducir desde el repositorio | Aunque sin nombres, describen lo que hizo cada voluntario |
| **B. Solo en local, junto a la sesión** | No sale nada de los voluntarios; mismo trato que la grabación | Las cifras de la memoria no se pueden reproducir desde el repositorio |

**Coherencia (R15)**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Volver a anotar una muestra | El estudiante anota a ciegas un ~20 % de las sesiones al menos una semana después y mide el acuerdo. No depende de nadie | Mide la coherencia de una sola persona |
| B. Segundo anotador | Acuerdo entre dos personas; más sólido | Depende del tiempo de otra persona, que además tendría acceso a datos personales |

## Decisión

El estudiante elige:

- **herramienta A** (página propia);
- **unidad A** (por evento);
- **guardado B** (solo en local).

**La coherencia queda pendiente.** La herramienta ya admite las dos opciones: rondas a ciegas (`--round 2`) y seudónimo del anotador (`--annotator`).

**Herramienta.** `uv run python -m snap2bpmn.annotation <sesión>` construye la línea temporal y abre en el navegador una página que solo escucha en `127.0.0.1`.

- Muestra los eventos, la captura de cada uno (o la anterior, si el evento no tiene) y el botón para oír su tramo de voz.
- Al empezar, el caso tiene el proceso y la variante del manifiesto, y los eventos de SnapProcess ya van marcados como ruido.
- Se anotan límites: una etiqueta puesta en un evento se extiende hasta el siguiente cambio. La tecla `N` pone la siguiente actividad del guion de la variante.
- Cuenta el tiempo que se tarda en anotar, para medir el coste (R15).
- Al guardar, valida la anotación. Lo que está a medias también se guarda, marcado como `"complete": false`.

**Formato `snap2bpmn-annotation/1`.** Un JSON por sesión y ronda: `anotacion.json` en la ronda 1 y `anotacion-<n>.json` en la ronda n. Se guarda en `banco/sesiones/<sesión>/`, fuera de git.

| Campo | Contenido |
| --- | --- |
| `format`, `session`, `round`, `annotator`, `saved` | Cabecera. El anotador va siempre con seudónimo (`A1`), nunca con su nombre |
| `timeline` | Identificador de la sesión de SnapProcess y número de eventos. Detecta si la anotación se hizo sobre otra línea temporal |
| `cases` | `id`, `process`, `variant` (de la referencia, u `other`), `result` (`ok`, `error`, `incomplete`) y `deviation` (`none`, `friction` o `variant`, según ADR-013) |
| `segments` | Tramos de eventos seguidos (`from`, `to` por `seq`) con una sola etiqueta: `case` y `task` (tarea del BPMN de referencia), `case` y `extra` (actividad que no está en la referencia) o `noise` (`recorder`, `unrelated`) |
| `frictions` | Tramos de eventos de un caso con `type` (los de ADR-008) y `ref` si es una fricción prevista en la referencia |
| `notes` | Notas libres por evento (desvíos, dudas). Por eso el fichero no se publica |
| `seconds`, `complete` | Tiempo activo anotando; si la validación no encontró problemas |

**Reglas que comprueba la validación** (`check_annotation`):

- cada evento tiene exactamente una etiqueta, sin huecos ni solapes;
- las tareas, variantes y fricciones previstas existen en la referencia del proceso del caso;
- el ruido no pertenece a ningún caso;
- cada caso tiene eventos;
- un caso marcado «sin desvío» sigue exactamente el recorrido de su variante.

**Las decisiones no se anotan aparte.** Salen del recorrido de cada caso por el BPMN de referencia. Un recorrido que no está en la referencia se anota como variante `other` con desvío `variant`.

La guía para el anotador está en `banco/guia-anotacion.md`.

## Consecuencias

- La evaluación (#46) lee las anotaciones con `event_labels` (una etiqueta por evento) y `case_path` (recorrido de cada caso), y solo usa las que tienen `"complete": true`.
- Las de la simulación se pueden anotar igual. Sirven para probar la guía y medir el tiempo antes de que lleguen las sesiones humanas.
- Como las anotaciones no se publican, la memoria tiene que explicar el método y dar las cifras agregadas, y el repositorio guarda el código que las calcula. Las anotaciones son reproducibles en local mientras existan las sesiones.
- Los tramos de voz sin eventos no tienen etiqueta propia. Si la voz explica una decisión, se apunta en la nota del evento.
- **Queda pendiente:** decidir cómo se mide la coherencia (A o B), con qué medida de acuerdo y sobre qué muestra, antes de empezar #46.
- La decisión será acertada si una sesión se anota en pocos minutos, si las anotaciones pasan la validación y si la evaluación las lee sin pasos a mano.
