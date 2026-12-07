# ADR-007 · Línea temporal de eventos (fase 2)

**Fecha:** 2026-12-07
**Estado:** aceptada
**Issue:** #20

## Contexto

El ADR-004 deja la sesión de SnapProcess tal cual en la fase 1 y pospone a la fase 2 el formato propio de la línea temporal. Según el concepto, la fase 2:

- integra eventos, capturas y voz en una línea temporal única, independiente de la versión del cliente;
- enlaza cada evento con su evidencia;
- marca el ruido sin borrarlo [vanderaalst2016, p. 153, GL10–GL11];
- oculta los secretos antes de que nada llegue a un modelo externo [vanderaalst2016, p. 153, GL12].

Las rarezas que hay que resolver son tres:

- textos traducidos en `Button` (`"Izquierdo"`, `"Rueda abajo"`, `"Actividad de teclado"`);
- la pista de voz no empieza en `Audio.Started` (ADR-002: unos 0,43 s más tarde y con una deriva del 0,4 %, en una sola medición);
- el control registrado puede faltar o ser de otro momento. En el mini-ERP acierta en 14 de 31 clics, y casi nunca en los que cambian de pantalla (`banco/resultados/2026-12-07-minierp-sandbox/informe.md`).

## Alternativas

**Formato**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. JSON propio** | Sencillo y legible; recoge todo lo que necesitan las fases 3 y 4 | Hay que añadir después la exportación a un estándar |
| B. OCEL 2.0 | Estándar centrado en objetos | En la fase 2 aún no se conocen los objetos de negocio (salen de la fase 3) |
| C. XES | Estándar clásico (IEEE 1849) | Exige una noción de caso, que tampoco existe en la fase 2: una sesión no es un caso |

**Voz**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Corrección fija del ADR-002 | Corrige el desfase medido | Solo hay una medición |
| **B. Sin corrección** | No depende de una medición única | Error de algo menos de un segundo en sesiones de 1–2 min |
| C. Estimar el desfase en cada sesión | Lo más preciso | Solo funciona en las sesiones con referencia; más trabajo |

**Secretos**

| Alternativa | A favor | En contra |
| --- | --- | --- |
| **A. Texto ahora; imagen en la fase 3** | Cubre ya los textos de la sesión; las capturas que pueden mostrar un secreto quedan marcadas | Las capturas no se tapan hasta que haya OCR |
| B. Texto e imagen ahora | Más completo | Exige instalar OCR ya |
| C. Solo marcar | Lo más sencillo | No oculta nada |

## Decisión

El estudiante elige **formato A, voz B y secretos A**.

**Formato `snap2bpmn-timeline/1`:** un JSON por sesión, generado con `snap2bpmn.preparation`, con una cabecera `session` y una lista `events` en el orden de SnapProcess. Ejemplo completo en `banco/resultados/2026-12-07-linea-temporal/ejemplo-p1-v3.json`.

| Campo | Contenido |
| --- | --- |
| `seq`, `id` | Número y identificador del paso en SnapProcess (procedencia) |
| `t`, `duration`, `time` | Segundos desde el inicio de la sesión, duración (escritura y atajos) y hora original |
| `kind` | `click`, `scroll`, `typing` o `key` |
| `button`, `direction`, `keys` | Códigos estables: `left`/`right`/`middle`; `up`/`down`; teclas en minúsculas (`tab`, `enter`, `escape`, `ctrl+v`) |
| `position` | Punto del clic en la pantalla grabada |
| `app`, `window` | Proceso y título de la ventana pulsada (en un clic) o de la que tiene el foco (en el teclado) |
| `control` | Nombre, rol, identificador, rectángulo y ruta de antecesores del control registrado |
| `control_quality` | `named`, `unnamed`, `stale` o `missing` (abajo); vacío en el teclado |
| `evidence` | Captura y su instante; tramo de la pista de voz; texto OCR del cliente si lo hay |
| `injected`, `client_masked`, `client_errors` | Marcas del cliente: entrada inyectada, captura ocultada por el cliente, errores con código (`uia_busy`, `uia_timeout`, `other`) |
| `noise` | Vacío, `recorder` (entrada en la ventana de SnapProcess) o `recorder_stop` (último clic, en la barra de tareas, para parar) |
| `sensitive`, `redactions` | La captura puede mostrar un secreto; qué campos se taparon y de qué tipo |

**Reglas:**

1. **Códigos estables:** una tabla traduce los textos del cliente. Un valor desconocido detiene la conversión (`UnknownClientValue`) hasta que se revise la tabla, igual que la ingesta con una versión desconocida (ADR-004).
2. **Calidad del control:**
   - `missing`: no hay control.
   - `stale`: en una página web (Chromium), el control es de otra página distinta de la que había en la ventana al hacer clic, o ni siquiera es del navegador. Se leyó después del cambio de pantalla. El nombre puede coincidir, como en un enlace del menú que sigue en su sitio.
   - `unnamed`: control sin nombre, o la página entera.
   - `named`: control con nombre sin señales de ser de otro momento.

   En los 31 clics etiquetados del mini-ERP, 11 de los 12 `named` son correctos. Los fallos se quedan casi todos en `stale` o `missing`. El único que se escapa es un botón que se convierte en un aviso en el mismo sitio.
3. **Voz sin corrección:** la pista se sitúa con `Audio.Started` tal cual (`alignment: "none"`). Cada evento recibe un tramo de la pista: desde el final del evento anterior hasta el final del suyo. Así recoge lo que se dijo justo antes y durante la acción. Los tramos se reparten la pista entera, sin huecos ni solapes. La fase 3 compensa el desfase.
4. **Ruido:** se marca, nunca se borra. Por ahora solo la entrada a la propia grabadora. Las demás clases de ruido (clics ajenos al proceso) necesitan interpretar la pantalla y quedan para las fases 3 y 4.
5. **Secretos en el texto:** en títulos de ventana, nombres de control y texto OCR se tapan con `[secret:<tipo>]`:
   - JWT, `Bearer`, claves de API, contraseñas y parámetros secretos en URL;
   - IBAN, comprobando su dígito de control;
   - tarjetas, comprobando la fórmula de Luhn;
   - cadenas largas con aspecto aleatorio (mayúsculas, minúsculas y cifras).

   Los datos de negocio (nombres, correos, importes) no son secretos. Lo que se escribe después de pulsar un campo de contraseña se marca como `sensitive`, igual que cualquier evento con algo tapado. Sus capturas no deben llegar a un modelo externo hasta que la fase 3 las tape.

## Consecuencias

- Las fases 3 y 4 leen solo la línea temporal. La decisión del ADR-004 será acertada si no necesitan `session.json`.
- La línea temporal de las 14 sesiones grabadas del manifiesto se genera sin valores desconocidos. En las 9 sesiones con referencia del reproductor, cada acción tiene su evento (salvo `Ctrl+A`, que SnapProcess no registra) y el único evento sobrante es el clic para parar, marcado como ruido (pruebas en `codigo/tests/test_timeline_recorded.py`).
- Sin corrección del audio, cada frase de la sesión con voz cae en el tramo de la acción que la sigue (comprobado en la prueba). Si en sesiones más largas el error crece, se revisará la decisión de la voz.
- La exportación a un estándar (OCEL 2.0 o XES) queda para la fase 4, cuando haya casos y objetos de negocio.
- Queda pendiente tapar los secretos en las capturas (fase 3, con OCR).
