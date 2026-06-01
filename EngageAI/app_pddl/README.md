# App Web PDDL — Editor y Planificador de Almacen 4x4

Aplicacion web que permite editar PDDL, ejecutar el planificador Fast Downward y
animar el plan resultante sobre una rejilla 4x4. Disenada para talleres en red local.

---

## Requisitos

- Docker (version 20 o superior recomendada)
- Docker Compose (incluido en Docker Desktop para Windows/Mac)
- Sin conexion a internet en tiempo de ejecucion: todas las dependencias quedan
  dentro de la imagen al momento del build.
- Sin Java: el planificador Fast Downward se distribuye como binario precompilado
  dentro del paquete pip; no se instala JDK en la imagen.

---

## Despliegue

Abrir una terminal en la carpeta app_pddl (donde se encuentra este README) y ejecutar:

    docker compose up --build

El flag --build reconstruye la imagen si hay cambios. La primera vez descarga la imagen
base de Python y los paquetes pip; puede tardar algunos minutos segun la velocidad de
descarga. Las ejecuciones siguientes (sin cambios en el codigo) son casi instantaneas.

El servidor queda disponible en el puerto 8003. Para detenerlo: Ctrl+C en la terminal,
o en otra terminal:

    docker compose down

---

## Administracion con scripts (punto unico)

Para no recordar los comandos de Docker, usa el script de administracion incluido. Hay
version PowerShell (`manage.ps1`, recomendada en Windows) y Bash (`manage.sh`).

PowerShell (Windows):

    cd app_pddl
    .\manage.ps1 start      # levanta la app y muestra la URL para asistentes
    .\manage.ps1 status     # estado del contenedor + prueba del endpoint
    .\manage.ps1 logs       # sigue los logs (Ctrl+C para salir)
    .\manage.ps1 restart    # reinicia (sin reconstruir)
    .\manage.ps1 rebuild    # reconstruye la imagen tras cambios de codigo
    .\manage.ps1 stop       # detiene y elimina el contenedor

Bash (Linux/Mac o Git Bash):

    cd app_pddl
    bash manage.sh start
    bash manage.sh status
    bash manage.sh logs
    bash manage.sh restart
    bash manage.sh rebuild
    bash manage.sh stop

Verbos en espanol equivalentes: `iniciar`, `detener`, `reiniciar`, `estatus`. Para los
logs puedes indicar cuantas lineas: `.\manage.ps1 logs 50`. En Windows, `start` detecta y
muestra la IP de la LAN automaticamente.

---

## Como obtener la IP de la laptop (Windows)

1. Abrir una terminal (cmd o PowerShell).
2. Ejecutar: ipconfig
3. Buscar el adaptador de red activo (ejemplo: "Adaptador de Ethernet" o
   "Adaptador de LAN inalambrica Wi-Fi").
4. Leer el valor de "Direccion IPv4", por ejemplo: 192.168.1.45

---

## URL para los asistentes

Los asistentes deben abrir en su navegador:

    http://<IP-DE-LA-LAPTOP>:8003

Notas importantes:
- Escribir http:// al inicio (no https://). Sin el http:// el navegador envia la
  direccion como busqueda en Google en lugar de conectarse al servidor.
- Incluir el :8003 al final. El puerto 8003 es fijo y no es el puerto web estandar.
- Ejemplo completo: http://192.168.1.45:8003

Para verificar que el servidor responde antes del taller, abrir en la propia laptop:

    http://localhost:8003

---

## Solucion de problemas de red

### Firewall de Windows

Docker Desktop suele crear automaticamente las reglas de firewall necesarias. Si los
asistentes no pueden conectarse y el servidor funciona en localhost, crear manualmente
una regla de entrada:

1. Abrir el Panel de control > Sistema y seguridad > Firewall de Windows Defender.
2. Hacer clic en "Configuracion avanzada" (panel izquierdo).
3. Seleccionar "Reglas de entrada" y luego "Nueva regla..." (panel derecho).
4. Tipo de regla: Puerto. Siguiente.
5. Protocolo: TCP. Puerto local especifico: 8003. Siguiente.
6. Accion: Permitir la conexion. Siguiente.
7. Perfil: marcar los tres (Dominio, Privado, Publico). Siguiente.
8. Nombre: "Docker PDDL 8003" (o cualquier nombre descriptivo). Finalizar.

### Aislamiento de clientes (AP isolation)

Muchas redes de escuelas, aulas o salones de eventos activan el "aislamiento de clientes"
(AP isolation / client isolation): los dispositivos conectados a la misma red Wi-Fi no
pueden comunicarse entre si, solo con internet. Esto impide que los asistentes lleguen
al servidor aunque esten en la misma red.

Plan B: el instructor crea un hotspot propio.

- Desde un telefono: activar "Punto de acceso movil" (hotspot) y conectar tanto la
  laptop como los dispositivos de los asistentes a ese hotspot.
- Desde la propia laptop Windows: ir a Configuracion > Red e Internet > Zona de
  conexion movil, activar "Compartir mi conexion a Internet" y elegir el adaptador
  activo. Los asistentes se conectan al nombre de red que aparece en esa pantalla.
- Una vez todos en el hotspot, repetir ipconfig en la laptop para obtener la nueva IP
  asignada por el hotspot y compartir la URL http://<nueva-IP>:8003.

### El navegador busca en Google en lugar de abrir la app

Causa: falta el http:// al inicio de la URL. Escribir siempre:

    http://192.168.1.45:8003

(con el esquema http:// explicito).

### Verificacion local antes del taller

Abrir http://localhost:8003 en la laptop donde corre el contenedor. Si carga la
interfaz, el contenedor esta funcionando correctamente y el problema, si lo hay,
es de red entre dispositivos.

---

## Estructura del proyecto

    app_pddl/
      backend/        Servidor FastAPI (Python)
      frontend/       Interfaz web (HTML, CSS, JavaScript puro)
      examples/       Archivos PDDL de dominio y tres problemas
      requirements.txt
      Dockerfile
      docker-compose.yml
      README.md

El frontend es servido por el mismo backend FastAPI: un solo contenedor expone tanto
la API de planificacion como los archivos estaticos de la interfaz web. No se necesita
un servidor web separado (nginx, Apache, etc.).
