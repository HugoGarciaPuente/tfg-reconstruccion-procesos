# ADR-008 · BPMN de referencia de los procesos del banco

**Fecha:** 2026-12-07
**Estado:** aceptada
**Issue:** #27

## Contexto

El banco de pruebas compara lo que reconstruye el pipeline con un BPMN de referencia hecho a mano para cada proceso (`investigacion/concepto-general.md`). Mide el acierto en la estructura, el comportamiento, las actividades, las decisiones y las fricciones. Hasta ahora P1, P2 y P4 tenían variantes, casos y resultado esperado (ADR-005, ADR-006), pero no diagrama.

La referencia tiene que servir a la vez a dos lectores:

- una persona, que la abre en un modelador y la entiende;
- el banco, que la compara de forma automática.

Además, tiene que cuadrar con los datos de cada caso: los datos de una variante deben llevar por las compuertas justo al camino de esa variante.

## Alternativas

**Granularidad de las actividades**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Actividades de negocio** (6–9 por proceso, verbo + objeto) | Es el nivel que debe alcanzar la fase 4 al agrupar eventos en actividades | Hay que decidir a qué actividad pertenece cada evento |
| B. Pasos de pantalla | Más cerca de los eventos | Diagramas largos; mide poco la agrupación |

**Calles (lanes)**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Un pool sin lanes; la aplicación como atributo** | Las aplicaciones no son participantes; menos estructura que reproducir | El cambio de aplicación no se ve de un vistazo |
| B. Un lane por aplicación | Se ven los saltos entre aplicaciones | Fuerza el sentido de las lanes (roles) |

**Fricciones**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Anotación en el BPMN + etiquetas en JSON** | Legible en cualquier modelador y comparable por el banco | Dos ficheros que mantener a la par (lo comprueban las pruebas) |
| B. Solo anotaciones | Un solo fichero | Habría que interpretar texto libre para puntuar |
| C. Elementos de extensión del BPMN | Todo en un fichero | Los modeladores los ignoran y se pierden al editar |

**Condiciones de las compuertas**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Texto legible + expresión sobre datos con nombre** | Se lee en el diagrama y se puede evaluar y comparar | Hay que definir los datos (*facts*) de cada proceso |
| B. Solo texto | Más sencillo | La comparación tendría que hacerse a mano o con un LLM |

## Decisión

El estudiante elige **A en las cuatro**. Cada proceso tiene en `banco/procesos/<proceso>/`:

- **`referencia.bpmn`:** BPMN 2.0 con diagrama, que se abre en cualquier modelador.
  - Un único pool, sin lanes.
  - Solo tareas, compuertas exclusivas, un evento de inicio (el correo que llega) y uno de fin.
  - Cada tarea lleva su aplicación en `s2b:app` (`thunderbird`, `mini-erp`, `calc`; espacio de nombres `urn:snap2bpmn:bpmn`).
  - Cada decisión es una compuerta con una pregunta. Sus ramas tienen nombre legible, y todas salvo la rama por defecto llevan una condición (`conditionExpression`).
  - Cada fricción es una anotación «Fricción (tipo): …» unida a su tarea.
- **`referencia.json`** (`snap2bpmn-reference/1`):
  - los datos que usan las condiciones (*facts*) y dónde se ven en pantalla;
  - el camino de tareas de cada variante;
  - las fricciones (tipo, tarea y descripción).

  Una fricción se da en todas las variantes que pasan por su tarea, salvo que indique sus variantes.
- **`referencia.png`:** imagen del diagrama generada con bpmn-cli, para verlo sin modelador. Se muestran juntas en `banco/procesos/README.md`, que explica cómo regenerarlas.

**Condiciones:** se escriben en un subconjunto común a FEEL y a Python: comparaciones, `+`, `-`, `and`, `or` y `not(...)`, sobre datos con nombre como `invoice.amount > 1000`. Un modelador las lee como FEEL (`expressionLanguage` del fichero), y `snap2bpmn.bench.reference` las evalúa con los datos de cada caso.

