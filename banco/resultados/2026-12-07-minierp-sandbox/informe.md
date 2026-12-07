# Mini-ERP y casos de P1, P2 y P4 en Windows Sandbox (#16)

**Fecha:** 2026-12-07
**Pregunta:** ¿se completan los procesos P1, P2 y P4 en el mini-ERP dentro del Sandbox, reproducidos por el agente, y pasa cada sesión el control de calidad de ADR-001 (todas las acciones registradas, 0 px de error, `Dropped=0`)?

## Montaje

- **Mini-ERP:** página estática HTML + JS (`codigo/minierp/`), abierta en Edge en modo aplicación desde `file://`, sin red. Diseño en ADR-006.
- **Casos:** `python -m snap2bpmn.bench.cases <caso> <carpeta>` une `banco/procesos/erp-base.json` con los datos del caso y genera los datos del mini-ERP (`datos.js`), el correo del caso para Thunderbird (`Inbox`) y la hoja del proceso para Calc (`.fods`).
- **Sandbox:** `crear_wsb.ps1 -Caso <caso>` prepara el caso; el arranque copia el mini-ERP y la hoja al escritorio y abre Calc, Thunderbird, Edge y SnapProcess, en ese orden.
- **Trazas:** una por proceso, generadas con `python -m snap2bpmn.bench.traces` en `banco/procesos/<proceso>/trazas/`:

| Proceso | Variante | Acciones | Recorrido |
| --- | --- | --- | --- |
| P1 · Facturas | v3-incidencia | 34 | Correo → pedido PC-2026-0143 → factura TR-0982 de 655,00 € → «Registrar incidencia» → respuesta «Discrepancia de importe» → fila en Calc |
| P2 · Pedidos | v3-entrega-parcial | 37 | Correo → cliente Construcciones Atlántico → pedido de 6 × A-103 → «Consultar stock» (espera de 3 s; hay 4) → «Confirmar entrega parcial» → respuesta «Entrega parcial» → fila en Calc |
| P4 · Reclamaciones | v2-reembolso | 32 | Correo → pedido PV-2026-0305 → nueva reclamación → «Consultar stock» (espera; no hay) → «Reembolso» → respuesta «Reembolso» → fila en Calc |

- **Grabación:** `replay.py --pace klm --seed 1`. Antes, `act.py` pulsa «Grabar» y responde «No» a la pregunta de la voz; después, «Parar» y «Guardar». Comparación con `compare.py --offset 0 40`.

## Resultados

### Sesiones válidas

