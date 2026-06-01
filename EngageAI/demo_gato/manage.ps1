<#
Script de administracion - Componente B (Demo PyBullet: dos brazos juegan gato)
Punto unico de arranque y administracion de la demo (proceso Python con GUI de PyBullet).

Uso:
  .\manage.ps1 <comando> [args-extra-para-la-demo]

Comandos:
  start  | iniciar     Inicia la demo (abre la ventana de PyBullet). Registra PID y log.
                       Args extra se pasan a la demo, p. ej.:  .\manage.ps1 start --partidas 5
  stop   | detener     Detiene la demo (cierra el proceso y la ventana).
  restart| reiniciar   Reinicia la demo.
  status | estatus     Indica si la demo esta en ejecucion (PID) y las ultimas lineas del log.
  logs [N]             Muestra y sigue el log (ultimas N lineas, def. 80). Ctrl+C para salir.
  help                 Muestra esta ayuda.

Entorno: usa el env de conda definido en GATO_ENV (por defecto 'pybullet-lab').
Sin emojis. Mensajes en espanol.
#>
[CmdletBinding()]
param(
  [Parameter(Position = 0)] [string] $Comando = "help",
  [Parameter(ValueFromRemainingArguments = $true)] [string[]] $Rest
)

$ErrorActionPreference = "Stop"
$ProjDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($env:GATO_ENV) { $EnvName = $env:GATO_ENV } else { $EnvName = "pybullet-lab" }
$ScriptPy = Join-Path $ProjDir "gato_pybullet.py"
$PidFile = Join-Path $ProjDir ".gato.pid"
$LogOut = Join-Path $ProjDir "gato.log"
$LogErr = Join-Path $ProjDir "gato.err.log"
if ($null -eq $Rest) { $Rest = @() }

function Resolve-Python {
  $base = (& conda info --base) 2>$null
  if (-not $base) { throw "No se encontro 'conda' en el PATH. Activa Anaconda o ajusta el PATH." }
  $base = $base.Trim()
  $py = Join-Path $base ("envs\" + $EnvName + "\python.exe")
  if (-not (Test-Path $py)) {
    throw "No se encontro Python del entorno '$EnvName'. Esperado en: $py. Define GATO_ENV con el nombre correcto."
  }
  return $py
}

function Get-GatoProc {
  if (-not (Test-Path $PidFile)) { return $null }
  $raw = Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1
  if (-not $raw) { return $null }
  $procId = 0
  if (-not [int]::TryParse($raw.Trim(), [ref]$procId)) { return $null }
  return Get-Process -Id $procId -ErrorAction SilentlyContinue
}

function Start-Gato {
  $p = Get-GatoProc
  if ($p) { Write-Host "La demo ya esta en ejecucion (PID $($p.Id))."; return }
  $py = Resolve-Python
  # Construir la linea de argumentos entrecomillando los tokens con espacios.
  # (La ruta del script puede contener espacios; Start-Process con array no los entrecomilla.)
  # Se usa 'python -u' (sin buffer) para que el log se escriba en tiempo real.
  $tokens = @("-u", $ScriptPy) + $Rest
  $argLine = ($tokens | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { "$_" } }) -join ' '
  $proc = Start-Process -FilePath $py -ArgumentList $argLine -WorkingDirectory $ProjDir `
    -RedirectStandardOutput $LogOut -RedirectStandardError $LogErr -PassThru
  Set-Content -Path $PidFile -Value $proc.Id
  Write-Host "Demo iniciada (PID $($proc.Id)). Entorno conda: $EnvName."
  if ($Rest.Count -gt 0) { Write-Host "Argumentos pasados a la demo: $($Rest -join ' ')" }
  Write-Host "Se abrira la ventana de PyBullet (puede tardar unos segundos)."
  Write-Host "Controles en la ventana: r=reiniciar  p/espacio=pausa  q/ESC=salir"
  Write-Host "Log de salida: $LogOut"
}

function Stop-Gato {
  $p = Get-GatoProc
  if (-not $p) {
    Write-Host "La demo no esta en ejecucion."
    if (Test-Path $PidFile) { Remove-Item $PidFile -Force }
    return
  }
  Stop-Process -Id $p.Id -Force
  Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
  Write-Host "Demo detenida (PID $($p.Id))."
}

function Status-Gato {
  $p = Get-GatoProc
  if ($p) {
    Write-Host "Estado: EN EJECUCION (PID $($p.Id))."
  } else {
    Write-Host "Estado: DETENIDA."
  }
  if (Test-Path $LogOut) {
    Write-Host "--- Ultimas lineas del log ---"
    Get-Content -Path $LogOut -Tail 8 -ErrorAction SilentlyContinue
  }
}

switch ($Comando.ToLower()) {
  { $_ -in @("start", "iniciar") } { Start-Gato; break }
  { $_ -in @("stop", "detener") } { Stop-Gato; break }
  { $_ -in @("restart", "reiniciar") } { Stop-Gato; Start-Sleep -Milliseconds 700; Start-Gato; break }
  { $_ -in @("status", "estatus") } { Status-Gato; break }
  "logs" {
    $n = 80
    if ($Rest.Count -ge 1) { [int]::TryParse($Rest[0], [ref]$n) | Out-Null }
    if (-not (Test-Path $LogOut)) { Write-Host "Aun no hay log ($LogOut). Inicia la demo primero."; break }
    Write-Host "Mostrando log (ultimas $n lineas). Ctrl+C para salir. Errores en: $LogErr"
    Get-Content -Path $LogOut -Tail $n -Wait
    break
  }
  default {
    Write-Host "Uso: .\manage.ps1 <start|stop|restart|status|logs [N]|help> [args-extra]"
    Write-Host "  start   (iniciar)    Inicia la demo (ventana de PyBullet). Acepta args, p. ej. --partidas 5"
    Write-Host "  stop    (detener)    Detiene la demo"
    Write-Host "  restart (reiniciar)  Reinicia la demo"
    Write-Host "  status  (estatus)    Estado (PID) y ultimas lineas del log"
    Write-Host "  logs [N]             Sigue el log (N lineas, def. 80)"
    Write-Host "Entorno conda: $EnvName (override con la variable GATO_ENV)."
  }
}
