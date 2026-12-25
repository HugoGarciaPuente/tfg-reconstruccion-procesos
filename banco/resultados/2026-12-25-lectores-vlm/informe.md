# Comparación de modelos VLM locales de 2026 frente a `vlm-4b`

**Fecha:** 2026-12-25
**Pregunta:** usando exactamente el mismo método que en la comparación de lectores de ADR-010 (`banco/resultados/2026-12-08-lectores/`), ¿alguno de los modelos de visión locales compactos publicados en 2026 supera a `qwen3-vl:4b-instruct` (`vlm-4b`) en elemento pulsado, valores tecleados, tablas y coste sobre una GPU de 8 GB?

## Montaje

- Diseño: el mismo protocolo de ADR-010 (formato `snap2bpmn-reading/1`), sin línea temporal: cada lector recibe únicamente la captura entera escalada a 1.280 px de ancho y el recorte de 640 × 360 px a resolución completa centrado en el punto del clic (con la marca roja de SnapProcess).
- Parámetros comunes en Ollama (`0.40.22`): temperatura `0`, contexto `num_ctx = 8192`, respuesta máxima `num_predict = 2048`, razonamiento desactivado (`think = false`) y salida JSON forzada mediante el mismo esquema (`format`). Al finalizar cada lector se registra `video_memory` (`/api/ps`) y se descarga el modelo (`keep_alive = 0`) para que el siguiente arranque con la GPU limpia.
- Ejecución, desde `codigo/`:
  - `uv run python -m snap2bpmn.bench.reading --reader vlm-lfm3-2b vlm-qwen35-4b vlm-finerich-4b vlm-qwen35-4b-q8 vlm-gemma4-e4b vlm-qwen35-9b --summary -o ../banco/resultados/2026-12-25-lectores-vlm`
- Ficheros en esta carpeta:
  - `<sesión>.<lector>.json`: lecturas por captura;
  - `resultados-<lector>.json`: cifras detalladas por sesión y lector;
  - `resultados.json`: resumen agregado de los seis modelos nuevos. **Las cifras de los seis candidatos salen de ahí**; las de `vlm-4b` y `vlm-8b` se toman directamente de `banco/resultados/2026-12-08-lectores/resultados.json`.
- **Sesiones:** las mismas 4 grabaciones sintéticas con traza de referencia (`2026-12-07-p1-v3-klm-2`, `2026-12-07-p2-v3-klm`, `2026-12-07-p2-v3-klm-2`, `2026-12-07-p4-v2-klm-2`): 75 capturas, 71 clics con captura (55 textos, 12 iconos, 4 celdas), 30 valores tecleados (10 en el mini-ERP y 20 en Calc) y 8 capturas con tabla de Calc (90 celdas). No se emplea ninguna sesión humana confidencial (R13).
- **Equipo:** portátil del proyecto (RTX 5050 Laptop, 8.151 MiB de VRAM, 16 GB de RAM).

| Lector | Modelo en Ollama | Peso en disco | Notas |
| --- | --- | --- | --- |
| `vlm-4b` *(línea base)* | `qwen3-vl:4b-instruct` | 3,3 GB | Lector elegido en ADR-010/011 (Q4_K_M) |
| `vlm-8b` *(referencia)* | `qwen3-vl:8b-instruct` | 6,2 GB | Descartado en ADR-010 por desbordar 8 GB |
| `vlm-qwen35-4b` | `qwen3.5:4b` | 3,3 GB | Qwen3.5 4,66B multimodal nativo (Q4_K_M, Gated DeltaNet) |
| `vlm-qwen35-4b-q8` | `qwen3.5:4b-q8_0` | 5,2 GB | Mismo modelo a 8 bits (`Q8_0`) para comprobar impacto de cuantización |
| `vlm-qwen35-9b` | `qwen3.5:9b` | 6,6 GB | Qwen3.5 9,65B (Q4_K_M, Gated DeltaNet con menor KV cache) |
| `vlm-finerich-4b` | `hf.co/bartowski/finerich_4B-GGUF:Q4_K_M` | 3,4 GB | Post-entrenamiento de `Qwen3-VL-4B` para texto fino y tablas (inclusionAI, dic. 2026) |
| `vlm-lfm3-2b` | `lfm3-vl:latest` | 1,5 GB | Liquid AI LFM3-VL 1,92B (oct. 2026) |
| `vlm-gemma4-e4b` | `gemma4:e4b-it-qat` | 6,1 GB | Google Gemma 4 E4B QAT 4-bit (4,5B efectivos / 8B con embeddings; texto+imagen+audio) |

