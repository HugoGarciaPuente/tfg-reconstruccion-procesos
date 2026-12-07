# Genera herramientas\sandbox\snapprocess.wsb con las rutas de este equipo.
# El .wsb queda en una carpeta ignorada por git (contiene rutas locales).
#
# Uso (desde la raíz del repositorio):
#   powershell -ExecutionPolicy Bypass -File codigo\spikes\sandbox\crear_wsb.ps1 [-Microfono] [-Aplicaciones] [-Preparar]
#     [-Caso banco\procesos\<proceso>\datos\<variante>.json]
#   Start-Process herramientas\sandbox\snapprocess.wsb
#
# Dentro del Sandbox:
#   - Escritorio\herramientas  -> herramientas\ del repo (solo lectura: SnapProcess.exe)
#   - Escritorio\salida        -> banco\sesiones\sandbox\ (lectura y escritura: grabaciones)
#   - C:\sandbox-config        -> codigo\spikes\sandbox\ (solo lectura: arranque y formulario)
# Sin red, sin portapapeles compartido ni GPU: el Sandbox no ve nada del equipo salvo estas tres
# carpetas. El micrófono del equipo solo se pasa al Sandbox con -Microfono (sesiones con voz).
#
# -Caso prepara un caso del banco (ADR-006): genera en herramientas\sandbox\caso\ los datos del mini-ERP,
# el correo de Thunderbird y la hoja de Calc, y copia allí el mini-ERP. Implica -Aplicaciones.

param([switch]$Microfono, [switch]$Aplicaciones, [switch]$Preparar, [string]$Caso)
$audio = if ($Microfono) { "Enable" } else { "Disable" }
$argumentos = ""
if ($Aplicaciones -or $Caso) { $argumentos += " -Aplicaciones" }
if ($Preparar) { $argumentos += " -Preparar" }

$repo = (Resolve-Path "$PSScriptRoot\..\..\..").Path
$salida = Join-Path $repo "banco\sesiones\sandbox"
$destino = Join-Path $repo "herramientas\sandbox"
New-Item -ItemType Directory -Force $salida, $destino | Out-Null

if ($Caso) {
  # The case folder is inside herramientas\, which the Sandbox already sees (read-only)
  $carpetaCaso = Join-Path $destino "caso"
  if (Test-Path $carpetaCaso) { Remove-Item -Recurse -Force $carpetaCaso }
  $python = Join-Path $repo "codigo\.venv\Scripts\python.exe"
  & $python -m snap2bpmn.bench.cases (Resolve-Path $Caso).Path $carpetaCaso
  if ($LASTEXITCODE -ne 0) { throw "No se pudo generar el caso $Caso" }
  Copy-Item (Join-Path $repo "codigo\minierp") (Join-Path $carpetaCaso "minierp") -Recurse
  Remove-Item (Join-Path $carpetaCaso "minierp\datos.js") -ErrorAction SilentlyContinue
  $argumentos += " -Caso"
}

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
