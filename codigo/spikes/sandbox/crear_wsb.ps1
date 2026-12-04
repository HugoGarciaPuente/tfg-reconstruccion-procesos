# Genera herramientas\sandbox\snapprocess.wsb con las rutas de este equipo.
# El .wsb queda en una carpeta ignorada por git (contiene rutas locales).
#
# Uso (desde la raíz del repositorio):
#   powershell -ExecutionPolicy Bypass -File codigo\spikes\sandbox\crear_wsb.ps1 [-Microfono] [-Aplicaciones] [-Preparar]
#   Start-Process herramientas\sandbox\snapprocess.wsb
#
# Dentro del Sandbox:
#   - Escritorio\herramientas  -> herramientas\ del repo (solo lectura: SnapProcess.exe)
#   - Escritorio\salida        -> banco\sesiones\sandbox\ (lectura y escritura: grabaciones)
#   - C:\sandbox-config        -> codigo\spikes\sandbox\ (solo lectura: arranque y formulario)
# Sin red, sin portapapeles compartido ni GPU: el Sandbox no ve nada del equipo salvo estas tres
# carpetas. El micrófono del equipo solo se pasa al Sandbox con -Microfono (sesiones con voz).

param([switch]$Microfono, [switch]$Aplicaciones, [switch]$Preparar)
$audio = if ($Microfono) { "Enable" } else { "Disable" }
$argumentos = ""
if ($Aplicaciones) { $argumentos += " -Aplicaciones" }
if ($Preparar) { $argumentos += " -Preparar" }

$repo = (Resolve-Path "$PSScriptRoot\..\..\..").Path
$salida = Join-Path $repo "banco\sesiones\sandbox"
$destino = Join-Path $repo "herramientas\sandbox"
New-Item -ItemType Directory -Force $salida, $destino | Out-Null

$wsb = @"
<Configuration>
  <Networking>Disable</Networking>
  <vGPU>Disable</vGPU>
  <AudioInput>$audio</AudioInput>
  <VideoInput>Disable</VideoInput>
  <ClipboardRedirection>Disable</ClipboardRedirection>
  <PrinterRedirection>Disable</PrinterRedirection>
  <MemoryInMB>4096</MemoryInMB>
  <MappedFolders>
    <MappedFolder>
      <HostFolder>$repo\herramientas</HostFolder>
      <SandboxFolder>C:\Users\WDAGUtilityAccount\Desktop\herramientas</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
    <MappedFolder>
      <HostFolder>$salida</HostFolder>
      <SandboxFolder>C:\Users\WDAGUtilityAccount\Desktop\salida</SandboxFolder>
      <ReadOnly>false</ReadOnly>
    </MappedFolder>
    <MappedFolder>
      <HostFolder>$repo\codigo\spikes\sandbox</HostFolder>
      <SandboxFolder>C:\sandbox-config</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
  </MappedFolders>
  <LogonCommand>
    <Command>powershell.exe -ExecutionPolicy Bypass -WindowStyle Hidden -File C:\sandbox-config\arranque.ps1$argumentos</Command>
  </LogonCommand>
</Configuration>
"@

$fichero = Join-Path $destino "snapprocess.wsb"
[System.IO.File]::WriteAllText($fichero, $wsb, (New-Object System.Text.UTF8Encoding($false)))
"Creado: $fichero (microfono: $audio; argumentos:$argumentos)"
