# Se ejecuta al iniciar sesión dentro de Windows Sandbox (LogonCommand del .wsb).
# Prepara un escritorio limpio para grabar con SnapProcess.

$escritorio = "C:\Users\WDAGUtilityAccount\Desktop"
$salida = Join-Path $escritorio "salida"
$log = Join-Path $salida "arranque.log"
function Write-Log($m) { "$(Get-Date -Format o) $m" | Out-File -Append -Encoding utf8 $log }

Write-Log "Arranque del Sandbox"

# 1. Teclado español: las pulsaciones llegan desde el equipo anfitrión con su distribución
try { Set-WinUserLanguageList -LanguageList es-ES -Force; Write-Log "Teclado es-ES" }
catch { Write-Log "No se pudo cambiar el teclado: $_" }

# 2. Las grabaciones de SnapProcess (Documentos\SnapProcess) se guardan en la carpeta compartida,
#    porque todo lo que quede dentro del Sandbox se borra al cerrarlo
$docs = [Environment]::GetFolderPath("MyDocuments")
$destino = Join-Path $salida "SnapProcess"
New-Item -ItemType Directory -Force $destino | Out-Null
$enlace = Join-Path $docs "SnapProcess"
if (-not (Test-Path $enlace)) {
  cmd /c mklink /D "$enlace" "$destino" | Out-Null
  Write-Log "Enlace $enlace -> $destino : $(Test-Path $enlace)"
}

# 3. Formulario de prueba en el escritorio
Copy-Item "C:\sandbox-config\formulario.html" $escritorio -Force

# 4. Qué aplicaciones hay disponibles (el Sandbox no trae las apps de la Store)
foreach ($app in "notepad.exe", "calc.exe", "msedge.exe") {
  $cmd = Get-Command $app -ErrorAction SilentlyContinue
  Write-Log "$app : $(if ($cmd) { $cmd.Source } else { 'no disponible' })"
}

# 5. Abrir el formulario en Edge (ventana de aplicación, sin asistente de primer uso).
#    El ejecutor del agente corre en el anfitrión y no puede lanzar programas aquí dentro.
$edge = (Get-Command msedge.exe -ErrorAction SilentlyContinue).Source
if (-not $edge) { $edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe" }
$url = "file:///C:/Users/WDAGUtilityAccount/Desktop/formulario.html"
Start-Process $edge -ArgumentList "--no-first-run", "--no-default-browser-check", "--start-maximized", "--app=$url"
Write-Log "Edge lanzado con el formulario ($edge)"

# 6. Abrir SnapProcess (la grabación la inicia el usuario)
Start-Process (Join-Path $escritorio "herramientas\SnapProcess.exe")
Write-Log "SnapProcess lanzado"
