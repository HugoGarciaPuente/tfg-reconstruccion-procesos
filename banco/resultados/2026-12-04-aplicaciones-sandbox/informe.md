# Aplicaciones de oficina en Windows Sandbox (#5)

**Fecha:** 2026-12-04
**Pregunta:** ¿se pueden usar LibreOffice Calc y Thunderbird en las sesiones del banco? En concreto: cuánto tarda en prepararlas el Sandbox (que empieza limpio en cada arranque), si salen ventanas de primer uso y qué registra SnapProcess de sus controles.

## Montaje

- Instaladores oficiales MSI, comprobados con su SHA-256: LibreOffice 26.2.7 (x86-64) y Thunderbird 161.0. Están en `herramientas/instaladores/`, fuera de git.
- `crear_wsb.ps1 -Aplicaciones`: en las primeras pruebas, el arranque los instala en silencio (`msiexec /qn`) antes de abrir el formulario y SnapProcess. Más tarde se usan preinstalados (véase «Aplicaciones preinstaladas»).
- Perfiles preparados (`codigo/spikes/sandbox/apps/`):
  - LibreOffice: sin consejo del día, sin aviso de primer uso, sin donaciones, sin buscar actualizaciones y sin recuperación de documentos.
  - Thunderbird: un perfil propio solo con «Carpetas locales» (sin cuenta de correo ni red) y un correo de prueba en la bandeja de entrada.
- Sesiones grabadas con `act.py`, paso a paso, con unos 3 s entre clics:
  - `Grabación 2026-12-04 11-01`: 16 pasos.
  - `Grabación 2026-12-04 11-03`: 14 pasos.

## Resultados

### Instalación (de `arranque.log`)

| Aplicación | `msiexec` | Duración |
| --- | --- | --- |
| LibreOffice 26.2.7 | 0 (correcto) | 423 s |
| Thunderbird 161.0 | 0 (correcto) | 151 s |

El escritorio tarda unos **10 minutos** en estar listo, frente a menos de un minuto sin aplicaciones. Durante la instalación se abrió una ventana vacía del Explorador de archivos; no se sabe cuál de los dos instaladores la abre.

### Primer uso

- **Calc** se abre en castellano y maximizado, sin consejo del día ni otras ventanas emergentes. Escribe por teclado simulado (`F-2026-0124`, Tab, `99,90`, Intro) y toma la coma como separador decimal (99,9).
- **Thunderbird** se abre en castellano directamente en «Carpetas locales», sin asistente de cuenta ni aviso de cliente predeterminado. El correo de prueba se ve bien, tildes y «ñ» incluidas.
- SnapProcess pregunta al pulsar «Grabar» si se quiere grabar también la voz. Hasta que se responde, la grabación no empieza. En la primera prueba no se respondió y las acciones se hicieron sin grabar. El guion debe incluir esa respuesta.

### Qué registra SnapProcess

En ambas sesiones, `Dropped=0`. Todos los clics, teclas especiales (Tab, Intro, Esc) y ráfagas de escritura quedan registrados con su aplicación (`soffice.bin`, `thunderbird`) y el título de la ventana.

Cuando la consulta de UI Automation llega a tiempo, la información del control es útil:

- **Calc:** la celda pulsada como `Custom 'B3'`, `'A6'` o `'D3'`, dentro de `Table: Hoja Hoja1`. También los menús (`MenuItem 'Datos'`).
- **Thunderbird:** controles de Gecko con su rama del árbol de carpetas (`TreeItem: Bandeja de entrada > TreeItem: Carpetas locales`). Los controles no tienen nombre propio.

Pero con unos 3 s entre clics, **uno de cada dos clics en estas aplicaciones se queda sin control**. Lo indica el error «UI Automation: consulta anterior ocupada; omitida para priorizar capturas».

| Sesión | Clics en Calc o Thunderbird | Sin control | Con un control que no corresponde |
| --- | --- | --- | --- |
| 11-01 | 7 | 4 | — |
| 11-03 | 10 | 5 | 2 |

En la sesión 11-03, dos clics tienen el control de **otro momento**:

- El paso 6 es un clic en la celda B4 de Calc, pero registra un control de Thunderbird («Bandeja de entrada»), que pasó a primer plano con el clic siguiente.
- El paso 8 es un clic en la lista de correos y registra la ventana «Papelera», que se abrió con el clic siguiente.

Parece que la consulta tarda más de 3 s, se resuelve cuando la pantalla ya ha cambiado y se busca el elemento en esa posición en la pantalla nueva. Es una hipótesis, sin medir directamente cuánto tarda la consulta.

