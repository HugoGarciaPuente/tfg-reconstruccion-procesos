# ADR-006 · Mini-ERP para los procesos del banco

**Fecha:** 2026-12-07
**Estado:** aceptada (PR #24, fusionada el 2026-12-07). La tecnología, los datos y el alcance los eligió el estudiante el 2026-12-07. Desde ADR-013 (2026-12-14), el mini-ERP solo se usa en la simulación opcional, salvo que los procesos de las sesiones del tutor lo necesiten.
**Issue:** #16

## Contexto

Los guiones de P1, P2 y P4 (ADR-005) necesitan una aplicación de gestión donde registrar facturas, pedidos y reclamaciones (ADR-003). Debe:

- funcionar sin red dentro de Windows Sandbox y arrancar en pocos segundos;
- empezar cada ejecución con los datos de su caso, para que la variante quede fijada por los datos;
- tener pantallas fijas, porque las trazas pulsan en coordenadas (ADR-001);
- dar a SnapProcess el mejor nombre de control posible;
- poder usarse solo con lo que el reproductor sabe teclear: letras sin tilde, cifras, espacio, coma, punto y guion.

## Alternativas

**Tecnología**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. HTML + JS estático en Edge (`file://`)** | Sin servidor ni instalación; Edge ya está en el Sandbox; los controles HTML tienen nombre accesible | Sin base de datos: el estado vive en el navegador |
| B. Aplicación web con servidor local (Python) | Estado en el servidor, fácil de leer al terminar | Hay que instalar y arrancar Python en el Sandbox, que empieza limpio |
| C. ERP real de código abierto (Odoo, Dolibarr) | Realismo | Pesado para 4 GB de memoria; pantallas que no se controlan; muchas ventanas de primer uso |

**Datos**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Un fichero por ejecución** | Cada sesión empieza en un estado conocido; el caso se lee en un JSON | Hay que generar el fichero antes de cada arranque |
| B. Una base común que se modifica | Más parecido a una empresa real | El estado depende de las ejecuciones anteriores |

## Decisión

**Tecnología A y datos A, con los tres procesos a la vez** (elección del estudiante).

Detalles de diseño:

1. **Datos:** `banco/procesos/erp-base.json` tiene la empresa, los proveedores, los clientes, los artículos, los pedidos, las facturas, las reclamaciones y las plantillas de respuesta. Cada caso (`banco/procesos/<proceso>/datos/<variante>.json`) añade o cambia registros por clave, junto con el correo que lo inicia y el resultado esperado. `snap2bpmn.bench.cases` los une, comprueba las referencias y genera `datos.js` (una página en `file://` no puede leer un JSON), el correo para Thunderbird y la hoja del proceso para Calc. El mini-ERP guarda el estado en `localStorage` y lo reinicia si cambia el caso.
2. **El ERP no decide:** muestra los datos (importe del pedido, límite de crédito, stock, fecha de entrega) y el usuario elige el botón de acción. Así la decisión de negocio queda en la sesión.
3. **Fricciones:**
   - la consulta de stock tarda 3 s (espera);
   - el importe debe llevar coma decimal y, si no, se rechaza con un aviso (error corregido).
4. **Respuestas desde el ERP:** el correo de respuesta se envía desde el mini-ERP con plantillas, que se eligen con botones de opción. Así se evita escribir texto libre, con tildes que el reproductor no sabe teclear.
5. **Botones de opción en lugar de desplegables:** SnapProcess no registra la flecha abajo en una lista abierta, y el clic en un botón de opción queda registrado con su nombre.
6. **Nombres accesibles:** cada control tiene etiqueta o texto propio, y Edge se abre con `--force-renderer-accessibility`.
7. **Pantallas fijas:** cada pantalla empieza arriba del todo (`scrollTo(0, 0)`, foco sin desplazamiento). Edge se abre maximizado en modo aplicación, a 125 %, con un área de 1536 × 713 px CSS.
8. **Espera de 500 ms antes de cambiar de pantalla**, como en un ERP real. Se añadió para que SnapProcess leyera el control pulsado antes del cambio, pero no lo consigue (véase Consecuencias).
9. **Lo que se teclea en las trazas** evita tildes, «ñ», «@» y «/»:
   - el correo de un cliente nuevo se escribe en dos campos (usuario y dominio);
   - las fechas de Calc van en formato ISO;
   - en Calc se escriben códigos y no nombres.

## Consecuencias

- Los tres procesos se completan en el Sandbox y pasan el control de calidad de ADR-001 (`banco/resultados/2026-12-07-minierp-sandbox/informe.md`).
- **El nombre del control no es fiable** en los clics que cambian de pantalla: 3 de 18 correctos. SnapProcess registra el elemento de la pantalla siguiente. El banco debe tomar de la referencia qué se pulsó, y el pipeline apoyarse en la captura. Queda por probar si una espera mayor que 500 ms lo arregla, a costa de sesiones más lentas.
- **Las coordenadas dependen de la pantalla:** cualquier cambio de diseño en el mini-ERP obliga a revisar las trazas (`snap2bpmn.bench.traces`).
- **El resultado del caso se comprueba aparte:** el estado vive en el navegador del Sandbox y desaparece al cerrarlo. Por ahora se comprueba en las capturas. Antes de grabar el banco completo conviene automatizarlo.
- Para añadir procesos o variantes basta con datos nuevos y, si hacen falta, pantallas nuevas en `codigo/minierp/app.js`.
