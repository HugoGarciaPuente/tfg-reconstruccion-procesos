# Comparación de lectores de captura con recorte (#31)

**Fecha:** 2026-12-08
**Pregunta:** leyendo solo la captura y el punto del clic, ¿qué aciertan el OCR, el VLM de 4B, el VLM de 8B y el VLM anclado al OCR (2a) con el elemento pulsado, los valores tecleados y las tablas, y cuánto cuestan?

## Montaje

- Diseño: ADR-010 (formato `snap2bpmn-reading/1`).
- Código: PR #35 (commit `744b7d8` en `main`).
- Ejecución, desde `codigo/`:
  - `python -m snap2bpmn.bench.reading --reader ocr vlm-4b vlm-8b anchored-4b anchored-8b -o ../banco/resultados/2026-12-08-lectores`
  - después, `--reader ocr-clean anchored-4b-clean`, que borran la marca del clic antes del OCR (ver «Borrar la marca del clic»)
  - `--rescore --summary` vuelve a puntuar las lecturas guardadas sin llamar a los modelos (ver «Corrección de la referencia»).
- Ficheros:
  - `<sesión>.<lector>.json`: lo leído en cada captura;
  - `resultados-<lector>.json`: las cifras por sesión y lector;
  - `resultados.json`: el resumen de los cinco. **Las cifras de este informe salen de ahí.**
- **Lectores:** todos reciben la captura y el punto del clic, nada más. Usan un recorte de 640 × 360 px centrado en el clic.

  | Lector | Qué hace |
  | --- | --- |
  | `ocr` | `windows-ocr:es-ES` en la captura entera y en el recorte ampliado al doble; tablas reconstruidas por alineación |
  | `vlm-4b` | `qwen3-vl:4b-instruct`: captura a 1.280 px más el recorte a resolución completa |
  | `vlm-8b` | Lo mismo con `qwen3-vl:8b-instruct` |
  | `anchored-4b` | `vlm-4b` más hasta 15 líneas del OCR del recorte, numeradas sobre la imagen; el modelo elige un número o responde libremente (0) |
  | `anchored-8b` | Lo mismo con el 8B |

  Los VLM se ejecutan con temperatura 0, contexto de 8.192 tokens, respuesta de 2.048 como máximo y sin razonamiento.
- **Sesiones:** las 4 grabaciones con traza de referencia (75 capturas, 71 clics con captura):
  - `p1-v3-klm-2` y `p4-v2-klm-2`;
  - `p2-v3-klm` y `p2-v3-klm-2`: dos grabaciones de la misma traza de P2. Sus capturas son casi iguales, así que P2 pesa el doble en los totales.
- **Referencia:**
  - **elemento pulsado:** el texto esperado de cada clic (`expect` en las trazas), de tipo `text` (55), `icon` (12, la barra de tareas) o `cell` (4, celdas vacías de Calc);
  - **valores:** los 30 valores tecleados (10 en el mini-ERP y 20 en Calc), buscados en la captura siguiente;
  - **tablas:** la hoja del caso (`proceso.json`) más la fila tecleada, en las 8 capturas de Calc (90 celdas).
- **Equipo:** el portátil del proyecto (RTX 5050 de 8 GB). El 4B cabe entero en la GPU (4,32 GB). El 8B ocupa 6,94 GB, de los que 5,41 GB van a la GPU y el resto a la CPU.

## Resultados

### Resumen

| Lector | Elemento pulsado (exactos) | Similitud media | Valores (exactos o equivalentes + parciales) | Celdas de tabla (exactas + parciales) | Similitud de tabla | s/captura |
| --- | --- | --- | --- | --- | --- | --- |
| `ocr` | 10/71 | 0,247 | 19 + 0 de 30 | 24 + 0 de 90 | 0,449 | 0,18 |
| `vlm-4b` | 53/71 | 0,832 | 26 + 4 de 30 | 72 + 18 de 90 | 0,954 | 6,60 |
| `vlm-8b` | **59/71** | **0,873** | 24 + 2 de 30 | 62 + 8 de 90 | 0,847 | 19,75 |
| `anchored-4b` | 20/71 | 0,501 | 26 + 4 de 30 | 72 + 18 de 90 | 0,954 | 7,07 |
| `anchored-8b` | 18/71 | 0,464 | 24 + 2 de 30 | 61 + 8 de 90 | 0,843 | 22,70 |

