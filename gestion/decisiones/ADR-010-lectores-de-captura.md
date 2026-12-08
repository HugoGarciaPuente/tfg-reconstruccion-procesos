# ADR-010 · Comparación de lectores de captura con recorte

**Fecha:** 2026-12-08
**Estado:** aceptada (2026-12-08)
**Issue:** #31

## Contexto

En #29 (ADR-009), el OCR de Windows y `qwen3-vl:4b-instruct` leen bien los formularios del mini-ERP, pero tienen tres problemas (`banco/resultados/2026-12-07-interpretacion/informe.md`):

- **Tablas:** 0 de 20 valores en Calc. El modelo etiqueta → valor no representa filas.
- **Transcripción del VLM:** cambia palabras por otras reales y plausibles («Consular stock», «Bandera de entrada»).
- **OCR:** deja vacío el elemento pulsado o toma la línea vecina.

Antes de integrar nada en la fase 3, el estudiante quiere comparar lectores por separado:

- **Cinco configuraciones:**
  - solo OCR;
  - solo VLM 4B;
  - solo VLM 8B;
  - VLM 4B anclado al OCR (2a);
  - VLM 8B anclado al OCR (2a).
- **Recorte:** todas usan un recorte alrededor del clic, no necesariamente solo.
- **Independientes de la línea temporal:** cada lector recibe solo la captura y el punto del clic, sin aplicación, ventana, control ni teclas.

## Estado del arte

- **Lo pequeño se percibe mal, y recortar ayuda.**
  - El acierto de los modelos multimodales baja cuando lo preguntado ocupa poco en la imagen [zhang2025vicrop, p. 4].
  - Dar un recorte de la zona, además de la imagen entera, lo mejora sin entrenar [zhang2025vicrop, pp. 7 y 9].
  - En pantallas de alta resolución, los elementos ocupan de media el 0,07 % de la captura, y reducir la zona de búsqueda sube el acierto del 18,9 % al 48,1 % [li2025screenspotpro, pp. 1–2 y 5].
  - En nuestro caso no hay que adivinar la zona: es el punto del clic.
- **Elegir es más fiable que transcribir.**
  - Con marcas numeradas sobre regiones, el modelo responde con la marca en lugar de dar coordenadas o describir [yang2023som, pp. 1–2].
  - OmniParser combina OCR y marcas en pantallas. Añadir a la petición el texto de cada caja sube el acierto al elegir la caja del 70,5 % al 93,8 %, y sin ese texto el acierto cae cuando hay muchas cajas [lu2024omniparser, p. 5].
  - En documentos, dar al modelo el texto del OCR junto a la imagen mejora a solo imagen [borchmann2024gpt4doc, p. 2].
- **Los errores del VLM tienen nombre: «alucinación semántica».** Ante texto ambiguo, el modelo genera respuestas plausibles por su significado pero visualmente incorrectas [shu2025semantichallu, p. 1].
- **Tablas:** la extracción tiene tres subtareas [smock2022pubtables, p. 1]:
  - detectar la tabla;
  - reconocer filas, columnas y celdas;
  - asociar cada valor a su cabecera.

  Los sistemas actuales encadenan OCR, detección de celdas y reconocimiento de la estructura [cui2025paddleocr3, pp. 9–10].
- **Modelos:**
  - Según sus autores, el 8B supera al 4B en OCR (OCRBench, 896 frente a 881) pero no en localizar elementos de interfaz (ScreenSpot Pro, 54,6 frente a 59,5) [qwen2025qwen3vl, p. 18].
  - Los iconos sin texto son el caso difícil: 4,0 % frente a 28,1 % del texto en el mejor modelo de ScreenSpot-Pro [li2025screenspotpro, p. 7].
- **Métrica de texto:** la comparación habitual es 1 − distancia de edición normalizada [cui2025paddleocr3, p. 1].

## Decisión

**Entrada común:** la captura y el punto del clic. Nada de la línea temporal.

**Recorte:** 640 × 360 px a resolución completa (un tercio del ancho de las capturas de 1.920 px), centrado en el clic y desplazado hacia dentro si toca un borde. El clic va marcado con una cruz en el recorte y en la imagen entera.