*(Modelos como `Karti-Small-VL-4B` o `Granite Vision 5.0 4B` quedaron fuera de esta ronda por no disponer todavía de empaquetado GGUF/Ollama).*

## Resultados

### Resumen

| Lector | Elemento pulsado (exactos) | Similitud media | Valores (exactos o equiv. + parciales) | Celdas de tabla (exactas + parciales) | Similitud de tabla | s/captura |
| --- | --- | --- | --- | --- | --- | --- |
| `vlm-4b` *(línea base)* | 53/71 | 0,832 | **26 + 4 de 30** | **72 + 18 de 90** | **0,954** | 6,60 |
| `vlm-8b` *(referencia)* | **59/71** | **0,873** | 24 + 2 de 30 | 62 + 8 de 90 | 0,847 | 19,75 |
| `vlm-finerich-4b` | 53/71 | 0,829 | 24 + 4 de 30 | 38 + 10 de 90 | 0,464 | 6,87 |
| `vlm-qwen35-9b` | 43/71 | 0,637 | 24 + 2 de 30 | 67 + 14 de 90 | 0,925 | 12,56 |
| `vlm-qwen35-4b` | 41/71 | 0,680 | 25 + 3 de 30 | 56 + 12 de 90 | 0,802 | 6,95 |
| `vlm-qwen35-4b-q8` | 39/71 | 0,644 | 26 + 3 de 30 | 48 + 11 de 90 | 0,722 | 8,22 |
| `vlm-lfm3-2b` | 40/71 | 0,738 | 17 + 2 de 30 | 38 + 6 de 90 | 0,701 | **3,52** |
| `vlm-gemma4-e4b` | 25/71 | 0,602 | 13 + 2 de 30 | 26 + 2 de 90 | 0,528 | 5,66 |

### Elemento pulsado, por tipo

| Lector | Texto (55) | Similitud texto | Icono (12) | Celda (4) |
| --- | --- | --- | --- | --- |
| `vlm-4b` *(línea base)* | 50 | — | 0 | 3 |
| `vlm-8b` *(referencia)* | **52** | — | **4** | 3 |
| `vlm-finerich-4b` | 50 | **0,980** | 0 | 3 |
| `vlm-qwen35-9b` | 41 | 0,781 | 0 | 2 |
| `vlm-qwen35-4b` | 38 | 0,782 | 0 | 3 |
| `vlm-qwen35-4b-q8` | 36 | 0,744 | 0 | 3 |
| `vlm-lfm3-2b` | 40 | 0,924 | 0 | 0 |
| `vlm-gemma4-e4b` | 25 | 0,745 | 0 | 0 |

### Valores tecleados

| Lector | Mini-ERP (10) | Calc: exactos o equiv. (20) | Calc: parciales | Calc: no encontrados |
| --- | --- | --- | --- | --- |
| `vlm-4b` *(línea base)* | **10** | **16** | 4 | **0** |
| `vlm-8b` *(referencia)* | **10** | 14 | 2 | 4 |
| `vlm-finerich-4b` | 8 | **16** | 4 | **0** |
| `vlm-qwen35-4b-q8` | **10** | **16** | 3 | 1 |
| `vlm-qwen35-4b` | **10** | 15 | 3 | 2 |
| `vlm-qwen35-9b` | **10** | 14 | 2 | 4 |
| `vlm-lfm3-2b` | 9 | 8 | 2 | 10 |
| `vlm-gemma4-e4b` | 5 | 8 | 0 | 12 |

### Tablas

| Lector | Tablas encontradas (8) | Celdas exactas (90) | Parciales | Similitud |
| --- | --- | --- | --- | --- |
| `vlm-4b` *(línea base)* | **8** | **72** | 18 | **0,954** |
| `vlm-8b` *(referencia)* | **8** | 62 | 8 | 0,847 |
| `vlm-qwen35-9b` | **8** | 67 | 14 | 0,925 |
| `vlm-qwen35-4b` | 7 | 56 | 12 | 0,802 |
| `vlm-qwen35-4b-q8` | 6 | 48 | 11 | 0,722 |
| `vlm-finerich-4b` | 4 | 38 | 10 | 0,464 |
| `vlm-lfm3-2b` | **8** | 38 | 6 | 0,701 |
| `vlm-gemma4-e4b` | 6 | 26 | 2 | 0,528 |

