# Interpretación de las capturas de la fase 3 (#29)

**Fecha:** 2026-12-07 (análisis de fallos: 2026-12-08)
**Pregunta:** ¿qué leen de las capturas el OCR de Windows con reglas y un modelo de visión local, cuánto aciertan con el elemento pulsado y con los valores tecleados, y cuánto tardan?

## Montaje

- Diseño y formato: ADR-009 (`snap2bpmn-interpretation/1`).
- Código: PR #30 (commit `ade1231` en `main`). La ADR-011 retiró después estos intérpretes: el comando de abajo solo funciona en ese commit.
- Ejecución: `python -m snap2bpmn.bench.interpretation --interpreter ocr vlm -o banco/resultados/2026-12-07-interpretacion`.
  - Escribe la interpretación de cada sesión (`<sesión>.<intérprete>.json`) y las cifras (`resultados.json`). Las cifras de este informe salen de ese fichero.
- **Intérpretes:**
  - `ocr`: `windows-ocr:es-ES` más las reglas de posición del ADR-009.
  - `vlm`: `qwen3-vl:4b-instruct` en Ollama. Imagen a 1.280 px, temperatura 0, contexto de 8.192 tokens y respuesta de 2.048 como máximo.
- **Sesiones:** las 4 grabaciones de P1, P2 y P4 con traza de referencia: `p1-v3-klm-2`, `p2-v3-klm`, `p2-v3-klm-2` y `p4-v2-klm-2` (75 capturas).
- **Referencia:**
  - valores tecleados: el texto de cada escritura en la traza;
  - elemento pulsado: la nota de cada clic en la traza. Es orientativa (ver «Lectura de los fallos»).
- **Equipo:** el portátil del proyecto (RTX 5050 de 8 GB), con el modelo entero en la GPU.
  - Se ejecutó en primer plano. Una ejecución anterior se descartó porque el portátil se suspendió a mitad y falseó los tiempos (un clic de P1 midió 29.732 s).

## Resultados

### Valores tecleados

| Aplicación | Valores | OCR exactos | VLM exactos |
| --- | --- | --- | --- |
| Mini-ERP en Edge (`msedge`) | 10 | 10 | 10 |
| LibreOffice Calc (`soffice.bin`) | 20 | 0 | 0 |
| **Total** | **30** | **10** | **10** |

Contando sin mayúsculas, tildes ni espacios, las cifras no cambian.

### Elemento pulsado

| Aplicación | Clics | OCR | VLM |
| --- | --- | --- | --- |
| Barra de tareas (`explorer`) | 12 | 0 | 0 |
| Thunderbird | 12 | 8 | 7 |
| Mini-ERP en Edge (`msedge`) | 43 | 14 | 31 |
| LibreOffice Calc (`soffice.bin`) | 4 | 0 | 0 |
| **Total** | **71** | **22** | **49** |

- El OCR deja el elemento vacío en 28 de los 71 clics.
- El VLM siempre responde algo: 0 vacíos.

### Por sesión

| Sesión | Tecleados (OCR / VLM) | Pulsados (OCR / VLM) | Capturas | Segundos (OCR / VLM) |
| --- | --- | --- | --- | --- |
| `p1-v3-klm-2` | 3/8 / 3/8 | 5/17 / 10/17 | 18 | 3,9 / 102,7 |
| `p2-v3-klm` | 3/8 / 3/8 | 7/19 / 11/19 | 20 | 4,0 / 102,7 |
| `p2-v3-klm-2` | 3/8 / 3/8 | 7/19 / 11/19 | 20 | 4,0 / 104,5 |
| `p4-v2-klm-2` | 1/6 / 1/6 | 3/16 / 6/16 | 17 | 3,4 / 98,9 |

### Coste

| Intérprete | Segundos | Por captura | Tokens de entrada | Tokens de salida | Errores |
| --- | --- | --- | --- | --- | --- |
| OCR | 15,3 | 0,2 | — | — | 0 |
| VLM | 408,8 | 5,45 | 89.371 | 12.786 | 0 |

Los dos son locales y gratuitos. El VLM es unas 27 veces más lento por captura.

## Lectura de los fallos

### Calc: 0 de 20 en los dos intérpretes

