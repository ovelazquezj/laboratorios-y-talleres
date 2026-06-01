#!/usr/bin/env bash
#
# Script de administracion - Componente A (App web PDDL)
# Punto unico de arranque y administracion via Docker Compose.
#
# Uso:
#   ./manage.sh <comando> [N]
#
# Comandos:
#   start  | iniciar     Levanta la app en segundo plano (construye la imagen si falta). Puerto 8003.
#   stop   | detener     Detiene y elimina el contenedor.
#   restart| reiniciar   Reinicia la app (sin reconstruir la imagen).
#   rebuild              Reconstruye la imagen y levanta (usar tras cambios de codigo).
#   status | estatus     Muestra el estado del contenedor y prueba el endpoint.
#   logs [N]             Muestra y sigue los logs (ultimas N lineas, def. 200). Ctrl+C para salir.
#   help                 Muestra esta ayuda.
#
# Sin emojis. Mensajes en espanol.

set -uo pipefail

PROJ_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PUERTO=8003

dc() { ( cd "$PROJ_DIR" && docker compose "$@" ); }

lan_ip() {
  # Linux: hostname -I; Windows (Git Bash): parsear ipconfig.
  if hostname -I >/dev/null 2>&1; then
    hostname -I 2>/dev/null | awk '{print $1}'
    return
  fi
  if command -v ipconfig >/dev/null 2>&1; then
    ipconfig 2>/dev/null | grep -i "IPv4" | head -1 | sed 's/.*: //' | tr -d '\r'
    return
  fi
  echo ""
}

test_endpoint() {
  if command -v curl >/dev/null 2>&1; then
    local code
    code="$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:$PUERTO/api/examples" 2>/dev/null || true)"
    if [ "$code" = "200" ]; then
      echo "Endpoint /api/examples: HTTP 200 (operativo)"
    else
      echo "Endpoint /api/examples: sin respuesta (codigo: ${code:-N/A}; puede estar iniciando o detenido)"
    fi
  fi
}

show_url() {
  local ip; ip="$(lan_ip)"
  echo "App levantada en el puerto $PUERTO."
  echo "  Local:               http://localhost:$PUERTO"
  if [ -n "$ip" ]; then
    echo "  URL para asistentes: http://$ip:$PUERTO"
  else
    echo "  Obten tu IP con 'ipconfig' (Direccion IPv4) y usa http://<IP>:$PUERTO"
  fi
}

usage() {
  echo "Uso: ./manage.sh <start|stop|restart|rebuild|status|logs [N]|help>"
  echo "  start   (iniciar)    Levanta la app en el puerto $PUERTO"
  echo "  stop    (detener)    Detiene y elimina el contenedor"
  echo "  restart (reiniciar)  Reinicia sin reconstruir"
  echo "  rebuild              Reconstruye la imagen y levanta"
  echo "  status  (estatus)    Estado del contenedor y prueba del endpoint"
  echo "  logs [N]             Sigue los logs (N lineas, def. 200)"
}

cmd="${1:-help}"
shift || true

case "$cmd" in
  start|iniciar)
    dc up -d && show_url
    ;;
  stop|detener)
    dc down && echo "App detenida."
    ;;
  restart|reiniciar)
    dc down
    dc up -d
    echo "App reiniciada (sin reconstruir la imagen)."
    show_url
    ;;
  rebuild)
    dc up -d --build
    echo "Imagen reconstruida y app levantada."
    show_url
    ;;
  status|estatus)
    dc ps
    test_endpoint
    ;;
  logs)
    n="${1:-200}"
    echo "Mostrando logs (ultimas $n lineas). Ctrl+C para salir."
    dc logs --tail "$n" -f
    ;;
  help|--help|-h|*)
    usage
    ;;
esac
