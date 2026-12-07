# Procesos candidatos para el banco de pruebas

**Issue:** #7 · **Estado:** elegidos P1, P2 y P4 para empezar (ADR-005, 2026-12-07). La elección es provisional.

Cinco procesos de oficina candidatos. Para cada uno se dan el objetivo, las aplicaciones, las variantes, las decisiones de negocio con su condición y las fricciones. Al final se valora cada candidato. Los términos (caso, variante, decisión de negocio, fricción…) tienen el significado de `investigacion/concepto-general.md`.

## Condiciones de partida

Salen de los ADR ya aceptados y del concepto:

- **Aplicaciones (ADR-003):** el núcleo de cada proceso es el mini-ERP web (#16) en Edge. Thunderbird interviene al principio (el correo que inicia el caso) y Calc al final (el registro en una hoja). Las respuestas por correo se hacen desde el mini-ERP, para no ampliar el papel de Thunderbird.
- **Grabación (ADR-001):** el reproductor no puede usar `Ctrl+A`, y por ahora no escribe tildes ni `ñ`. Los valores con esos caracteres se eligen de listas en el mini-ERP, o el texto escrito se redacta sin ellos hasta tener otro método de escritura.
- **Datos:** todos ficticios (empresas, NIF, importes), definidos en `procesos/<proceso>/datos/`.
- **Decisiones:** su condición depende de datos que se ven en pantalla. Es el caso que las capturas pueden resolver y los eventos no [martinezrojas2024, p. 2].
- **Fricciones:** de los tipos del concepto: esperas, búsquedas, datos copiados entre aplicaciones o reintroducidos, idas y vueltas entre pantallas y errores corregidos. Como el agente no duda ni se equivoca, se introducen desde el guion.
- **Casos:** cada proceso admite sesiones con varios casos seguidos, por ejemplo tres correos en la misma sesión. Así se pone a prueba la delimitación de casos, que es el problema central con registros de interfaz sin identificador de caso [leno2020segment, p. 2].

## Resumen

| # | Proceso | Objeto de negocio | Variantes | Decisiones | Pantallas del mini-ERP |
| --- | --- | --- | --- | --- | --- |
| P1 | Registro de facturas de proveedor | Factura | 4 | 3 | Pedidos de compra, facturas |
| P2 | Tramitación de pedidos de cliente | Pedido de cliente | 4 | 3 | Clientes, artículos y stock, pedidos |
| P3 | Revisión de notas de gastos | Nota de gastos | 4 | 3 | Notas de gastos, política de gastos |
| P4 | Reclamaciones y devoluciones | Reclamación | 4 | 3 | Pedidos, clientes, reclamaciones |
| P5 | Alta y actualización de proveedores | Proveedor | 4 | 2 | Proveedores |

---

## P1 · Registro de facturas de proveedor

- **Objetivo:** registrar en el ERP las facturas que llegan por correo y dejarlas listas para el pago.
- **Aplicaciones:** Thunderbird (correo con los datos de la factura) → mini-ERP (buscar el pedido de compra y registrar la factura) → Calc (hoja de facturas pendientes de pago).
- **Flujo base:** abrir el correo → buscar el pedido de compra → comparar importes → registrar la factura → anotarla en la hoja.
- **Variantes:**
  1. La factura cuadra con el pedido y no supera el umbral: registro directo.
  2. Supera el umbral: queda pendiente de aprobación.
  3. El importe no coincide con el pedido: se registra una incidencia y se responde al proveedor.
  4. No hay pedido de compra: se rechaza.
- **Decisiones:**
  - importe > 1.000 € → aprobación;
  - importe de la factura ≠ importe del pedido → incidencia;
  - no existe el pedido → rechazo.
- **Fricciones:**
  - datos copiados del correo al ERP (número, proveedor, importe);
  - búsqueda del pedido en el listado;
  - ida y vuelta entre el correo y el ERP para comprobar el importe;
  - error corregido: importe mal escrito y rectificado.
- **Qué aporta cada entrada:**
  - **eventos:** pantallas y controles pulsados, pero no los importes;
  - **imagen:** los importes y el umbral, es decir, la condición de las decisiones;
  - **voz:** puede explicar una excepción que no se ve, como «lo apruebo directamente, es un proveedor habitual».
- **Ya probado:** el formulario de facturas de los spikes y la prueba limitada del 2026-12-04 (correo → formulario → hoja) son una versión mínima de este proceso.

## P2 · Tramitación de pedidos de cliente

- **Objetivo:** convertir el pedido que el cliente envía por correo en un pedido confirmado.
- **Aplicaciones:** Thunderbird (correo con artículos y cantidades) → mini-ERP (cliente, stock, pedido, respuesta) → Calc (registro de pedidos).
- **Flujo base:** abrir el correo → buscar el cliente → crear el pedido con sus líneas → comprobar el stock → confirmar y responder → anotarlo en la hoja.
- **Variantes:**
  1. Cliente conocido y con stock suficiente.
  2. Cliente nuevo: se da de alta antes de crear el pedido.
  3. Stock insuficiente: entrega parcial y resto pendiente.
  4. Límite de crédito superado: el pedido queda bloqueado hasta el pago anticipado.
- **Decisiones:**
  - el cliente no existe → alta;
  - stock < cantidad pedida → entrega parcial;
  - deuda pendiente + importe del pedido > límite de crédito → bloqueo.
- **Fricciones:**
  - búsqueda del cliente;
  - idas y vueltas entre el pedido y la ficha de stock;
  - datos copiados del correo (artículos y cantidades);
  - espera: la consulta de stock tarda unos segundos, simulada por el mini-ERP.
- **Qué aporta cada entrada:**
  - **eventos:** muchas acciones repetidas (una por línea), lo que pone a prueba la agrupación en actividades;
  - **imagen:** stock, cantidades y límite de crédito;
  - **voz:** puede justificar una entrega parcial pactada por teléfono.

## P3 · Revisión de notas de gastos

- **Objetivo:** revisar las notas de gastos que envían los empleados y aprobar su reembolso.
- **Aplicaciones:** Thunderbird (aviso de una nota nueva) → mini-ERP (nota con sus líneas y la política de gastos) → Calc (reembolsos aprobados).
- **Flujo base:** abrir el aviso → abrir la nota → revisar cada línea contra la política → aprobar → anotar el reembolso.
- **Variantes:**
  1. Todo correcto: aprobación.
  2. Falta un justificante: se pide al empleado y la nota queda en espera.
  3. Una línea supera el límite: se ajusta al límite.
  4. Total alto: pasa a aprobación del responsable.
- **Decisiones:**
  - importe de una comida > límite diario de la política → ajuste;
  - línea sin justificante → petición al empleado;
  - total de la nota > 500 € → aprobación del responsable.
- **Fricciones:**
  - idas y vueltas entre la nota y la pantalla de la política;
  - importes reintroducidos al ajustar;
  - error corregido: línea aprobada por error y rectificada.
- **Qué aporta cada entrada:**
  - **eventos:** distinguen bien las pantallas, pero no los importes;
  - **imagen:** importes y límites;
  - **voz:** puede explicar por qué se acepta un gasto fuera de la política.

## P4 · Reclamaciones y devoluciones de clientes

- **Objetivo:** resolver las reclamaciones que llegan por correo.
- **Aplicaciones:** Thunderbird (correo de reclamación) → mini-ERP (pedido, cliente y resolución) → Calc (registro de devoluciones).
- **Flujo base:** abrir el correo → buscar el pedido → comprobar la fecha y el motivo → decidir → registrar la resolución y responder → anotarla en la hoja.
- **Variantes:**
  1. Sustitución del producto.
  2. Reembolso.
  3. Rechazo por estar fuera de plazo.
  4. Escalado a un responsable.
- **Decisiones:**
  - compra hace más de 30 días → rechazo;
  - producto defectuoso dentro de plazo → sustitución si hay stock y, si no, reembolso;
  - reembolso > 200 € → escalado.
- **Fricciones:**
  - búsqueda del pedido sin número, por el nombre del cliente;
  - idas y vueltas entre la reclamación, el pedido y el stock;
  - espera: la consulta de stock tarda unos segundos.
- **Qué aporta cada entrada:**
  - **eventos:** muestran la pantalla, pero no el motivo ni la fecha;
  - **imagen:** la fecha de compra y el motivo escrito en el correo;
  - **voz:** es donde más aporta, porque puede contradecir la regla visible, como en «es cliente habitual, se acepta fuera de plazo». Sin voz, esa variante parece un error.
- **Reutiliza** las pantallas de clientes, pedidos y stock de P2.

## P5 · Alta y actualización de proveedores

- **Objetivo:** mantener al día las fichas de proveedores a partir de las solicitudes que llegan por correo.
- **Aplicaciones:** Thunderbird (correo con los datos) → mini-ERP (buscar y crear o editar la ficha) → Calc (registro de cambios).
- **Flujo base:** abrir el correo → buscar el proveedor → crear la ficha → anotar el alta en la hoja.
- **Variantes:**
  1. Proveedor nuevo: alta.
  2. Ya existe: se actualiza la ficha.
  3. Datos incompletos: se piden por correo.
  4. Duplicado con otro nombre: se descarta el alta.
- **Decisiones:**
  - el NIF ya existe → actualizar en lugar de crear;
  - falta un dato obligatorio → pedirlo.
- **Fricciones:**
  - búsqueda con varios intentos;
  - muchos campos copiados del correo;
  - error corregido: el formulario rechaza un formato y se rectifica.
- **Qué aporta cada entrada:**
  - **eventos:** como casi todo es escritura, los eventos dicen poco (SnapProcess no guarda el texto escrito);
  - **imagen:** el valor escrito se deduce comparando capturas, así que pone a prueba esa parte de la fase 3;
  - **voz:** aporta poco.
- **Limitación:** es el proceso con más texto escrito, y por tanto el que más choca con la falta de tildes y `ñ` del reproductor.

---

## Valoración

| # | Facilidad de automatizar | Utilidad para comparar entradas | Comentario |
| --- | --- | --- | --- |
| P1 | **Alta**: dos pantallas, ya hay un prototipo | **Alta**: las decisiones dependen de importes visibles | Punto de partida natural |
| P2 | **Media**: tres pantallas y pedidos con varias líneas | **Alta**: muchas actividades y varias decisiones | Bueno para la agrupación en actividades y casos |
| P3 | **Alta**: dos pantallas | **Media-alta**: decisiones por importes; la voz explica excepciones | Proceso distinto de compras y ventas |
| P4 | **Media**: reutiliza P2 y añade las reclamaciones | **Alta**: el mejor para mostrar lo que aporta la voz | Depende de P2 para salir barato |
| P5 | **Alta**: una pantalla | **Media-baja**: pocas decisiones, mucho texto escrito | Útil sobre todo para probar la lectura de valores en las capturas |

## Combinaciones posibles

- **P1 + P2 + P4 (ciclo de compras y ventas):** comparten clientes, pedidos y stock, así que el mini-ERP crece poco con cada proceso. Cubre bien las tres entradas, porque P4 es el caso fuerte para la voz.
- **P1 + P2 + P3 + P4:** añade un proceso de otro ámbito (gastos) a cambio de dos pantallas más.
- **P1 + P3 + P5 (mínimo coste de construcción):** son las pantallas más sencillas, pero tienen menos decisiones y la voz aporta poco.

## Para decidir (estudiante)

1. ~~Qué 3 o 4 procesos entran en el banco.~~ **Decidido:** P1, P2 y P4 para empezar; se ampliarán o cambiarán tras probar el reconstructor (ADR-005).
2. Si cada proceso incluye una decisión que solo se explica con la voz. Esto concreta los niveles de narración del ADR-002 (punto 3).
3. Cuántos casos por sesión: uno, o varios seguidos para probar la delimitación de casos.
4. ~~Qué se envía a los tutores.~~ **Decidido:** no hace falta enviarles la propuesta.
