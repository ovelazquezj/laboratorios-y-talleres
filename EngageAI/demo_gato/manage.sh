#!/usr/bin/env bash
#
# Script de administracion - Componente B (Demo PyBullet: dos brazos juegan gato)
# Punto unico de arranque y administracion de la demo (proceso Python con GUI de PyBullet).
#
# Uso:
#   ./manage.sh <comando> [args-extra-para-la-demo]
#
# Comandos:
#   start  | iniciar     Inicia la demo (abre la ventana de PyBullet). Registra PID y log.
#                        Args extra se pasan a la demo, p. ej.:  ./manage.sh start --partidas 5
#   stop   | detener     Detiene la demo (cierra el proceso y la ventana).
#   restart| reiniciar   Reinicia la demo.
#   status | estatus     Indica si la demo esta en ejecucion (PID) y las ultimas lineas del log.
#   logs [N]             Muestra y sigue el log (ultimas N lineas, def. 80). Ctrl+C para salir.
#   help                 Muestra esta ayuda.
#
# Entorno: usa el env de conda definido en GATO_ENV (por defecto 'pybullet-lab').
# Nota: en Linux/macOS la GUI requiere un entorno grafico (DISPLAY).
# Sin emojis. Mensajes en espanol.

set -uo pipefail

PROJ_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_NAME="${GATO_ENV:-pybullet-lab}"
SCRIPT_PY="$PROJ_DIR/gato_pybullet.py"
PID_FILE="$PROJ_DIR/.gato.pid"
LOG_FILE="$PROJ_DIR/gato.log"

resolve_python() {
  local base
  base="$(conda info --base 2>/dev/null)"
  if [ -z "$base" ]; then
    echo "ERROR: 'conda' no encontrado en el PATH." >&2
    return 1
  fi
  if [ -x "$base/envs/$ENV_NAME/bin/python" ]; then
    echo "$base/envs/$ENV_NAME/bin/python"
  elif [ -f "$base/envs/$ENV_NAME/python.exe" ]; then
    echo "$base/envs/$ENV_NAME/python.exe"
  else
    echo "ERROR: no se encontro Python del entorno '$ENV_NAME'. Define GATO_ENV con el nombre correcto." >&2
    return 1
  fi
}

is_running() {
  [ -f "$PID_FILE" ] || return 1
  local pid
  pid="$(cat "$PID_FILE" 2>/dev/null)"
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null
}

start_gato() {
  if is_running; then
    echo "La demo ya esta en ejecucion (PID $(cat "$PID_FILE"))."
    return 0
  fi
  local py
  py="$(resolve_python)" || return 1
  # 'python -u' (sin buffer) para que el log se escriba en tiempo real.
  nohup "$py" -u "$SCRIPT_PY" "$@" > "$LOG_FILE" 2>&1 &
  local pid=$!
  echo "$pid" > "$PID_FILE"
  echo "Demo iniciada (PID $pid). Entorno conda: $ENV_NAME."
  if [ "$#" -gt 0 ]; then echo "Argumentos pasados a la demo: $*"; fi
  echo "Se abrira la ventana de PyBullet (puede tardar unos segundos)."
  echo "Controles en la ventana: r=reiniciar  p/espacio=pausa  q/ESC=salir"
  echo "Log de salida: $LOG_FILE"
}

stop_gato() {
  if ! is_running; then
    echo "La demo no esta en ejecucion."
    rm -f "$PID_FILE"
    return 0
  fi
  local pid
  pid="$(cat "$PID_FILE")"
  kill "$pid" 2>/dev/null || true
  sleep 0.5
  kill -0 "$pid" 2>/dev/null && kill -9 "$pid" 2>/dev/null || true
  rm -f "$PID_FILE"
  echo "Demo detenida (PID $pid)."
}

status_gato() {
  if is_running; then
    echo "Estado: EN EJECUCION (PID $(cat "$PID_FILE"))."
  else
    echo "Estado: DETENIDA."
  fi
  if [ -f "$LOG_FILE" ]; then
    echo "--- Ultimas lineas del log ---"
    tail -n 8 "$LOG_FILE"
  fi
}

cmd="${1:-help}"
shift || true

case "$cmd" in
  start|iniciar)
    start_gato "$@"
    ;;
  stop|detener)
    stop_gato
    ;;
  restart|reiniciar)
    stop_gato
    sleep 0.7
    start_gato "$@"
    ;;
  status|estatus)
    status_gato
    ;;
  logs)
    n="${1:-80}"
    if [ ! -f "$LOG_FILE" ]; then
      echo "Aun no hay log ($LOG_FILE). Inicia la demo primero."
      exit 0
    fi
    echo "Mostrando log (ultimas $n lineas). Ctrl+C para salir."
    tail -n "$n" -f "$LOG_FILE"
    ;;
  help|--help|-h|*)
    echo "Uso: ./manage.sh <start|stop|restart|status|logs [N]|help> [args-extra]"
    echo "  start   (iniciar)    Inicia la demo (ventana de PyBullet). Acepta args, p. ej. --partidas 5"
    echo "  stop    (detener)    Detiene la demo"
    echo "  restart (reiniciar)  Reinicia la demo"
    echo "  status  (estatus)    Estado (PID) y ultimas lineas del log"
    echo "  logs [N]             Sigue el log (N lineas, def. 80)"
    echo "Entorno conda: $ENV_NAME (override con la variable GATO_ENV)."
    ;;
esac