**Las cinco configuraciones:**

| Configuración | Qué recibe | Quién pone el texto |
| --- | --- | --- |
| `ocr` | OCR de la captura entera, y OCR del recorte ampliado al doble para el elemento pulsado | El OCR |
| `vlm-4b` | Captura entera a 1.280 px y recorte a resolución completa | El VLM |
| `vlm-8b` | Lo mismo con `qwen3-vl:8b-instruct` | El VLM |
| `anchored-4b` (2a) | Lo de `vlm-4b`, más las líneas del OCR del recorte, numeradas sobre la imagen y con su texto en la petición (hasta 15, las más cercanas al clic) | El OCR: el VLM elige un número. Si no encaja ninguna, puede responder libremente y queda marcado |
| `anchored-8b` (2a) | Lo mismo con el 8B | Igual |

**Salida de cada lector, por captura:**

- **`screen`:** título de la pantalla.
- **`target`:** texto y tipo del elemento pulsado, más su procedencia en 2a (número elegido o texto libre).
- **`fields`:** pares etiqueta → valor.
- **`tables`:** cabeceras y filas de cada tabla visible.
  - `ocr`: se reconstruyen agrupando las líneas del OCR en filas y columnas alineadas.
  - VLM: las devuelve el modelo.
  - 2a: el VLM da la estructura y el texto de cada celda se cambia por el texto del OCR más parecido de la pantalla, si lo hay.

**Referencia ampliada:**

- **Texto esperado de cada clic en las trazas** (`expect`), con su tipo (`text` o `icon`, como ScreenSpot-Pro). Hay que comprobar que el reproductor ignora la clave nueva.
- **Tablas esperadas:** la hoja del caso (`proceso.json`, `sheet`) más la fila tecleada según la traza. Se esperan en las capturas posteriores al clic en el icono de Calc hasta el final (ver «Notas de implementación»).
- **Valores esperados a la vista:** cada valor tecleado debe aparecer en la captura siguiente, en un campo o en una celda.

**Métricas por configuración:**

- **Elemento pulsado:** acierto exacto (normalizado) y similitud media de caracteres, por separado para texto e iconos.
- **Valores a la vista:** proporción de valores tecleados encontrados en la captura siguiente. Números y fechas se comparan como valores (`655` = `655,00`), y lo que se ve cortado cuenta como parcial.
- **Tablas:** si se detecta la tabla, cabeceras correctas y proporción de celdas esperadas encontradas en su fila y columna (exactas y por similitud).
- **Coste:** segundos por captura, tokens, errores y memoria de vídeo usada (lo que da Ollama).

