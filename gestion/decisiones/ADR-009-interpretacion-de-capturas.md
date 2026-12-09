# ADR-009 · Interpretación de las capturas (fase 3)

**Fecha:** 2026-12-07
**Estado:** sustituida en parte por ADR-011: los intérpretes `ocr` y `vlm` y el formato `snap2bpmn-interpretation/1` se retiraron; sigue valiendo la deducción de lo tecleado comparando capturas
**Issue:** #29

## Contexto

La fase 3 añade a cada evento de la línea temporal (ADR-007) lo que aporta cada tipo de entrada (`investigacion/concepto-general.md`). El banco comparará tipos de entrada y de modelo, entre ellos «leer la imagen directamente frente a extraer antes su texto». Condiciones:

- **SnapProcess solo hace captura en los clics.** No guarda el texto tecleado ni hace captura al teclear: lo escrito solo se ve en la captura del clic siguiente.
- **La captura llega tarde.** Se toma unas decenas de milisegundos después del clic. En los clics que cambian de pantalla ya muestra la pantalla siguiente, y el elemento pulsado puede no estar (lo mismo pasa con el control registrado, ADR-007).
- **Hardware y presupuesto:** RTX 5050 con 8 GB, y preferiblemente gratis.
- **Voz:** solo la tienen 2 sesiones de prueba del Sandbox. Las de P1, P2 y P4 no.

## Alternativas

**Alcance**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Solo imagen ahora** | Es lo que tienen todas las sesiones del banco | La voz queda para otra iteración |
| B. Imagen y voz | Fase completa | Solo se puede probar con 2 sesiones |

**Qué se añade a cada clic**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Campos estructurados** | Se puede puntuar contra las trazas; es lo que necesita la fase 4 | Hay que fijar un esquema |
| B. Descripción libre | Sencillo | Difícil de evaluar y de usar |
| C. Ambas | Sirve también al visor | Más coste por captura |

**Modelos**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. OCR y modelo de visión, locales** | La comparación del concepto existe desde el principio; gratis; los datos no salen del portátil | Dos intérpretes que mantener |
| B. Solo modelo de visión local | Menos trabajo | Sin término de comparación |
| C. Modelo de visión por API gratuita | Más potente | Clave, límites de uso y capturas fuera del portátil |
| D. Solo OCR y reglas | Lo más barato | Sin modelo de visión |

**Valor tecleado**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Comparar capturas** | Determinista, barato y comprobable contra las trazas | Depende de que el campo se lea en las dos capturas |
| B. Que lo diga el modelo con las dos capturas | Más general | Doble coste, menos predecible |
| C. Dejarlo a la fase 4 | Fase 3 más simple | Traslada el problema |

## Decisión

El estudiante elige **A en las cuatro**: solo imagen; campos estructurados; dos intérpretes locales intercambiables; y el valor tecleado deducido comparando capturas.

**Formato `snap2bpmn-interpretation/1`:** un JSON por sesión e intérprete, generado con `python -m snap2bpmn.interpretation <sesión> --interpreter ocr|vlm`. Ejemplos en `banco/resultados/2026-12-07-interpretacion/`.

| Campo | Contenido |
| --- | --- |
| `session`, `timeline` | Sesión y formato de la línea temporal de la que sale |
| `interpreter` | Nombre, modelo y ajustes (procedencia) |
| `inputs` | Tipos de entrada usados: `events` e `image` |
| `events[]` (clic) | `seq` del evento; `screen` (título de la pantalla); `target` (texto y tipo del elemento pulsado: `button`, `link`, `field`, `menu`, `tab`, `list_item`, `cell`, `checkbox`, `other`); `fields` (etiqueta y valor); `objects` (tipo e identificador); `redactions`; `seconds`; `usage` (tokens); `error` si no se pudo leer |
| `events[]` (escritura) | `typed`: campo, valor, valor anterior y los dos clics cuyas capturas se compararon (`evidence`) |
| `stats` | Capturas, errores, segundos y tokens de la sesión |