**Tipos de fricción** (los del concepto): `wait` (espera), `search` (búsqueda), `copy` (datos copiados o reintroducidos), `back_and_forth` (idas y vueltas) y `rework` (error corregido).

**Los tres procesos:**

| Proceso | Tareas | Decisiones (en este orden) | Fricciones |
| --- | --- | --- | --- |
| P1 Facturas | 9 | ¿existe el pedido?, ¿coincide el importe?, ¿supera 1.000 €? | búsqueda del pedido; datos del correo al ERP; datos del ERP a la hoja |
| P2 Pedidos | 10 | ¿existe el cliente?, ¿riesgo + pedido > límite de crédito?, ¿hay stock suficiente? | búsqueda del cliente; datos del correo al ERP (alta y líneas); espera de la consulta de stock; datos a la hoja |
| P4 Reclamaciones | 10 | ¿más de 30 días desde la compra?, ¿hay stock para sustituir?, ¿reembolso de más de 200 €? | búsqueda del pedido por el nombre del cliente; espera de la consulta de stock; datos a la hoja |

El orden de las decisiones es el de las reglas que ya comprobaban los casos (`codigo/tests/test_bench_cases.py`). En P2, el bloqueo por crédito va antes que el stock: un pedido bloqueado no se sirve.

**Comprobaciones** (`codigo/tests/test_bench_reference.py`):

- el diagrama está bien formado:
  - flujo de inicio a fin sin elementos sueltos;
  - compuertas que bifurcan con pregunta, rama por defecto y condiciones, o que solo juntan;
  - tareas con nombre y aplicación;
  - todo dibujado;
- `referencia.json` cuadra con el diagrama: datos, tareas y anotaciones de fricción;
- los datos de cada uno de los 12 casos recorren el diagrama justo por el camino de su variante, que pasa por la tarea de su resultado esperado;
- cada rama de cada compuerta la toma al menos una variante.

## Consecuencias

- **Borrador del agente, revisión del estudiante:** el agente escribió los diagramas, y el estudiante los revisa en un modelador (Camunda Modeler o bpmn.io). Si se editan allí, hay que conservar los identificadores de las tareas, compuertas y flujos, porque `referencia.json` y las pruebas los usan.
- **P2, cliente nuevo:** el límite de crédito con el que se da de alta al cliente no estaba en los datos del caso. Se añade a `v2-cliente-nuevo.json` con un valor de 1.000 €, para que la decisión de crédito se pueda evaluar. Es el valor que tendrá que teclear la traza de esa variante.
- **Las trazas de las variantes que faltan** (9 de 12) seguirán el camino de la referencia. Por ejemplo, en P4 fuera de plazo no se consulta el stock.
- **Fricciones aún no introducidas:** el error corregido (importe sin coma decimal) y las idas y vueltas de `candidatos.md` no están en las trazas actuales y no figuran en la referencia. Se añadirán, con las variantes en que ocurran, cuando se escriban esas trazas.
- **Etiquetas de los eventos:** falta asignar cada evento de una sesión grabada a su tarea de la referencia, que es lo que medirá el acierto en actividades. Se hará al etiquetar las sesiones del banco.
- **Validación:** los tres ficheros pasan `bpmn validate --strict` de [bpmn-cli](https://github.com/Miragon/bpmn-cli) 0.10.0 sin errores ni avisos. Esa herramienta los lee con la librería de bpmn.io (la de Camunda Modeler) y comprueba la estructura y el dibujo. Con ella se recolocaron las etiquetas que se solapaban (solo cambian coordenadas; los identificadores, nombres y condiciones son los mismos), y sus imágenes PNG sirven para revisar los diagramas sin modelador. No se han validado contra el XSD oficial ni los ha abierto aún el estudiante en un modelador.
