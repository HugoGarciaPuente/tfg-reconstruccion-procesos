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

Hipótesis por comprobar: la entrada que el anfitrión envía a la ventana del Sandbox llega dentro como entrada de escritorio remoto, quizá sin la marca de entrada inyectada, de modo que SnapProcess registraría también el teclado.