**Sesiones:** las 4 grabadas de P1, P2 y P4. Las cifras serán optimistas hasta repetirlas con sesiones nuevas (#32).

## Notas de implementación

Ajustes hechos al implementar, después de probar los lectores con cuatro capturas de P1 (2026-12-08). Como P1 también se evalúa, son ajustes sobre una sesión de evaluación:

- **Código:**
  - `snap2bpmn.reading`: los lectores;
  - `snap2bpmn.bench.reading`: la evaluación.
- **Trazas:** el texto esperado de cada clic va en la clave `expect`, generada por `snap2bpmn.bench.traces`. El reproductor lee las acciones con `get` e ignora las claves que no conoce.
- **Sustitución por el texto del OCR en 2a:** solo se aplica a textos con más letras que cifras, y a partir de una similitud de 0,8.
  - En la primera prueba, con 0,75 y para todo texto, empeoraba lo que el VLM había leído bien en Calc: «F-2026-0098» pasaba a «E-2026-0098», y una fecha pasaba a otra fecha de la tabla.
  - La alucinación semántica afecta a palabras [shu2025semantichallu, p. 1]. En códigos, fechas e importes, un carácter es toda la diferencia, y el OCR lee tan mal como el modelo el texto pequeño de una hoja.
- **OCR, elemento pulsado:** si no hay ninguna línea bajo el clic, se toma la etiqueta justo encima. Es el caso de una caja de texto cuyos bordes tapa la cruz del clic.
- **Tablas del OCR:** en las filas, cada palabra va a su columna por separado, porque en una hoja las celdas vecinas se tocan. Las palabras solo se agrupan en la fila de cabeceras.
- **Inicio de las tablas esperadas:** la captura del clic en el icono de Calc aún muestra la aplicación anterior (comprobado en P1, seq 20). Al principio se esperaba la tabla también en esa captura; se corrigió y se volvió a puntuar sin repetir las lecturas (`--rescore`).
- **Memoria del 8B:** con el contexto de 8.192, Ollama carga 6,9 GB, de los que 5,4 GB van a la GPU y el resto a la CPU.

## Resultados

Detalle en `banco/resultados/2026-12-08-lectores/informe.md` (75 capturas, 71 clics, 30 valores tecleados y 90 celdas de tabla):

| Configuración | Elemento pulsado (exactos) | Valores (exactos o equivalentes + parciales) | Celdas (exactas + parciales) | s/captura |
| --- | --- | --- | --- | --- |
| `ocr` | 10/71 | 19 + 0 | 24 + 0 | 0,18 |
| `vlm-4b` | 53/71 | 26 + 4 | 72 + 18 | 6,60 |
| `vlm-8b` | 59/71 | 24 + 2 | 62 + 8 | 19,75 |
| `anchored-4b` | 20/71 | 26 + 4 | 72 + 18 | 7,07 |
| `anchored-8b` | 18/71 | 24 + 2 | 61 + 8 | 22,70 |

- **El anclaje no funciona con estas capturas.** El texto esperado solo estaba entre las candidatas en 22 de 71 clics, porque la marca que dibuja SnapProcess estropea el texto pulsado. Con la candidata buena disponible, acierta 17 (4B) y 18 (8B) de 22.
- **Borrar la marca antes del OCR (`-clean`) apenas ayuda:** `ocr`, de 10 a 13; `anchored-4b`, de 20 a 22 (24 clics con el texto entre las candidatas).
  - La marca es un anillo y una cruz rojos, y el anillo lleva un contorno blanco de 2–3 px. Lo que tapan se pierde.
  - La máscara se eligió viendo las candidatas de las cuatro sesiones. Se descartó una variante que subía a 27 porque borraba letras blancas junto a la cruz.
  - `anchored-8b-clean` no se ejecutó.
- **El VLM lee las tablas como tablas.** Con el 4B se encuentran las 90 celdas; las 18 parciales son el número de pedido, cortado en la pantalla. El 8B une dos columnas en P2.
- **Los iconos de la barra de tareas** siguen sin resolverse: 0 de 12 con el 4B y 4 de 12 con el 8B.

## Lector elegido

**Decisión del estudiante (2026-12-08): `vlm-4b` es el único lector.** Se integrará en la fase 3 junto a la línea temporal.

- **Por qué:**
  - acierta casi todo el texto pulsado (50 de 55);
  - lee las tablas de Calc enteras (90 de 90 celdas, 72 exactas);
  - tarda 6,6 s por captura y cabe entero en la GPU.
- **Descartados:**
  - El 8B gana 6 clics en el elemento pulsado, pero es 3 veces más lento, no cabe en los 8 GB y lee peor las tablas.
  - El anclaje (2a) no funciona mientras las capturas lleven la marca del clic, ni siquiera borrándola.
  - El OCR solo acierta los valores de los formularios web, que el VLM también recupera (26 + 4 de 30 valores, los 10 del mini-ERP incluidos).
- **El código de los demás lectores se queda** en `snap2bpmn.reading`, para repetir la comparación con sesiones nuevas (#32).

## Consecuencias

- **Es un experimento, no la fase 3.** El lector ganador se integrará después, junto a la línea temporal (#33 para las tablas).
- **Coste:** las configuraciones 2a llaman al OCR y al VLM en cada captura. El 8B irá justo en los 8 GB de VRAM; si no cabe entero en la GPU, se anota.
- **Elegir entre candidatas no arregla lo que el OCR no ve.** Si la línea buena no está entre las candidatas, la 2a no puede acertar. Por eso se mide también cuántas veces el texto esperado estaba entre las candidatas.
- **El recorte y el número de candidatas son parámetros.** Se fijan antes de medir y no se ajustan con las sesiones de evaluación.
