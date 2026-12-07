# Entorno aislado: Windows Sandbox

Las grabaciones de prueba se hacen dentro de Windows Sandbox: un Windows limpio y desechable, sin archivos ni ventanas del usuario, sin red y sin portapapeles compartido.

| Fichero | Qué hace |
| --- | --- |
| `crear_wsb.ps1` | Genera `herramientas/sandbox/snapprocess.wsb` con las rutas del equipo (fuera de git) |
| `arranque.ps1` | Se ejecuta al abrir el Sandbox: teclado español, enlaza las grabaciones de SnapProcess con la carpeta compartida, abre el formulario (o el mini-ERP con `-Caso`) en Edge y lanza SnapProcess |
| `formulario.html` | Formulario de registro de facturas para las pruebas |
| `apps/` | Perfiles preparados de LibreOffice y Thunderbird (sin ventanas de primer uso; Thunderbird solo con «Carpetas locales» y un correo de prueba) |

Carpetas compartidas con el Sandbox: `herramientas/` (solo lectura), `codigo/spikes/sandbox/` (solo lectura) y `banco/sesiones/sandbox/` (lectura y escritura; ahí quedan las grabaciones y `arranque.log`).

## Activar Windows Sandbox (una vez)

En PowerShell **como administrador**, y después reiniciar:

```powershell
Enable-WindowsOptionalFeature -Online -FeatureName "Containers-DisposableClientVM" -All
```

## Uso

```powershell
powershell -ExecutionPolicy Bypass -File codigo\spikes\sandbox\crear_wsb.ps1
Start-Process herramientas\sandbox\snapprocess.wsb
```

Después:

1. Maximizar la ventana «Windows Sandbox»; las posiciones de `trace_sandbox.json` están calibradas así a 1920×1080.
2. Dentro del Sandbox, iniciar la grabación en SnapProcess. Al guardarla, el ZIP queda en `banco/sesiones/sandbox/SnapProcess/` y la copia de recuperación en `Recuperables/`. El ZIP se mueve a `banco/sesiones/<sesión>/grabacion.zip` y la copia de recuperación se borra (ver `../../../banco/sesiones/README.md`).
3. Ejecutar el reproductor desde el anfitrión con la protección de ventana (`--window "Windows Sandbox"`; en `act.py` viene activada por defecto).
4. Al comparar, usar `compare.py --offset 0 40`. Las coordenadas grabadas empiezan debajo de la barra de título de la ventana.
5. Cerrar el Sandbox con `wsb stop --id <id>` (el id lo da `wsb list`). Si se fuerza el cierre, la máquina virtual sigue ocupando memoria unos minutos, y el siguiente Sandbox puede no arrancar.

```powershell
wsb stop --id (wsb list | Select-Object -First 1).Trim()
```

## Aplicaciones de oficina (#5)

LibreOffice Calc y Thunderbird se ejecutan desde `herramientas/apps/`, una copia preinstalada (fuera de git) que el Sandbox ve como carpeta de solo lectura. Arrancan con los perfiles de `apps/`, sin ventanas de primer uso.

**Preparación** (una vez, unos 7 minutos):

1. Descargar los MSI oficiales en `herramientas/instaladores/libreoffice/` y `herramientas/instaladores/thunderbird/`.
2. Ejecutar `crear_wsb.ps1 -Preparar` y abrir el Sandbox. El arranque instala ambas aplicaciones y copia los programas, junto con el runtime de Visual C++ que necesita LibreOffice, a `banco/sesiones/sandbox/apps/`. Cuando `arranque.log` diga «Preparacion terminada», cerrar el Sandbox.
3. Mover `banco/sesiones/sandbox/apps` a `herramientas/apps`.

**Uso:** `crear_wsb.ps1 -Aplicaciones`. Con la copia preinstalada, el Sandbox está listo en unos 40 s. Sin ella, instala desde los MSI en cada arranque, que lleva unos 10 minutos.

Al pulsar «Grabar», SnapProcess pregunta si se quiere grabar la voz; la grabación no empieza hasta responder.

Resultados: `banco/resultados/2026-12-04-aplicaciones-sandbox/informe.md`.

## Casos del banco con el mini-ERP (#16)

```powershell
powershell -ExecutionPolicy Bypass -File codigo\spikes\sandbox\crear_wsb.ps1 -Caso banco\procesos\p1-facturas\datos\v3-incidencia.json
Start-Process herramientas\sandbox\snapprocess.wsb
```

`-Caso` genera el caso en `herramientas/sandbox/caso/` (con `snap2bpmn.bench.cases`, desde el entorno de `codigo/.venv`), copia allí el mini-ERP e implica `-Aplicaciones`. El arranque:

1. copia el mini-ERP con los datos del caso y la hoja del proceso al escritorio;
2. pone el correo del caso en la bandeja de entrada de Thunderbird;
3. abre Calc con la hoja, Thunderbird y el mini-ERP en Edge (`--force-renderer-accessibility`);
4. espera a la ventana de Edge antes de lanzar SnapProcess, para que la barra de tareas quede siempre en el mismo orden: Calc, Thunderbird, Edge y SnapProcess. Las trazas pulsan en ella.

Después se graba como en «Uso», con la traza del caso (`banco/procesos/<proceso>/trazas/<variante>.json`). Hay que comprobar en las capturas que el proceso terminó como dice el caso: el control de calidad de la captura no lo garantiza.

Resultados: `banco/resultados/2026-12-07-minierp-sandbox/informe.md`.

## Sesiones con voz (ADR-002)

La narración llega al Sandbox por un cable de audio virtual, no por los altavoces: la cancelación de eco del micrófono del portátil la borra.

1. Instalar VB-CABLE (VB-Audio, controlador gratuito por donación) como administrador y reiniciar. Solo hace falta una vez.
2. En Configuración → Sistema → Sonido → Entrada, elegir «CABLE Output (VB-Audio Virtual Cable)» como micrófono predeterminado. Después de grabar se puede volver a poner el micrófono real.
3. Abrir el Sandbox con micrófono:
   ```powershell
   powershell -ExecutionPolicy Bypass -File codigo\spikes\sandbox\crear_wsb.ps1 -Microfono
   Start-Process herramientas\sandbox\snapprocess.wsb
   ```
4. En SnapProcess, grabar aceptando el micrófono. Lanzar el reproductor con `--audio-device "CABLE Input"` y una traza con órdenes `say`.
5. Control de calidad de la voz: `audio_check.py <sesión>/acciones.jsonl <grabación>` debe localizar todas las frases. No hay que fiarse de `Audio.Started` para alinear: en la primera medición, la pista empezaba unos 0,43 s más tarde y derivaba un 0,4 %.

**Comprobado el 2026-12-02:** la entrada que el anfitrión envía a la ventana del Sandbox llega dentro sin la marca de entrada inyectada, y SnapProcess registra también el teclado (escritura y atajos). Resultados en `banco/resultados/2026-12-02-prueba-humo/informe.md`.