Las ráfagas de escritura se registran como «Actividad de teclado», sin el texto ni el control, igual que en el formulario de Edge.

**Comparación con Edge** (sesiones del 2026-12-02): 1 de 12 clics sin control, y es el segundo clic de un doble clic (1 ms después del primero). Los clics estaban a una mediana de 5,1 s, así que la comparación no es exacta.

## Prueba limitada: correo → formulario → Calc

El estudiante decide que, por ahora, Calc y Thunderbird intervengan en pocos pasos: el correo al principio, el formulario en el centro y la hoja de cálculo al final. El guion se ampliará cuando se pruebe el grueso del proyecto.

**Traza:** `codigo/spikes/snapprocess_smoke/trace_apps.json`, 21 acciones.

1. Thunderbird: abrir el correo de la factura y leerlo (4 s).
2. Edge: rellenar el formulario (número, cliente, importe, notas) y pulsar «Registrar».
3. Calc: anotar el número y el importe en la fila 5.

**Grabación:**

- `replay.py --pace klm --seed 1` en el Sandbox. Referencia en `banco/sesiones/2026-12-04-apps-klm/`; grabación SnapProcess «Grabación 2026-12-04 11-29».
- La grabación se inició con `act.py`, que pulsó «Grabar» y respondió «No» a la pregunta de la voz.
- Comparación: `acciones-limitada.md` (`compare.py --offset 0 40`).

**Resultados:**

- **El proceso se completa:** el formulario muestra «Factura F-2026-0123 registrada (250,00 €)» y Calc tiene la fila nueva.
- **Captura completa:** las 18 acciones de entrada tienen su paso en SnapProcess. Hay 19 pasos en total (el último es el clic para parar la grabación), con `Dropped=0`, `InputInjected=false` en todos y 0 px de error en los 11 clics.
- **Controles:** 9 de 11 clics tienen el control correcto y ninguno da el error de consulta ocupada.
  - En Thunderbird, el correo pulsado sale como `DataItem 'Distribuciones Miño…'`.
  - En Calc, la celda sale como `Custom 'B5'` en `Hoja1`.
  - En Edge salen `ComboBox 'Cliente'`, `Edit 'Importe (€)'`, `Edit 'Notas'` y `Button 'Registrar'`.
- **Los 2 fallos son de Edge**, no de las aplicaciones nuevas, y ya aparecían en la sesión del 2026-12-02:
  - el primer clic en «Número de factura» queda como `Pane` genérico;
  - el clic en la opción «Distribuciones Miño» del desplegable queda como `Edit 'Importe (€)'`, el campo que está debajo cuando la lista se cierra.
- Con este diseño, cada clic en Calc o Thunderbird va justo después de un clic en la barra de tareas, cuya consulta es rápida. La consulta lenta tiene tiempo de terminar antes del clic siguiente. El problema de las pruebas anteriores aparece cuando hay varios clics seguidos dentro de la misma aplicación.

**Arreglo en `compare.py`:** la segunda ráfaga de escritura en Calc (`250,00`, justo después de Tab) se atribuía a la acción anterior. SnapProcess la fecha 53 ms antes de que el reproductor anote su inicio, así que caía dentro de la ventana de 1 s de la acción anterior. Ahora:

- una acción `type` solo se queda con más de una ráfaga si la siguiente empieza al menos 0,3 s antes de que la acción termine;
- una acción `key` se queda con un único paso, su `Hotkey` si existe.

Los informes del 2026-12-02 (Sandbox con ritmo KLM y voz con VB-CABLE) salen idénticos con la versión nueva.

## Aplicaciones preinstaladas

Para no instalar en cada arranque, las aplicaciones se preparan una vez y se ejecutan desde la carpeta compartida de solo lectura `herramientas/apps/`, fuera de git.

**Preparación:** `crear_wsb.ps1 -Preparar` se hace una sola vez.

- El arranque instala ambas aplicaciones con los MSI: LibreOffice en 218 s y Thunderbird en 138 s. Esta vez LibreOffice tardó menos que en la primera prueba (423 s).
- Copia `C:\Program Files\LibreOffice` y `C:\Program Files\Mozilla Thunderbird` a la carpeta de salida en 55 s. En el anfitrión se pasan a `herramientas/apps/`: 1,06 GB en total.

**Arranque normal:** `crear_wsb.ps1 -Aplicaciones` usa `herramientas/apps/` si existe y, si no, instala con los MSI. Los perfiles preparados se copian igual que antes.

**Incidencias:**

