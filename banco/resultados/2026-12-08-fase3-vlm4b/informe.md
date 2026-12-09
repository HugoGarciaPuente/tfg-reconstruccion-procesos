# Fase 3 con `vlm-4b` (#36)

**Fecha:** 2026-12-08
**Pregunta:** con `vlm-4b` integrado en la fase 3 (ADR-011), ¿qué se recupera de cada clic y de lo tecleado, y cómo queda frente a la fase 3 de #29?

## Montaje

- Diseño: ADR-011 (formato `snap2bpmn-interpretation/2`).
- Código: PR #37 (commit `52af790` en `main`).
- Ejecución, desde `codigo/`:
  - `python -m snap2bpmn.bench.interpretation -o ../banco/resultados/2026-12-08-fase3-vlm4b`
  - Escribe la interpretación de cada sesión (`<sesión>.json`) y las cifras (`resultados.json`). **Las cifras de este informe salen de ahí.**
- **Lector:** `vlm-4b` (`qwen3-vl:4b-instruct` en Ollama), con los mismos ajustes que en #31.
  - Recibe la captura entera a 1.280 px y el recorte de 640 × 360 px alrededor del clic. Nada más de la línea temporal.
  - Temperatura 0, contexto de 8.192 tokens y respuesta de 2.048 como máximo.
- **Sesiones:** las 4 grabaciones de P1, P2 y P4 con traza de referencia (75 capturas, 71 clics, 30 escrituras). `p2-v3-klm` y `p2-v3-klm-2` son dos grabaciones de la misma traza.
- **Referencia:** la de ADR-010 (texto esperado de cada clic, hoja del caso) más el texto de cada escritura en la traza.
- **Equipo:** el portátil del proyecto (RTX 5050 de 8 GB). El modelo cabe entero en la GPU (4,32 GB).

## Resultados

### Clics

Las lecturas son las mismas que las de `vlm-4b` en #31: los 71 elementos pulsados coinciden texto a texto. Era lo esperado con temperatura 0, y confirma que la integración no cambia el lector.

| Medida | Resultado |
| --- | --- |
| Elemento pulsado, exactos | 53 de 71 (texto 50 de 55, iconos 0 de 12, celdas 3 de 4) |
| Similitud media | 0,832 |
| Valores tecleados a la vista en la captura siguiente | 26 exactos o equivalentes y 4 parciales, de 30 |
| Tablas de Calc | 8 de 8 encontradas; 72 celdas exactas y 18 parciales, de 90 |

El análisis de los fallos está en `banco/resultados/2026-12-08-lectores/informe.md`.

### Lo tecleado (deducción comparando capturas)

| Aplicación | Escrituras | Exactas o equivalentes | Sin valor |
| --- | --- | --- | --- |
| Mini-ERP en Edge (`msedge`) | 10 | 10 | 0 |
| LibreOffice Calc (`soffice.bin`) | 20 | 0 | 20 |
| **Total** | **30** | **10** | **20** |

- **Mini-ERP:** las 10 escrituras salen con su campo y su valor. Por ejemplo, «Número de factura» → `TR-0982` e «Importe (€)» → `655,00`.
- **Calc:** las 20 quedan sin valor (`value: None`), no con un valor equivocado.
  - La deducción solo compara campos, y en la hoja los valores están en la tabla.
  - Los valores sí se ven en la tabla leída (16 exactos o equivalentes y 4 parciales). Unirlos con cada escritura es #33.

### Objetos de negocio

Se sacan de los textos leídos por su forma (ADR-011). En P1 salen 27 identificadores, 10 importes y 3 correos.

Entre los identificadores hay números de pedido cortados por la columna de Calc: `PC-2026-01` y `PC-2026-013`, además del completo `PC-2026-0143`. Completarlos con los vistos en otras capturas de la sesión es parte de #33.

### Coste

| Capturas | Segundos | Por captura | Captura más lenta | Tokens de entrada | Tokens de salida | Errores |
| --- | --- | --- | --- | --- | --- | --- |
| 75 | 488,3 | 6,51 | 13,1 | 171.525 | 12.395 | 0 |

Una sesión de 17–20 clics tarda unos 2 minutos.

## Frente a la fase 3 de #29

| Medida | #29 `ocr` | #29 `vlm` | #36 `vlm-4b` |
| --- | --- | --- | --- |
| Lo tecleado, mini-ERP | 10 de 10 | 10 de 10 | 10 de 10 |
| Lo tecleado, Calc | 0 de 20 | 0 de 20 | 0 de 20 (pendiente de #33) |
| Valores de Calc a la vista | — | — | 16 + 4 parciales de 20 |
| Tablas | No las lee | No las lee | 90 de 90 celdas (72 exactas) |
| Elemento pulsado | 22 de 71 * | 49 de 71 * | 53 de 71 |
| Segundos por captura | 0,2 | 5,45 | 6,51 |

\* En #29 el elemento pulsado se comparó con las notas de las trazas, a mano en parte. Desde #31 se compara con el texto esperado de cada clic, así que las cifras no son del todo comparables.

## Limitaciones

- **Las mismas 4 sesiones que en #31**, de 3 procesos, y dos de ellas de la misma traza. Faltan sesiones nuevas (#32).
- **La captura tardía:** el lector no mira la captura anterior, así que en los clics que cambian de pantalla puede leer ya la siguiente («Consultando stock...»).
- **Lo tecleado en tablas** no se recupera todavía (#33).

## Conclusiones provisionales

1. **La integración funciona:** la fase 3 da con `vlm-4b` las mismas lecturas que en la comparación, y añade lo tecleado y los objetos.
2. **Lo tecleado en formularios se mantiene** (10 de 10), y ahora además se leen las tablas.
3. **El siguiente paso es #33:** los valores de Calc ya están en la tabla leída. Falta asignarlos a cada escritura por la celda pulsada y los tabuladores, y completar los cortados.
