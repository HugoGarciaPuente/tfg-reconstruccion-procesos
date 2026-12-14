# ADR-005 · Procesos del banco de pruebas

**Fecha:** 2026-12-07
**Estado:** pendiente de revisar por ADR-013 (2026-12-14). El banco tendrá 4 o 5 procesos basados en procesos reales, los de las sesiones que proporcione el tutor. P1, P2 y P4 quedan para la simulación y el desarrollo mientras no se sepa si coinciden.
**Issue:** #7

## Contexto

El banco de pruebas necesita varios procesos de oficina, con variantes, decisiones de negocio y fricciones conocidas, para generar sesiones etiquetadas. Las pantallas del mini-ERP (#16) dependen de qué procesos se elijan (ADR-003). La propuesta con los cinco candidatos y su valoración está en `banco/procesos/candidatos.md`.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. P1 + P2 + P4 (facturas, pedidos y reclamaciones)** | Comparten clientes, pedidos y stock, así que el mini-ERP crece poco; cubren las tres entradas, con P4 como caso fuerte para la voz | Todo queda en el ámbito de compras y ventas |
| B. P1 + P2 + P3 + P4 | Añade un ámbito distinto (gastos) | Dos pantallas más y un cuarto guion antes de probar el reconstructor |
| C. P1 + P3 + P5 | Las pantallas más sencillas | Pocas decisiones; la voz aporta poco |

## Decisión

**Alternativa A** para empezar:

- P1 · Registro de facturas de proveedor;
- P2 · Tramitación de pedidos de cliente;
- P4 · Reclamaciones y devoluciones.

La elección es provisional. Cuando haya pruebas con el reconstructor de procesos, los procesos se podrán ampliar (por ejemplo con P3) o cambiar.

## Consecuencias

- El mini-ERP (#16) empieza con las pantallas de pedidos de compra, facturas, clientes, artículos y stock, pedidos y reclamaciones.
- Siguen abiertos dos puntos de `candidatos.md`: la decisión que solo explica la voz (ADR-002, punto 3) y cuántos casos hay por sesión. La propuesta no se envía a los tutores.
- Si se cambian los procesos después de grabar sesiones, habrá que rehacer guiones, trazas y diagramas de referencia. Conviene revisar esta elección pronto, con las primeras pruebas del reconstructor.
- La decisión será acertada si los tres procesos permiten ver diferencias entre los tipos de entrada (eventos, imagen y voz) en el banco.
