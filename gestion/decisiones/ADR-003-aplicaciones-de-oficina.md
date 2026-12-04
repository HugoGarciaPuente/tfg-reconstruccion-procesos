# ADR-003 · Aplicaciones de oficina para los guiones

**Fecha:** 2026-12-04
**Estado:** aceptada
**Issue:** #5

## Contexto

Los procesos del banco de pruebas deben ser de oficina, con variantes, decisiones de negocio y fricciones, por ejemplo copiar datos entre aplicaciones. Las aplicaciones tienen que cumplir cuatro condiciones:

- ser gratuitas;
- caber en el portátil (16 GB de RAM);
- funcionar dentro de Windows Sandbox, donde se graban las sesiones (ADR-001); el Sandbox no tiene red y empieza limpio en cada arranque;
- dar a SnapProcess información útil de cada clic.

Pruebas del 2026-12-04 (`banco/resultados/2026-12-04-aplicaciones-sandbox/informe.md`) con LibreOffice Calc 26.2.7 y Thunderbird 161.0:

- **Primer uso:** con perfiles preparados, ambas se abren en castellano y sin ventanas de primer uso. Thunderbird trabaja solo con «Carpetas locales», sin cuenta de correo ni red.
- **Instalación:** instalar con los MSI en cada arranque lleva unos 10 minutos. Preinstaladas en una carpeta compartida de solo lectura, el Sandbox está listo en 38 s.
- **Captura con varios clics seguidos** en Calc o Thunderbird (unos 3 s entre clics): la mitad de los clics se quedan sin control («consulta anterior ocupada») y algunos tienen el control de otro momento. En Edge pasa mucho menos.
- **Captura con papel limitado** (correo al principio, formulario de Edge en el centro, fila de Calc al final), en dos ejecuciones con el reproductor KLM:
  - todas las acciones de entrada quedan registradas, con 0 px de error;
  - los controles fallan en 2 de 11 y en 5 de 13 clics, y parte de esos fallos son del propio formulario de Edge.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Solo ofimática local (LibreOffice Calc y Thunderbird) | Aplicaciones reales y conocidas; sesiones heterogéneas | La información de control falla con varios clics seguidos; poco control sobre los datos y las pantallas |
| B. Solo una aplicación web hecha a medida (mini-ERP) en Edge | Control total de pantallas, datos, variantes y fricciones; la información de control llega bien | Un solo tipo de aplicación; menos realista que un proceso que cruza aplicaciones |
| C. ERP ligero de código abierto en Docker | Aplicación real y completa | Necesita red entre el Sandbox y Docker, consume mucha memoria y es difícil adaptarlo a los guiones |
| **D. Mixta: mini-ERP como núcleo, con Calc y Thunderbird en pocos pasos** | Control de lo esencial; procesos que cruzan aplicaciones; captura buena con el papel limitado | Hay que construir el mini-ERP; la parte de Calc y Thunderbird sigue limitada por los fallos de control |

## Decisión

1. **Alternativa D.** El núcleo de cada proceso es una aplicación web a medida (mini-ERP) que se abre en Edge dentro del Sandbox.
   - Se construye después de elegir los procesos (#7), porque sus pantallas dependen de ellos.
   - El formulario de facturas actual sirve de prueba mientras tanto.
2. **Papel limitado de Calc y Thunderbird.** Por ahora intervienen en pocos pasos: el correo que inicia el proceso al principio y la hoja de cálculo al final. El guion se ampliará cuando se pruebe el grueso del proyecto.
3. **Aplicaciones preinstaladas.**
   - `crear_wsb.ps1 -Preparar` las instala una vez, con el runtime de Visual C++ junto a LibreOffice.
   - `-Aplicaciones` las ejecuta desde `herramientas/apps/`, fuera de git.
   - Versiones fijas para que las sesiones sean repetibles:
     - LibreOffice 26.2.7, MSI x86-64, SHA-256 `480fecf759fc6393bd614fbf43753eb95a8198fc1a065d41b727e3b664cd1e59`;
     - Thunderbird 161.0, MSI, SHA-256 `1b22b6346c511ccbcf245961d37785be95c93d0479f7d3ab3900081cc8353a68`.
   - El Sandbox se queda en 4 GB de memoria y se cierra con `wsb stop`.
4. **Verdad de referencia.** Qué se pulsó lo dice la referencia del reproductor (`acciones.jsonl`), no el control que registra SnapProcess. Es el mismo criterio que el ADR-002 aplica a la voz.

## Consecuencias

- **Mini-ERP:** pasa a una issue propia del Sprint 1, después de #7.
- **Información de control:** en los pasos de Calc y Thunderbird, y en algunos de Edge (el desplegable), falta o es errónea. El pipeline no puede fiarse solo de ella y tendrá que apoyarse en la captura y el OCR. Esto afecta a la comparación «eventos» frente a «+imagen», y habrá que declararlo.
- **Tutores:** el control de otro momento parece un fallo de SnapProcess. Se comunicará a los tutores junto con `Ctrl+A` y `Audio.Started`.
- **Cambio de aplicaciones:** las trazas dependen de la disposición fija del Sandbox (ventana maximizada a 1920×1080, orden de la barra de tareas, perfiles preparados). Si cambian las aplicaciones o sus versiones, hay que recalibrar.
- **Cuándo será acertada:**
  - las sesiones con Calc y Thunderbird pasan el control de calidad del ADR-001: todas las acciones registradas, 0 px y `Dropped=0`;
  - el mini-ERP permite expresar las variantes, decisiones y fricciones de los procesos elegidos sin recurrir a más aplicaciones.
