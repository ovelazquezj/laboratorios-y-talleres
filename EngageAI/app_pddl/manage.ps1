<#
Script de administracion - Componente A (App web PDDL)
Punto unico de arranque y administracion via Docker Compose.

Uso:
  .\manage.ps1 <comando> [N]

Comandos:
  start  | iniciar     Levanta la app en segundo plano (construye la imagen si falta). Puerto 8003.
  stop   | detener     Detiene y elimina el contenedor.
  restart| reiniciar   Reinicia la app (sin reconstruir la imagen).
  rebuild              Reconstruye la imagen y levanta (usar tras cambios de codigo).
  status | estatus     Muestra el estado del contenedor y prueba el endpoint.
  logs [N]             Muestra y sigue los logs (ultimas N lineas, por defecto 200). Ctrl+C para salir.
  help                 Muestra esta ayuda.

Sin emojis. Mensajes en espanol.
#>
[CmdletBinding()]
param(
  [Parameter(Position = 0)] [string] $Comando = "help",
  [Parameter(Position = 1)] [string] $Arg1
)

$ErrorActionPreference = "Stop"
$ProjDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Puerto = 8003

function Invoke-Compose {
  # Sin bloque param: todos los argumentos van a $args y se reenvian a 'docker compose'.
  # (Evita que -d, -f, etc. se confundan con parametros de la funcion.)
  Push-Location $ProjDir
  try { & docker compose @args }
  finally { Pop-Location }
}

function Get-LanIP {
  try {
    $cfg = Get-NetIPConfiguration |
      Where-Object { $_.IPv4DefaultGateway -and $_.NetAdapter -and $_.NetAdapter.Status -eq 'Up' } |
      Select-Object -First 1
    if ($cfg) { return $cfg.IPv4Address.IPAddress }
  } catch { }
  return $null
}

function Test-Endpoint {
  try {
    $r = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$Puerto/api/examples" -TimeoutSec 5
    Write-Host "Endpoint /api/examples: HTTP $($r.StatusCode) (operativo)"
  } catch {
    Write-Host "Endpoint /api/examples: sin respuesta (el contenedor puede estar iniciando o detenido)"
  }
}

function Show-Url {
  $ip = Get-LanIP
  Write-Host "App levantada en el puerto $Puerto."
  Write-Host "  Local:               http://localhost:$($Puerto)"
  if ($ip) { Write-Host "  URL para asistentes: http://$($ip):$($Puerto)" }
  else { Write-Host "  Obten tu IP con 'ipconfig' (Direccion IPv4) y usa http://<IP>:$Puerto" }
}

function Show-Help {
  Get-Content -Path $MyInvocation.ScriptName -TotalCount 22 | ForEach-Object { $_ -replace '^<#|#>$', '' }
}

switch ($Comando.ToLower()) {
  { $_ -in @("start", "iniciar") } {
    Invoke-Compose up -d
    Show-Url
    break
  }
  { $_ -in @("stop", "detener") } {
    Invoke-Compose down
    Write-Host "App detenida."
    break
  }
  { $_ -in @("restart", "reiniciar") } {
    Invoke-Compose down
    Invoke-Compose up -d
    Write-Host "App reiniciada (sin reconstruir la imagen)."
    Show-Url
    break
  }
  "rebuild" {
    Invoke-Compose up -d --build
    Write-Host "Imagen reconstruida y app levantada."
    Show-Url
    break
  }
  { $_ -in @("status", "estatus") } {
    Invoke-Compose ps
    Test-Endpoint
    break
  }
  "logs" {
    $n = 200
    if ($Arg1) { [int]::TryParse($Arg1, [ref]$n) | Out-Null }
    Write-Host "Mostrando logs (ultimas $n lineas). Ctrl+C para salir."
    Invoke-Compose logs --tail $n -f
    break
  }
  default {
    Write-Host "Uso: .\manage.ps1 <start|stop|restart|rebuild|status|logs [N]|help>"
    Write-Host "  start   (iniciar)    Levanta la app en el puerto $Puerto"
    Write-Host "  stop    (detener)    Detiene y elimina el contenedor"
    Write-Host "  restart (reiniciar)  Reinicia sin reconstruir"
    Write-Host "  rebuild              Reconstruye la imagen y levanta"
    Write-Host "  status  (estatus)    Estado del contenedor y prueba del endpoint"
    Write-Host "  logs [N]             Sigue los logs (N lineas, def. 200)"
  }
}