### Coste

| Lector | Segundos | Por captura | Captura más lenta | Tokens entrada | Tokens salida | Errores | Memoria de vídeo (GPU / total) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `vlm-4b` *(línea base)* | 495,0 | 6,60 | 12,5 | 171.525 | 12.395 | 0 | 4,32 / 4,32 GB (100 % GPU) |
| `vlm-8b` *(referencia)* | 1.481,0 | 19,75 | 48,5 | 171.525 | 13.618 | 0 | 5,41 / 6,94 GB (78 % GPU) |
| `vlm-lfm3-2b` | **264,3** | **3,52** | **6,8** | 90.375 | 10.627 | 0 | **1,64 / 1,64 GB** (100 % GPU) |
| `vlm-gemma4-e4b` | 424,6 | 5,66 | 14,7 | 40.875 | 14.813 | 0 | 3,16 / 3,16 GB (100 % GPU) |
| `vlm-finerich-4b` | 515,4 | 6,87 | 13,7 | 171.525 | 11.422 | 0 | 4,42 / 4,42 GB (100 % GPU) |
| `vlm-qwen35-4b` | 521,4 | 6,95 | 13,6 | 90.750 | 18.025 | 0 | 3,36 / 3,36 GB (100 % GPU) |
| `vlm-qwen35-4b-q8` | 616,7 | 8,22 | 19,1 | 90.750 | 18.867 | 0 | 5,11 / 5,11 GB (100 % GPU) |
| `vlm-qwen35-9b` | 941,7 | 12,56 | 26,1 | 90.750 | 20.296 | 0 | 5,60 / 6,39 GB (88 % GPU) |

Todos son locales y gratuitos, y los seis completaron las 75 capturas con **0 errores de JSON**.

## Lectura de los fallos

### 1. Familia `Qwen3.5` (4B, 4B-Q8 y 9B): cajas de entrada vacías y compresión visual

- **Causa principal de la caída en elemento pulsado:** en los clics sobre cajas de texto vacías (`Buscar por número o proveedor`, `Número de factura`, `Importe (€)`, `Buscar por nombre o NIF`, `Artículo (código)`, `Cantidad`), los tres modelos devuelven cadena vacía `""` de forma sistemática (7 veces en `4b`, 9 en `4b-q8` y 9 en `9b`, frente a 0 en `vlm-finerich-4b` y `vlm-4b`). En modo `think = false`, ignoran la regla secundaria del prompt (*«for an input field, its label»*) y transcriben literalmente el interior vacío bajo la cruz.
- **Compresión de tokens visuales:** `Qwen3.5` codifica las dos imágenes en 1.210 tokens (90.750 en total) frente a los 2.287 de `Qwen3-VL` (171.525). Eso reduce el consumo de memoria, pero introduce ruido en texto pequeño bajo la cruz roja (`Consultar stock` → «ConsHearstock» en `4b`, «ConsuHarstock» en `4b-q8`) y errores de dígito en Calc (`PO-1187` → «PG-1187», `TR-0982` → «TR-9882» en `9b`).
- **Cuantización `Q8_0` frente a `Q4_K_M`:** pasar `Qwen3.5-4B` a 8 bits (5,11 GB, 100 % en GPU) no mejoró ni el elemento pulsado (39 frente a 41) ni las tablas (48 + 11 frente a 56 + 12), solo sumó 1 valor exacto en Calc a cambio de un 18 % más de tiempo (8,22 s frente a 6,95 s).
- **`Qwen3.5-9B` en 8 GB:** gracias a Gated DeltaNet ocupa 6,39 GB en total con 5,60 GB en GPU (88 % GPU frente al 78 % de `qwen3-vl:8b`), lo que rebaja la latencia de 19,75 s a **12,56 s/captura** y lo coloca segundo en tablas (8/8, 67 + 14 celdas, similitud 0,925), pero sin alcanzar a `vlm-4b`.

### 2. `FineRich-4B`: empate en clics y matiz importante en tablas

