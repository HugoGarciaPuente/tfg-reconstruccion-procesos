# Se ejecuta al iniciar sesión dentro de Windows Sandbox (LogonCommand del .wsb).
# Prepara un escritorio limpio para grabar con SnapProcess.
# -Aplicaciones: abre tambien LibreOffice Calc y Thunderbird con perfiles preparados (sin ventanas de
# primer uso). -Preparar: instala ambos y copia los programas a salida\apps (ver el paso 4b).

param([switch]$Aplicaciones, [switch]$Preparar)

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

# 4b. Aplicaciones de oficina. El Sandbox empieza limpio en cada arranque, asi que:
#     -Preparar     instala con los MSI (unos 10 min) y copia los programas instalados a salida\apps,
#                   para moverlos despues a herramientas\apps en el anfitrion (una sola vez)
#     -Aplicaciones usa herramientas\apps si existe (se ejecutan desde la carpeta compartida);
#                   si no, instala con los MSI
function Install-OfficeApps {
  $inst = Join-Path $escritorio "herramientas\instaladores"
  $t = Get-Date
  $msi = Get-ChildItem "$inst\libreoffice\*.msi" | Select-Object -First 1
  $p = Start-Process msiexec.exe -Wait -PassThru -ArgumentList "/i", "`"$($msi.FullName)`"", "/qn", "/norestart",
    "/L*v", "`"$salida\libreoffice-msi.log`"", "CREATEDESKTOPLINK=0", "REGISTER_ALL_MSO_TYPES=0",
    "ISCHECKFORPRODUCTUPDATES=0", "QUICKSTART=0", "RebootYesNo=No"
  Write-Log "LibreOffice: msiexec $($p.ExitCode) en $([int]((Get-Date) - $t).TotalSeconds) s"
  $t = Get-Date
  $msi = Get-ChildItem "$inst\thunderbird\*.msi" | Select-Object -First 1
  $p = Start-Process msiexec.exe -Wait -PassThru -ArgumentList "/i", "`"$($msi.FullName)`"", "/qn", "/norestart"
  Write-Log "Thunderbird: msiexec $($p.ExitCode) en $([int]((Get-Date) - $t).TotalSeconds) s"
}

# Seconds until the process shows a main window (how long the user would wait for the app)
function Wait-AppWindow($name, $seconds = 120) {
  $t = Get-Date
  while (((Get-Date) - $t).TotalSeconds -lt $seconds) {
    if (Get-Process $name -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle }) {
      return [math]::Round(((Get-Date) - $t).TotalSeconds, 1)
    }
    Start-Sleep -Milliseconds 250
  }
  return "sin ventana tras $seconds"
}

if ($Preparar) {
  Install-OfficeApps
  $t = Get-Date
  foreach ($par in @(@("$env:ProgramFiles\LibreOffice", "LibreOffice"), @("$env:ProgramFiles\Mozilla Thunderbird", "Thunderbird"))) {
    robocopy $par[0] (Join-Path $salida "apps\$($par[1])") /E /NFL /NDL /NJH /NJS /NP | Out-Null
    Write-Log "Copiado $($par[0]) -> salida\apps\$($par[1]) (robocopy $LASTEXITCODE)"
  }
  # The LibreOffice MSI puts the Visual C++ runtime in System32, not in its own folder: copy it next
  # to the program (app-local deployment) so the copy also runs on a clean Sandbox. Thunderbird
  # already ships its own runtime.
  $vc = "concrt140", "msvcp140", "msvcp140_1", "msvcp140_2", "msvcp140_atomic_wait", "msvcp140_codecvt_ids",
    "vccorlib140", "vcruntime140", "vcruntime140_1", "vcruntime140_threads"
  $copiadas = 0
  foreach ($d in $vc) {
    $src = "$env:windir\System32\$d.dll"
    if (Test-Path $src) { Copy-Item $src (Join-Path $salida "apps\LibreOffice\program") -Force; $copiadas++ }
  }
  Write-Log "Runtime de Visual C++ copiado junto a LibreOffice: $copiadas DLL"
  Write-Log "Preparacion terminada en $([int]((Get-Date) - $t).TotalSeconds) s de copia"
}

if ($Aplicaciones) {
  $apps = "C:\sandbox-config\apps"
  $pre = Join-Path $escritorio "herramientas\apps"
  if (Test-Path "$pre\LibreOffice\program\scalc.exe") {
    $scalc = "$pre\LibreOffice\program\scalc.exe"
    $tb = "$pre\Thunderbird\thunderbird.exe"
    Write-Log "Aplicaciones preinstaladas en $pre"
  } else {
    Install-OfficeApps
    $scalc = "$env:ProgramFiles\LibreOffice\program\scalc.exe"
    $tb = "$env:ProgramFiles\Mozilla Thunderbird\thunderbird.exe"
  }

  # Perfiles sin consejos ni avisos de primer uso; Thunderbird solo con Carpetas locales y un correo
  $perfilLo = Join-Path $env:APPDATA "LibreOffice\4\user"
  New-Item -ItemType Directory -Force $perfilLo | Out-Null
  Copy-Item "$apps\libreoffice-registrymodifications.xcu" (Join-Path $perfilLo "registrymodifications.xcu") -Force
  $perfilTb = Join-Path $env:APPDATA "Thunderbird\Profiles\tfg"
  New-Item -ItemType Directory -Force $perfilTb | Out-Null
  Copy-Item "$apps\thunderbird-perfil\*" $perfilTb -Recurse -Force

  Write-Log "scalc: $(Test-Path $scalc) | thunderbird: $(Test-Path $tb)"
  if (Test-Path $scalc) { Start-Process $scalc; Write-Log "Calc con ventana en $(Wait-AppWindow soffice.bin) s" }
  if (Test-Path $tb) {
    Start-Process $tb -ArgumentList "-profile", "`"$perfilTb`""
    Write-Log "Thunderbird con ventana en $(Wait-AppWindow thunderbird) s"
  }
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
