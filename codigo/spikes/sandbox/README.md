# Entorno aislado: Windows Sandbox

Las grabaciones de prueba se hacen dentro de Windows Sandbox: un Windows limpio y desechable, sin archivos ni ventanas del usuario, sin red y sin portapapeles compartido.

| Fichero | Qué hace |
| --- | --- |
| `crear_wsb.ps1` | Genera `herramientas/sandbox/snapprocess.wsb` con las rutas del equipo (fuera de git) |
| `arranque.ps1` | Se ejecuta al abrir el Sandbox: teclado español, enlaza las grabaciones de SnapProcess con la carpeta compartida, abre el formulario en Edge y lanza SnapProcess |
| `formulario.html` | Formulario de registro de facturas para las pruebas |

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
2. Dentro del Sandbox, iniciar la grabación en SnapProcess. Se guarda en `banco/sesiones/sandbox/SnapProcess/Recuperables/`.
3. Ejecutar el reproductor o el agente desde el anfitrión con la protección de ventana (`--window "Windows Sandbox"`; en `act.py` viene activada por defecto).
4. Al comparar, usar `compare.py --offset 0 40`. Las coordenadas grabadas empiezan debajo de la barra de título de la ventana.

**Comprobado el 2026-12-02:** la entrada que el anfitrión envía a la ventana del Sandbox llega dentro sin la marca de entrada inyectada, y SnapProcess registra también el teclado (escritura y atajos). Resultados en `banco/resultados/2026-12-02-prueba-humo/informe.md`.