| Sesión | Grabación SnapProcess | Duración | Pasos | `Dropped` | Error en clics | Acciones sin paso | Resultado del proceso |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2026-12-07-p1-v3-klm-2` | «Grabación 2026-12-07 13-10» | 1 min 29 s | 32 (18 clics, 8 ráfagas, 6 teclas) | 0 | 0 px | ninguna | Factura TR-0982 en «Incidencia» (655,00 €), correo enviado y fila 4 en Calc |
| `2026-12-07-p2-v3-klm-2` | «Grabación 2026-12-07 13-16» | 1 min 35 s | 34 (20, 8, 6) | 0 | 0 px | ninguna | Pedido PV-2026-0316 en «Entrega parcial» (4 de 6 servidas), correo enviado y fila 4 en Calc |
| `2026-12-07-p4-v2-klm-2` | «Grabación 2026-12-07 13-13» | 1 min 24 s | 29 (17, 6, 6) | 0 | 0 px | ninguna | Reclamación RC-0022 con «Reembolso» de 119,00 €, correo enviado y fila 3 en Calc |

En las tres, `InputInjected=false` en todos los pasos. El único paso fuera de las ventanas de las acciones es el clic en SnapProcess para parar la grabación. Informes: `acciones-2026-12-07-<sesión>.md`.

**Cómo se comprobó el resultado del proceso:** en las capturas de SnapProcess, que muestran la pantalla en el momento de cada clic. La del clic en «Responder» enseña la ficha guardada con su estado; la del clic en la barra de tareas para ir a Calc, «Correos enviados»; y la del clic para parar, la hoja con la fila nueva.

### Primeras grabaciones: pasan el control de calidad, pero el proceso no se completa

Las primeras grabaciones de P1 y P4 (12:54 y 12:57) pasan el control de calidad igual que las válidas: todas las acciones registradas, 0 px y `Dropped=0`. Pero al revisar las capturas se ve que **el proceso no salió como dice el guion**:

- **P1:** la pantalla «Nueva factura de proveedor» aparece desplazada hacia abajo. El clic en «Número de factura» cae debajo del campo y los siguientes también fallan. La factura no se registra. El clic de «Enviar» cae en «Registrar» con el formulario vacío, que muestra los errores de validación. Solo la fila de Calc es correcta.
- **P4:** la pantalla «Nueva reclamación» también aparece desplazada. El clic en «Consultar stock» cae en «Sustitución», así que la reclamación se guarda como sustitución y la espera de stock no ocurre. Después el guion sigue en la ficha guardada: se envía la plantilla «Reembolso» y Calc recibe «Reembolso». El estado del ERP y el correo se contradicen.
- **P2** se completó bien: sus pantallas caben en la ventana.

**Causa:** al dibujar cada pantalla, el mini-ERP daba el foco a la zona principal (`view.focus()`). Si la pantalla es más alta que la ventana (713 px CSS), Edge la desplaza hasta 56 px CSS (70 px físicos) para mostrarla. Se reprodujo en el navegador con la misma ventana: `scrollY` pasa de 0 a 56. **Arreglo:** `focus({ preventScroll: true })` y `scrollTo(0, 0)` en cada pantalla. Con el arreglo, la simulación de las trazas en el navegador encuentra en cada punto el control esperado, y las tres grabaciones nuevas completan el proceso.

**Consecuencia para el banco:** el control de calidad de ADR-001 comprueba la captura, no el proceso. Hace falta comprobar también el resultado del caso, porque una sesión que pasa el control puede tener la variante equivocada (P4 habría quedado como «sustitución» en el ERP y «reembolso» en el correo y la hoja). Por ahora se comprueba a mano con las capturas.

Las sesiones fallidas se conservan en local como prueba del fallo y figuran en el manifiesto como no válidas. La primera de P2 es válida, pero se grabó con el mini-ERP anterior al arreglo.

### Desplegable sustituido por botones de opción

En el primer intento de P1 (12:32; informe `acciones-p1-v3-desplegable.md`), la plantilla de respuesta se elegía en un desplegable. La flecha abajo dentro de la lista abierta **no quedó registrada** (`key down` sin paso; 33 pasos, `Dropped=0`). Como SnapProcess no registra esa tecla, todas las elecciones del mini-ERP pasaron a ser botones de opción, cuyo clic sí queda registrado con su nombre (`RadioButton 'Discrepancia de importe'`). De ese intento queda solo la copia de recuperación de SnapProcess (`banco/sesiones/sandbox/SnapProcess/Recuperables/20261207-123240-Grabacion-a94076`), sin carpeta de sesión ni fila en el manifiesto.

### Nombre del control en Edge

Cada control del mini-ERP tiene un nombre accesible: su etiqueta o su texto. En las tres sesiones válidas hay 31 clics en Edge. SnapProcess registra el nombre esperado en 14:

| Tipo de clic | Correctos | Qué registra cuando falla |
| --- | --- | --- |
| No cambia de pantalla (campos, botones de opción, «Añadir línea», «Consultar stock») | 11 de 13 | Un buscador sin control; «Consultar stock» de P4 como `Text 'Consultando stock…'`, el aviso que aparece en su lugar |
| Cambia de pantalla (menú lateral, resultados de búsqueda, botones de acción, «Responder», «Enviar») | 3 de 18 | El elemento de la pantalla siguiente en ese punto: «Registrar factura de este pedido» como `Edit 'Número de factura'`, «Enviar» como `Document 'Correos enviados · Mini-ERP'` |

Por sesión: P1 4 de 10, P2 7 de 12 y P4 3 de 9. Los 3 aciertos con cambio de pantalla son los enlaces del menú lateral, que siguen en el mismo sitio en la pantalla siguiente.

**Lectura:** todo indica que SnapProcess consulta el control en el punto del clic cuando la pantalla ya ha cambiado, como se sospechaba en las pruebas del 2026-12-04. El mini-ERP espera 500 ms antes de cambiar de pantalla, y no basta. La captura del paso, en cambio, sí muestra la pantalla del momento del clic, con la marca en el botón pulsado. Detalles:

- En las primeras grabaciones de P1 y P4 hubo menos aciertos (2 de 10 y 2 de 9), pero esas cifras no sirven: varios clics no caían en el control que se pretendía pulsar.
- Una prueba de P4 con 1200 ms de espera dio los mismos nombres que con 500 ms. Pero tenía el mismo fallo de desplazamiento, así que no dice si una espera mayor ayudaría.
- Edge se abre con `--force-renderer-accessibility`, para que construya el árbol de accesibilidad desde el principio. No se ha medido su efecto por separado con las pantallas ya correctas.

En Thunderbird, los controles siguen saliendo como `Pane` o `Group` sin nombre, como el 2026-12-04. En Calc, la celda pulsada sale bien (`Custom 'A4'`) o sin control.

### Otras observaciones

- **Orden de la barra de tareas:** variaba entre arranques, porque SnapProcess podía abrirse antes que Edge. El arranque espera ahora a la ventana de Edge antes de lanzar SnapProcess. En las tres grabaciones válidas el orden fue el mismo: Calc, Thunderbird, Edge y SnapProcess.
- **Tiempos de arranque** (de `arranque.log`, tres arranques): Calc tarda entre 7,3 y 12,6 s en tener ventana, Thunderbird entre 3,1 y 3,9 s y Edge entre 3,4 y 3,6 s.
- **Primer plano:** justo después del arranque, la primera captura de `act.py` falla porque la ventana del Sandbox no queda en primer plano. Al reintentarla funciona.
- **Escritura:** el reproductor solo escribe letras sin tilde, cifras, espacio, coma, punto y guion (ADR-001). Por eso los casos evitan tildes, «ñ», «@» y «/» en lo que se teclea: el cliente nuevo de P2 se llama «Asesores Navia», el correo se escribe en dos campos (usuario y dominio), las fechas de Calc van en formato ISO y la traza de P4 es la de reembolso («Sustitución» lleva tilde).
- **Calc:** la fecha tecleada (`2026-12-09`) se convierte en fecha y se alinea a la derecha, mientras que las filas que trae la hoja son texto. El importe `655,00` se muestra como `655`. No afecta al proceso, pero la hoja queda con tipos mezclados.

## Conclusiones provisionales

1. **Los tres procesos se completan en el Sandbox** con el mini-ERP, reproducidos por el agente, y las tres sesiones pasan el control de calidad de ADR-001. Se cumple el criterio del issue #16.
2. **El control de calidad de la captura no basta:** dos sesiones lo pasaron con el proceso equivocado. Hay que comprobar también el resultado de cada caso. Por ahora se hace a mano con las capturas; conviene automatizarlo antes de grabar el banco completo.
3. **Pantallas fijas:** cada pantalla del mini-ERP debe empezar arriba del todo. Si no, las coordenadas de las trazas dejan de valer.
4. **El nombre del control no es fiable** en los clics que cambian de pantalla (3 de 18 correctos). El pipeline debe apoyarse en la captura (y en el OCR alrededor del punto del clic) para saber qué se pulsó, y la referencia (`acciones.jsonl` y la traza) debe ser la que lo diga en el banco.
5. **Fallos de SnapProcess** para comunicar a los tutores, junto con los ya conocidos: no registra la flecha abajo en una lista desplegable, y registra el control de la pantalla siguiente en vez del pulsado.
