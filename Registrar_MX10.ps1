$ErrorActionPreference='Stop'
$log=Join-Path $PSScriptRoot 'registro_instalacion.log'
function Log($message) { Add-Content -LiteralPath $log -Value $message }
try {
 if (Get-Printer -Name 'MX10 Printer' -ErrorAction SilentlyContinue) { Log 'La impresora ya existe.'; exit 0 }
 $ready=$false
 for ($i=0;$i -lt 45;$i++) {
  $c=New-Object System.Net.Sockets.TcpClient
  try { $c.Connect('127.0.0.1',8631); $ready=$true; break } catch {} finally { $c.Dispose() }
  Start-Sleep -Seconds 1
 }
 if (-not $ready) { throw 'El servidor no esta activo. Inicie MX10 Print Studio.' }
 Add-Printer -Name 'MX10 Printer' -IppURL 'ipp://127.0.0.1:8631/ipp/print' -ErrorAction Stop
 Log 'Impresora registrada.'
} catch { Log ($_ | Out-String); exit 1 }