**Intérpretes:**

- **`ocr`:** el OCR de Windows (`Windows.Media.Ocr`, en español, ya instalado en el sistema), más reglas sobre la posición de las líneas.
  - La pantalla es la línea más alta.
  - Un campo es una etiqueta con una caja debajo; la caja se encuentra por sus bordes en la imagen.
  - El elemento pulsado es la línea bajo el clic, o la etiqueta de la caja pulsada. Si no está en la captura, se busca en la captura del clic anterior.
  - Los objetos son identificadores, correos e importes, reconocidos por su forma.
  - El tipo del elemento sale del control registrado solo si es fiable (`named` o `unnamed`).
- **`vlm`:** `qwen3-vl:4b-instruct` en Ollama (3,3 GB, cabe entero en la GPU).
  - Recibe la captura a 1.280 px de ancho con el clic marcado, la aplicación y la ventana, y un esquema JSON que Ollama impone a la respuesta.
  - Temperatura 0; contexto de 8.192 tokens; respuesta de 2.048 como máximo.
  - Una respuesta que no es el JSON pedido cuenta como error del intérprete.
  - Recibe solo la captura del clic, no la anterior: duplicaría el coste.

**Valor tecleado:** las escrituras entre dos clics con captura comparten esas dos capturas. Lo tecleado son los campos con un valor nuevo en la segunda: primero el campo que enfocó el primer clic, y el resto en orden de lectura. Así se cubren las ráfagas separadas por tabulador.

**Secretos:** todo texto leído de las capturas pasa por las mismas reglas que la línea temporal (ADR-007). Lo tecleado en un campo de contraseña sale como `[secret:password]`.

**Evaluación** (`python -m snap2bpmn.bench.interpretation`), en las 4 sesiones grabadas de P1, P2 y P4:

- **Valores tecleados**, frente al texto de las trazas: exactos, y sin contar mayúsculas, tildes ni espacios.
- **Elemento pulsado**, frente a la nota de cada clic en la traza. Es orientativo, porque las notas son descripciones breves («search box»).
- **Tiempo por captura y tokens.**

Resultados en `banco/resultados/2026-12-07-interpretacion/informe.md`. En resumen:

- **Valores tecleados:** los dos intérpretes aciertan los 10 del mini-ERP y ninguno de los 20 de Calc.
- **Elemento pulsado:** 22 de 71 con el OCR y 49 de 71 con el VLM.
- **Tiempo:** 0,2 s por captura con el OCR y 5,45 s con el VLM.

## Consecuencias

- **Un primer modelo descartado:** se descargó primero `qwen3-vl:4b`, que es la variante con razonamiento. Ignora la orden de no razonar y gasta unos 2.900 tokens por captura (20–50 s). En 6 de las 18 capturas de P1 se quedó sin contexto antes de responder. El estudiante decidió cambiarlo por la variante `instruct` y borrarlo. La variante con razonamiento puede volver como variante del banco.
- **Reglas ajustadas sobre las sesiones de evaluación:** las reglas del OCR se ajustaron mirando la sesión de P1, que también se evalúa. Su acierto es optimista hasta medirlo con sesiones nuevas.
- **La captura tardía limita a ambos intérpretes:** en los clics que cambian de pantalla, el elemento pulsado puede no estar en la captura. El OCR lo busca en la captura anterior; el modelo de visión no.
- **Voz:** queda para cuando haya sesiones del banco con voz. El formato ya reserva `inputs`.
- **Secretos en las imágenes:** las capturas no se tapan, porque ningún intérprete las envía fuera del portátil. Habrá que taparlas antes de usar un modelo por API, con las cajas del OCR.
- **Sin dependencia de Windows en el resto del pipeline:** el OCR de Windows solo se usa en el intérprete `ocr`. En otro sistema habría que cambiarlo (por ejemplo, por RapidOCR o Tesseract).