1. **Falta el runtime de Visual C++:** la copia de LibreOffice no arranca y da el error «no se encontró MSVCP140.dll». El MSI deja ese runtime en `System32`, no en la carpeta del programa. Thunderbird lleva el suyo. Solución: copiar las 10 DLL del runtime junto a `program\` (despliegue local de la aplicación, admitido por Microsoft). En esta prueba se copiaron las del anfitrión (versión 14.51.36247). `-Preparar` ahora copia las que deja el MSI en el Sandbox, así que una preparación nueva no depende del anfitrión.
2. **Memoria:** con 6 GB asignados, el Sandbox no llega a arrancar si el equipo tiene menos memoria libre. Da el error «Estase a pechar sesión no ambiente remoto» y no ejecuta el arranque. Ocurrió con 6,0 y 3,1 GB libres. Se vuelve a 4 GB, el valor de antes, que basta para Edge, Calc, Thunderbird y SnapProcess.
3. **Cierre del Sandbox:** forzar el cierre (`Stop-Process`) deja la máquina virtual (`vmmemWindowsSandbox`) ocupando memoria varios minutos, entre 0,6 y 1,9 GB cada una. Así se agrava el problema anterior. `wsb stop --id <id>` (el id lo da `wsb list`) la cierra del todo y la libera.

**Resultado** (arranque del 2026-12-04 a las 12:27, de `arranque.log`):

| Medida | Antes (instalando) | Preinstaladas |
| --- | --- | --- |
| Desde abrir el `.wsb` hasta lanzar SnapProcess | unos 10,5 min | 38 s |
| Calc hasta tener ventana | — | 7,9 s |
| Thunderbird hasta tener ventana | — | 3,4 s |

Desde la carpeta compartida, Calc y Thunderbird se abren igual que instalados: en castellano y sin ventanas de primer uso.

**Traza limitada repetida desde un arranque limpio:**

- Referencia en `banco/sesiones/2026-12-04-apps-klm-2/`; grabación «Grabación 2026-12-04 12-30»; comparación en `acciones-limitada-2.md`.
- La traza tiene ahora dos clics más: con un perfil nuevo, el árbol de carpetas de Thunderbird empieza plegado. Hay que desplegar «Carpetas locales» y abrir «Bandeja de entrada». La primera ejecución había aprovechado el estado de la exploración manual.
- **Resultado:** el proceso se completa (formulario registrado y fila 5 en Calc). Las 20 acciones de entrada tienen su paso en SnapProcess (21 pasos), con `Dropped=0`, `InputInjected=false` en todos y 0 px de error en los 13 clics.
- **Controles en los 13 clics de la traza:**

| Resultado | Clics | Cuáles |
| --- | --- | --- |
| Correcto | 8 | 3 en la barra de tareas; «Bandeja de entrada»; Cliente, Importe, Notas y Registrar |
| Genérico, sin nombre | 3 | El triángulo de «Carpetas locales» (la ventana de Thunderbird); el correo (un `Group` sin nombre; en la ejecución anterior salió como `DataItem 'Distribuciones Miño…'`); «Número de factura» (`Pane`) |
| De otro elemento | 1 | La opción del desplegable, registrada como `Edit 'Importe (€)'` |
| Sin control | 1 | La celda B5, 2 s después del clic en la barra de tareas («consulta anterior ocupada») |

Lo más probable es que la primera consulta de UI Automation a un LibreOffice recién abierto sea lenta. En la ejecución anterior, Calc ya había recibido consultas durante la exploración. No se ha medido.

## Conclusiones provisionales

1. Calc y Thunderbird funcionan dentro del Sandbox sin ventanas de primer uso. Los perfiles preparados bastan.
2. **Resuelto el tiempo de arranque:** con las aplicaciones preinstaladas en `herramientas/apps/`, el Sandbox está listo en unos 40 s. Hace falta el runtime de Visual C++ junto a LibreOffice, 4 GB de memoria y cerrar con `wsb stop`.
3. **Con un papel limitado** (pocos clics en cada aplicación, el correo al principio y la hoja de cálculo al final), la captura es completa en las dos ejecuciones. Los controles fallan en pocos clics: 2 de 11 y 5 de 13, y algunos de esos fallos son del propio formulario de Edge. Es lo que se usará por ahora.
4. **Con varios clics seguidos en Calc o Thunderbird**, la información de control falla: falta en la mitad de los clics y, a veces, es de otro elemento. Cuando se amplíe el guion:
   - la referencia (`acciones.jsonl`) debe ser la que diga qué se pulsó, no el control registrado;
   - el pipeline tendrá que apoyarse en la captura y el OCR para esos pasos.
5. El control equivocado (en Calc y Thunderbird, y en el desplegable de Edge) parece un fallo de SnapProcess. Conviene comunicarlo a los tutores junto con `Ctrl+A` y `Audio.Started`.