- **Una sola captura después de teclear.** En Calc se teclea la fila entera con tabuladores, sin clics entre medias. La única captura posterior es la del clic que para la grabación (`recorder_stop`).
- **La fila sí se ve.** Se revisó a mano esa captura en P1 (seq 32). La fila 4 nueva está a la vista, y la ventana de SnapProcess no la tapa.
- **El modelo de campos no sirve para tablas.** El formato lee pares etiqueta → valor. En la hoja, las etiquetas son las cabeceras de columna y se repiten en cada fila. Por eso no hay un campo con un valor nuevo que asignar a cada escritura.
  - VLM: en el clic de la celda A4 (seq 21) lee las filas 2 y 3 como campos con etiquetas repetidas. En la captura final no devuelve ningún campo.
  - OCR: une dos celdas contiguas (lee `2026-12-0918-0982` en lugar de `2026-12-09`) y no encuentra las demás.
- **Ni una lectura perfecta daría el valor exacto.** En la captura de P1:
  - el pedido se ve cortado por la columna (`PC-2026-014▸` en lugar de `PC-2026-0143`);
  - el importe se ve con formato numérico (`655` en lugar de `655,00`).
  Lo tecleado en una hoja de cálculo no siempre se puede recuperar de la imagen.

### Barra de tareas: 0 de 12

Los iconos de la barra de tareas no tienen texto.

- El OCR no encuentra ninguna línea bajo el clic.
- El VLM nombra otra cosa: «Buscar», «Importar», la hora o texto de la ventana que hay detrás.
- La línea temporal ya da la aplicación siguiente. La fase 4 no necesita leer el icono.

### Mini-ERP: el VLM duplica al OCR (31 frente a 14 de 43)

**OCR:** sus fallos son de tres clases.

- **Vacíos** en botones y entradas de menú: «Registrar factura de este pedido», «Clientes», «Responder al cliente»…
- **La línea vecina** en lugar del elemento: «Bandeja de salida» por «Pedidos de compra», «Estado» por la plantilla, el total del pedido por «Confirmar entrega parcial».
  - Casa con la captura tardía: llega 50–80 ms después del clic y ya muestra la pantalla siguiente (ADR-009). La búsqueda en la captura anterior no lo arregla en estos clics.
- **Texto ilegible** en tres botones de P4: «Consult;n e stock..», «Ree. u -)lso», «Responõl cliente».

**VLM:** sus fallos son de dos clases.

- **Errores de transcripción** del modelo de 4B:
  - «Consular stock» por «Consultar stock» (dos veces);
  - «Responsar al cliente»;
  - «Registra recepción» por «Registrar reclamación»;
  - «PV-2026-3305» por «PV-2026-0305»;
  - «Bandera de entrada» y «Constructores Atlántico» (dos veces), que el OCR lee bien.
- **Respuestas que parecen correctas pero no casan con la nota:**
  - el cuadro de búsqueda, leído por su texto de ayuda («Buscar por número o proveedor»): 4 clics (el OCR hace lo mismo en 3);
  - el correo del caso, leído por su asunto: 4 clics;
  - la primera celda vacía, leída como «A4»: 3 clics (en P4 respondió «2026-11-20», que no lo es).

Esas 11 respuestas se marcaron a mano; no son una cifra medida. Indican que la comparación con las notas es aproximada y que la referencia debe dar el texto esperado de cada clic, no una descripción.

## Conclusiones provisionales

1. **Formularios web:** los dos intérpretes recuperan todos los valores tecleados (10 de 10). Basta con el OCR, que es 27 veces más rápido.
2. **Elemento pulsado:** conviene el VLM (49 frente a 22 de 71), pero escribe mal algunos nombres. Una combinación razonable es usar el nombre del control cuando la fase 2 lo da como fiable, y el VLM en los demás casos.
3. **Tablas:** quedan fuera del modelo de campos (0 de 20).
   - Arreglarlo exige leer filas y celdas, no pares etiqueta → valor.
   - Aun así, algunos valores no se ven enteros en la captura.
   - Lo tecleado en hojas de cálculo debería tomarse de otra fuente (la voz o el fichero guardado) o darse por desconocido.
4. **Optimismo de las cifras del OCR:** sus reglas se ajustaron mirando la sesión de P1, que también se evalúa. Hay que repetir la medida con sesiones nuevas.
5. **Referencia del banco:** las trazas deberían guardar el texto esperado de cada clic, para medir el elemento pulsado sin revisar a mano.