- **Elemento pulsado:** «exacto» es igual al texto esperado sin mayúsculas, tildes ni espacios sobrantes. La similitud es 1 − distancia de edición normalizada.
- **Valores:** un número o una fecha con otro formato cuenta como equivalente (`655` = `655,00`). Si se ve cortado (`PC-2026-014` por `PC-2026-0143`, al menos el 60 %), cuenta como parcial.

### Elemento pulsado, por tipo

| Lector | Texto (55) | Icono (12) | Celda (4) |
| --- | --- | --- | --- |
| `ocr` | 10 | 0 | 0 |
| `vlm-4b` | 50 | 0 | 3 |
| `vlm-8b` | 52 | 4 | 3 |
| `anchored-4b` | 17 | 3 | 0 |
| `anchored-8b` | 18 | 0 | 0 |

**Lectores anclados:** el texto esperado estaba entre las candidatas del OCR (similitud ≥ 0,9) solo en 22 de los 71 clics.

| | `anchored-4b` | `anchored-8b` |
| --- | --- | --- |
| Esperado entre las candidatas: exactos | 17 de 22 | 18 de 22 |
| Esperado fuera de las candidatas: eligió una candidata equivocada | 37 | 37 |
| Esperado fuera de las candidatas: respondió libremente | 12 (3 exactos) | 11 (0 exactos) |
| Sin respuesta | 0 | 1 |

### Valores tecleados

Los 10 del mini-ERP se encuentran con los cinco lectores. Las diferencias están en los 20 de Calc:

| Lector | Calc: exactos o equivalentes | Parciales | No encontrados |
| --- | --- | --- | --- |
| `ocr` | 9 | 0 | 11 |
| `vlm-4b` / `anchored-4b` | 16 | 4 | 0 |
| `vlm-8b` / `anchored-8b` | 14 | 2 | 4 |

- **Los 4 parciales de los VLM** son el número de pedido, que en la hoja se ve cortado por el ancho de la columna (`PC-2026-01▸`).
- **Equivalentes:** los importes, que Calc muestra sin decimales (`655` por `655,00`).

### Tablas

| Lector | Tablas encontradas | Celdas exactas | Parciales | Similitud |
| --- | --- | --- | --- | --- |
| `ocr` | 6 de 8 | 24 | 0 | 0,449 |
| `vlm-4b` | 8 de 8 | 72 | 18 | 0,954 |
| `vlm-8b` | 8 de 8 | 62 | 8 | 0,847 |
| `anchored-4b` | 8 de 8 | 72 | 18 | 0,954 |
| `anchored-8b` | 8 de 8 | 61 | 8 | 0,843 |

El 4B encuentra las 90 celdas: 72 exactas y las 18 del número de pedido, cortadas en la pantalla.

### Coste