- **Elemento pulsado:** iguala exactamente a `vlm-4b` (53/71, 50/55 textos con similitud media **0,980** y 3/4 celdas). Comete esencialmente los mismos 5 fallos de texto que `vlm-4b` (`Constructores Atlántico` ×2, `Registra recepción`, `Consultar stock...` por captura tardía y `Reemplazo` en lugar de `Reembolso`).
- **Por qué puntúa solo 4/8 tablas (38 + 10 celdas) pese a recuperar 16 + 4 de 20 valores de Calc:** al inspeccionar las lecturas brutas (`p1-v3-klm-2` seq 21, `p4-v2-klm-2` seq 18, etc.), `FineRich-4B` **sí transcribe la tabla completa**, pero coloca las letras de columna de Calc (`['A', 'B', 'C', 'D', 'E']`) en `headers` y deja los encabezados reales (`['Fecha', 'Factura', ...]`) como primera fila de `rows`. Como `score_table()` empareja cabeceras solo contra `headers`, esas 4 capturas puntúan 0 en tabla aunque sus celdas sí cuenten para los valores tecleados.
- **Mini-ERP (8/10):** omite las dos cajas de búsqueda (`Atlantico` en P2 y `Tambre` en P4) al emitir `fields`.

### 3. `LFM3-VL-2B`: frontera de velocidad/VRAM con techo de capacidad en español

- Con solo 1,64 GB de VRAM y **3,52 s/captura** (casi el doble de rápido que `vlm-4b`), detecta las 8/8 tablas y no produce ningún error de JSON.
- Sin embargo, en modo sin razonamiento (`think = false`) comete alucinaciones semánticas frecuentes en español sobre texto tapado por la cruz (*«Pedidos de aprova»*, *«Nuevo Dado»*, *«Añadir una»*, *«Explicar»* por *«Enviar»*, e incluso una «е» cirílica en *«importе»*), falla las 4 referencias de celda (0/4) y solo acierta 38 + 6 de 90 celdas en Calc.

### 4. `Gemma 4 E4B`: codificador visual demasiado agresivo para capturas de escritorio

- Usa solo **545 tokens de entrada** para ambas imágenes (40.875 en total), el menor presupuesto visual de toda la comparativa.
- Como consecuencia, recorta letras y dígitos de forma habitual (*«Fatura TR-092»*, *«PC-20143»*, *«Carpeta locales»*, *«Construct»*), quedándose en 25/71 elementos pulsados, 13 + 2 valores y 26 + 2 celdas de tabla (similitud 0,528). Su interés principal quedaría reservado a pruebas futuras con entrada conjunta de **imagen + voz**, no a lectura densa de solo imagen.

## Limitaciones

- **Mismo subconjunto reducido de sesiones sintéticas:** 4 grabaciones de 3 procesos (con P2 repetido), heredando las limitaciones de `2026-12-08-lectores`.
- **Prompt y evaluación sin adaptar a cada familia:** los modelos se evaluaron con exactamente el mismo prompt, el mismo esquema JSON y `think = false` que `vlm-4b`. Queda por explorar si `Qwen3.5` en modo con razonamiento o con un prompt más explícito sobre cajas vacías cerraría la brecha, y cómo se comportan estos modelos en sesiones humanas reales (con interfaces densas como bandejas de correo).
- **Una sola ejecución por modelo** a temperatura 0.

## Conclusiones provisionales

1. **No hay motivo para sustituir todavía a `qwen3-vl:4b-instruct` (`vlm-4b`) como lector por defecto de la fase 3:** sigue liderando de forma conjunta en valores (30/30), tablas (90/90 celdas, similitud 0,954) y equilibrio acierto/tiempo (53/71 en 6,60 s, 100 % GPU).
2. **Los avances en benchmarks públicos generales de 2026 no se trasladan automáticamente a lectura estructurada de interfaces en español sin razonamiento:** el presupuesto de tokens visuales (`~2.287` en `Qwen3-VL` frente a `~1.210` en `Qwen3.5`/`LFM3` y `~545` en `Gemma 4 E4B`) y el comportamiento de modelos entrenados *thinking-first* cuando se fuerza `think = false` pesan más que la generación del modelo.
3. **Los seis lectores quedan registrados como opciones en `snap2bpmn.reading`** para repetir el benchmarking sobre las sesiones humanas reales anotadas (#46) y construir la frontera coste–acierto de la memoria (con `vlm-lfm3-2b` como extremo rápido de 1,6 GB, `vlm-4b` y `vlm-finerich-4b` en la gama 4B, y `vlm-qwen35-9b` / `vlm-8b` en el techo de 8 GB VRAM).
