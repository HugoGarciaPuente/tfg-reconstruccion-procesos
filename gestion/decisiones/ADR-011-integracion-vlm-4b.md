# ADR-011 · Integración de `vlm-4b` en la fase 3

**Fecha:** 2026-12-08
**Estado:** aceptada
**Issue:** #36

## Contexto

En #31 (ADR-010) se compararon cinco lectores de captura, independientes de la línea temporal. El estudiante eligió `vlm-4b` como único lector (ADR-010, «Lector elegido»):

- acierta 53 de 71 elementos pulsados (50 de 55 textos);
- lee las tablas de Calc enteras;
- tarda 6,6 s por captura y cabe en la GPU del portátil.

La fase 3 (ADR-009) usa todavía los intérpretes de #29 (`ocr` y `vlm`), con el formato `snap2bpmn-interpretation/1`.

**¿Sirve de algo el control que registra la línea temporal?** Se comprobó en las 4 sesiones grabadas, comparando su nombre con el texto esperado de cada clic:

- en los 21 clics en los que la línea temporal da el nombre correcto (calidad `named`), `vlm-4b` también acierta;
- sus 18 fallos están en clics con el control sin nombre (11), de otro momento (3), sin control (3) o con otro nombre (1).

Combinar el lector con el control no mejoraría el elemento pulsado.

## Alternativas

**Alcance**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Integración ahora, lo tecleado en tablas después (#33)** | PR más pequeña de revisar | Lo tecleado en Calc sigue sin recuperarse hasta #33 |
| B. Integración y #33 juntas | Fase 3 completa de una vez | PR grande |

**Qué recibe el lector**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Solo la captura y el clic** | Es lo medido en #31: las cifras siguen valiendo | No aprovecha la aplicación y la ventana |
| B. También la aplicación y la ventana | Podría ayudar con los iconos | Cambia el lector y hay que volver a medirlo |

**Intérpretes de #29**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Retirarlos** | Un solo camino en la fase 3 | Para compararlos hay que ir a la versión anterior |
| B. Mantenerlos como opción | Comparación directa | Código y pruebas que no se usan |

## Decisión

El estudiante elige **A en las tres**.

**Fase 3:** `python -m snap2bpmn.interpretation <sesión> [-o fichero]` lee la captura de cada clic con `vlm-4b` (`snap2bpmn.reading`, ADR-010), sin opciones de intérprete.

- El lector recibe la captura y el punto del clic: la captura entera a 1.280 px y el recorte de 640 × 360 px a resolución completa.
- La anotación de cada evento lleva su `seq`, así que se une a la línea temporal sin perder nada: aplicación, ventana y control siguen en la línea temporal.

**Formato `snap2bpmn-interpretation/2`.** Cambia respecto a la versión 1:

| Campo | Cambio |
| --- | --- |
| `interpreter` | Pasa a `reader`: lo que da `describe()` del lector (nombre, modelo, recorte y ajustes) |
| `inputs` | `image` y `click`: el lector no recibe nada más de la línea temporal |
| `events[]` (clic) | Añade `tables` (cabeceras y filas de cada tabla visible) |
| `events[]` (clic), `objects` | Se sacan de los textos leídos (pantalla, elemento pulsado, campos y celdas), por su forma: identificadores, correos e importes, como en el OCR de #29. El lector no los devuelve |
| `events[]` (escritura) | Sin cambios: lo tecleado se deduce comparando los campos de las capturas de los clics de antes y de después (ADR-009) |

**Lo tecleado en tablas** queda para #33. Hasta entonces, en Calc solo se recupera lo que aparezca como campo.

**Retirados:**

- los intérpretes `ocr` y `vlm` de #29 (`snap2bpmn.interpretation.ocr` y `.vlm`);
- la evaluación de #29 (`snap2bpmn.bench.interpretation`), que puntuaba el elemento pulsado con las notas de las trazas.

Las funciones de OCR que usan los lectores de la comparación pasan a `snap2bpmn.reading`, para poder repetir la comparación en #32.

**Evaluación:** con las métricas de ADR-010 (texto esperado de cada clic, valores a la vista, tablas y coste), más lo tecleado según la deducción, frente al texto de las trazas.

## Resultados

Detalle en `banco/resultados/2026-12-08-fase3-vlm4b/informe.md` (las 4 sesiones de #31):

- **Clics:** las lecturas son las mismas que las de `vlm-4b` en #31. Elemento pulsado, 53 de 71; tablas de Calc, 72 celdas exactas y 18 parciales de 90.
- **Lo tecleado:** 10 de 10 en el mini-ERP. En Calc, las 20 escrituras quedan sin valor, aunque los valores se ven en la tabla leída (#33).
- **Coste:** 6,51 s por captura; 0 errores.

## Consecuencias

- **Se pierde la búsqueda en la captura anterior.** Con el OCR de #29, el elemento pulsado se buscaba también en la captura del clic anterior. El lector no la usa: en los clics que cambian de pantalla, la captura tardía sigue limitando.
- **Los objetos dependen de la forma de los textos.** Un identificador escrito de otra forma no se reconoce. Si la fase 4 necesita más, se puede pedir al modelo, pero habría que volver a medirlo.
- **Coste:** 6,6 s por captura en la GPU frente a 0,2 s del OCR. Una sesión de 20 clics tarda unos 2 min.
- **Para comparar con #29** quedan sus resultados en `banco/resultados/2026-12-07-interpretacion/` y su código en la versión anterior del repositorio.