| Lector | Segundos | Por captura | Captura más lenta | Tokens de entrada | Tokens de salida | Errores | Memoria de vídeo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ocr` | 13,7 | 0,18 | 0,22 | — | — | 0 | — |
| `vlm-4b` | 495,0 | 6,60 | 12,5 | 171.525 | 12.395 | 0 | 4,32 GB (todo en la GPU) |
| `vlm-8b` | 1.481,0 | 19,75 | 48,5 | 171.525 | 13.618 | 0 | 6,94 GB (5,41 en la GPU) |
| `anchored-4b` | 530,0 | 7,07 | 16,1 | 181.802 | 13.526 | 0 | 4,32 GB (todo en la GPU) |
| `anchored-8b` | 1.702,3 | 22,70 | 171,6 | 181.802 | 16.023 | 1 | 6,94 GB (5,41 en la GPU) |

- Todos son locales y gratuitos.
- El 8B es unas 3 veces más lento que el 4B, porque parte del modelo se ejecuta en la CPU.
- El error de `anchored-8b` (`p2-v3-klm-2`, seq 22) es una respuesta que no terminó: llegó al máximo de 2.048 tokens (171,6 s) y no se pudo leer como JSON.

## Lectura de los fallos

### El anclaje al OCR empeora el elemento pulsado (20 y 18 frente a 53 y 59)

Es el resultado contrario al esperado por la literatura [lu2024omniparser, p. 5]. La causa está en las candidatas:

- **La marca del clic estropea el texto pulsado.** SnapProcess dibuja sobre el punto pulsado un anillo y una cruz rojos, y el anillo lleva un contorno blanco. El OCR corta la palabra por ahí o la lee mal. Ejemplos de candidatas en `anchored-4b`:
  - «Nue» por «Nuevo pedido»;
  - «Respon» por «Responder al cliente»;
  - «tock» por «Consultar stock»;
  - «Pedidos d» por «Pedidos de compra»;
  - «iscrepancia de importe», sin la D.
- **El modelo prefiere una candidata mala a responder libremente.** Cuando el texto esperado no estaba entre las candidatas, eligió una candidata en 37 de 49 clics. A veces es el trozo («Construcc»), otras una línea vecina: «Cancelar» por «Enviar» en los 4 correos.
- **Cuando la candidata buena existe, el anclaje funciona:** 17 y 18 exactos de 22.

Borrar la marca antes del OCR apenas lo arregla (ver «Borrar la marca del clic»): lo que la marca tapa ya no está en la captura.

### Barra de tareas: los iconos siguen sin resolverse

- **OCR:** no encuentra texto: 0 de 12.
- **`vlm-4b`:** 0 de 12. Nombra otra cosa siempre igual: «Importar» por Thunderbird, «Internet Explorer» por Edge y «Correos enviados» por Calc.
- **`vlm-8b`:** acierta los 4 de Thunderbird. En Edge y Calc da texto de la ventana: «Buscar», el remitente o «Correo enviado a …».
- **Calc:** la captura del clic en su icono aún muestra la aplicación anterior (capturas tardías, ADR-009), lo que no ayuda.

Coincide con la literatura: los iconos sin texto son el caso difícil [li2025screenspotpro, p. 7]. Como ya se vio en #29, la línea temporal da la aplicación siguiente, así que la fase 4 no necesita leer el icono.

### Texto: el VLM acierta casi todo y el 8B escribe mejor

`vlm-4b` falla 5 de 55 textos y `vlm-8b`, 3.

- **Alucinaciones semánticas del 4B** [shu2025semantichallu, p. 1]:
  - «Constructores Atlántico» por «Construcciones Atlántico» (2 veces);
  - «Registra recepción» por «Registrar reclamación»;
  - «Rechazoso» por «Reembolso».

  El 8B solo comete una: «Registra reclamación».
- **Captura tardía:** los dos leen «Consultando stock...» en P4. Es lo que se ve en la captura, que llega cuando el botón ya cambió de texto.
- **El correo del caso:** el 8B devuelve la línea entera con el remitente y el asunto (`p1-v3-klm-2`), en lugar del asunto solo.
- Errores de #29 como «Consular stock» o «Bandera de entrada» no aparecen ahora. No se puede atribuir solo al recorte: la referencia también cambió (`expect` en lugar de las notas).

### Celdas vacías de Calc

Los dos VLM aciertan 3 de 4. En P4 los dos responden «2026-11-20», el valor de la celda de encima.

### Tablas: el 4B lee la hoja entera y el 8B une dos columnas

- **El 4B** reconstruye las 8 tablas con todas sus filas y columnas.
- **El 8B falla en P2:** une el número de pedido cortado con la columna siguiente («PV-2026-031C02») y deja vacía la del cliente. Eso explica sus 4 valores no encontrados (`PV-2026-0316` y `C01`, en las dos sesiones de P2) y su similitud de tabla más baja.
- **El OCR** lee mal el texto pequeño de la hoja:
  - confunde letras: «RÇ-2026-0L» por «PC-2026-0131», «E-2026-0098» por «F-2026-0098»;
  - no ve los importes;
  - en 2 de 8 capturas no encuentra la fila de cabeceras.
- **Lectores anclados:** sus tablas son prácticamente las de su VLM (iguales con el 4B y una celda menos con el 8B). La sustitución por el texto del OCR solo se aplica a palabras (ADR-010), y en la hoja casi todo son códigos, fechas e importes.

Frente a #29, donde ningún intérprete encontró los 20 valores de Calc, leer la tabla como tabla los recupera con el VLM (16 exactos o equivalentes y 4 parciales con el 4B).

### OCR: rápido pero insuficiente sin la línea temporal

Sin el control de la fase 2 ni la captura anterior, el OCR solo acierta 10 de 71 elementos:

- deja vacíos varios elementos: «Carpetas locales», «Consultar stock», «Enviar»…;
- toma la línea vecina: «COMPRAS» por «Pedidos de compra», «Nombre» por «Construcciones Atlántico»;
- lee mal el texto bajo la cruz: «Registra k A», «Respon K».

Borrar la marca lo sube a 13 de 71. Para los valores del mini-ERP sigue bastando (10 de 10), como en #29.

## Borrar la marca del clic (`-clean`)

Se probó después de la primera ejecución, para comprobar si la marca era la causa de los fallos del anclaje.

**La marca** se midió en las capturas:

- un anillo de unos 19 px de radio y una cruz de ±25 px alrededor del clic, de rojo puro (255, 0, 0): los mismos 603 píxeles en cada clic;
- un contorno blanco de 2–3 px a cada lado del anillo. Sobre un fondo claro no se ve, pero borra igualmente las letras que hay debajo. Sobre un botón oscuro («Enviar») se ve como un aro blanco.

**Cómo se borra** (`snap2bpmn.reading.marker`):

- se marcan los píxeles rojos a menos de 25 px del clic y los blancos a menos de 3 px del anillo;
- cada uno toma la media de los primeros píxeles sin marcar en las cuatro direcciones, pesada por la inversa de la distancia;
- solo el OCR lee la imagen limpia. El VLM sigue recibiendo la marca, que le indica dónde se pulsó.

**Primera comprobación, solo con el OCR:** ¿en cuántos clics está el texto esperado entre las candidatas?

| Máscara | Clics con el texto entre las candidatas |
| --- | --- |
| Sin borrar | 22 de 71 |
| Solo el rojo | 23 |
| Rojo y contorno del anillo (la elegida) | 24 |
| Rojo y blanco junto a todo el trazo | 27 |

La última máscara no se eligió. Borra también las letras blancas junto a la cruz en los botones oscuros. Además, gana porque emborrona una zona mayor, no porque quite más marca. Elegirla habría sido ajustar con las sesiones de evaluación.

**Ejecución completa** de `ocr-clean` y `anchored-4b-clean`, con la máscara elegida:

| Lector | Elemento pulsado (exactos) | Similitud media | Candidatas con el texto | Valores | Celdas | s/captura |
| --- | --- | --- | --- | --- | --- | --- |
| `ocr` | 10/71 | 0,247 | — | 19 + 0 | 24 + 0 | 0,18 |
| `ocr-clean` | 13/71 | 0,411 | — | 19 + 0 | 24 + 0 | 0,20 |
| `anchored-4b` | 20/71 | 0,501 | 22 | 26 + 4 | 72 + 18 | 7,07 |
| `anchored-4b-clean` | 22/71 | 0,620 | 24 | 26 + 4 | 72 + 18 | 7,10 |
| `vlm-4b` (referencia) | 53/71 | 0,832 | — | 26 + 4 | 72 + 18 | 6,60 |

- **Mejora poco.** El anclaje gana 3 clics y pierde 1:
  - gana «Registrar factura de este pedido», «Discrepancia de importe» y «Reembolso»;
  - pierde «Entrega parcial», que el OCR lee ahora como «MYSntrega parcial».
- **La similitud sube más que los aciertos** (de 0,501 a 0,620): las candidatas se parecen más al texto, pero siguen sin ser exactas. Por ejemplo, «Nuevo padido», «Respon4cr cliente» o «Pedidos de91'ypra».
- **Lo que el contorno y los trazos tapan se pierde.** El anillo con su contorno ocupa una franja de unos 8 px. El relleno reconstruye el fondo, pero no las letras.
- **El resto de fallos no son de la marca:**
  - la línea vecina («Cancelar» por «Enviar»);
  - la captura tardía;
  - los iconos y las celdas vacías, sin texto que leer.
- Valores y tablas no cambian: el borrado solo afecta a una zona de 51 px alrededor del clic.
- `anchored-8b-clean` no se ejecutó: con el 4B la mejora no justifica la media hora del 8B.

## Corrección de la referencia

En la primera puntuación, las tablas se esperaban desde el clic en el icono de Calc. Pero la captura de ese clic aún muestra la aplicación anterior (comprobado a mano en P1, seq 20), así que se exigía una tabla que no estaba a la vista. Ahora se esperan en las capturas posteriores a ese clic. Se volvió a puntuar con `--rescore`, sin cambiar las lecturas.

## Limitaciones

- **Cifras optimistas:**
  - el recorte y el número de candidatas se fijaron antes de medir, pero la sustitución por el OCR (0,8, solo para palabras) y la etiqueta de encima en el OCR se ajustaron con capturas de P1, que también se evalúa (ADR-010);
  - la máscara de `-clean` se eligió viendo las candidatas de las cuatro sesiones. Se descartó la variante que más subía;
  - las reglas del OCR vienen de #29, ajustadas también sobre P1.

  Hay que repetir la medida con sesiones nuevas (#32).
- **Pocas sesiones:** 4 grabaciones de 3 procesos, y dos de ellas son de la misma traza. Las diferencias de pocos clics (59 frente a 53) no son concluyentes.
- **Una sola ejecución por lector:** con temperatura 0, las respuestas deberían repetirse, pero no se ha comprobado.
- **Referencia:** el texto esperado es el rótulo del control. Una lectura que nombra el mismo control de otra forma cuenta como fallo.

## Conclusiones provisionales

1. **Elemento pulsado:** el VLM solo, con la captura y el recorte, es lo mejor: 53 de 71 con el 4B y 59 con el 8B. El 8B escribe mejor y reconoce algún icono.
2. **El anclaje al OCR (2a) no sirve con estas capturas:** 20 y 18 de 71. Funciona cuando el texto pulsado está entre las candidatas (17–18 de 22), pero casi nunca lo está.
   - La marca del clic estropea justo ese texto.
   - Borrarla solo sube el 4B a 22, porque lo que tapa ya no se puede recuperar.
   - Para que el anclaje sirva, el OCR tendría que leer una captura sin marca. Eso depende de SnapProcess.
3. **Tablas:** el VLM de 4B las lee enteras (90 de 90 celdas, 72 exactas). Recupera los valores de Calc que #29 no veía, salvo lo que la pantalla corta. El 8B une columnas en P2.
4. **Coste:** el 4B tarda 6,6 s por captura y cabe en la GPU. El 8B tarda 19,8 s, no cabe entero en los 8 GB y mejora el elemento pulsado en 6 clics, pero lee peor las tablas.
5. **El OCR solo** queda para lo que ya hacía bien: los valores de los formularios web, en 0,18 s. Borrar la marca lo mejora poco (de 10 a 13 elementos).
