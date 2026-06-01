# Reporte de QA — Taller Embodied AI (Componentes A y B)

Fecha: 2026-05-31
Responsable de QA / Integracion: orquestador (Claude Code)

Este reporte consolida la verificacion de los criterios de aceptacion de ambos SRS.
Cada criterio incluye la evidencia con la que se verifico. Lo que no pudo verificarse
automaticamente en este entorno (la GUI de PyBullet) se marca explicitamente como
"requiere verificacion visual del instructor".

Leyenda: [OK] verificado por ejecucion; [VISUAL] requiere ojo humano en la laptop.

---

## Fase 0 — Verificacion previa (antes de implementar)

| Item | Resultado | Evidencia |
|---|---|---|
| Instalacion unified-planning 1.3.0 + up-fast-downward 0.5.2 (sin Java) | [OK] | pip list en venv aislado; wheel binario, sin JDK |
| Dominio + 3 problemas -> 14 / 26 / 30 acciones, SOLVED | [OK] | phase0/validate_pddl.py: SOLVED_SATISFICING 14/26/30 (meta incluye regreso del robot a c_4_4) |
| Caso sin plan -> status no-SOLVED, plan None, sin cuelgue | [OK] | UNSOLVABLE_INCOMPLETELY, plan None |
| Error de sintaxis -> excepcion capturable (pyparsing.ParseException) | [OK] | phase0/validate_pddl.py paso 4 |
| Coherencia byte a byte del PDDL con la guia | [OK] | comparacion automatica de los 4 bloques de la guia vs examples/ |
| Firmas PyBullet vigentes (IK, URDF, control de joints) | [OK] | phase0/verify_pybullet.py en env conda pybullet-lab |

---

## COMPONENTE A — App web PDDL (puerto 8003)

### Criterios de aceptacion del SRS

| # | Criterio | Resultado | Evidencia |
|---|---|---|---|
| A1 | `docker compose up` levanta la app accesible en `http://<IP>:8003` | [OK] | imagen app_pddl-app construida; contenedor mapea 0.0.0.0:8003->8003; GET /api/examples y GET / responden 200 desde el contenedor |
| A2 | Dominio + Problema 1 precargados; "Planificar" -> plan de 14 acciones y lo anima | [OK backend/API] / [VISUAL animacion] | GET /api/examples carga dominio+P1; POST /api/plan P1 -> 14 acciones (termina con el robot de vuelta en c_4_4) |
| A3 | Pegar Problema 2 -> 26 acciones; Problema 3 -> 30; ambos animan | [OK backend/API] / [VISUAL animacion] | POST /api/plan P2 -> 26, P3 -> 30 |
| A4 | La animacion refleja fielmente la secuencia de acciones | [VISUAL] / [OK contrato] | animation.js interpreta mover/recoger/soltar; el plan ahora termina con los mover de regreso a c_4_4 |
| A5 | Caso sin plan -> mensaje claro (meta inalcanzable) | [OK] | POST /api/plan con meta inalcanzable -> {ok:false, tipo:"sin_plan", mensaje claro} |
| A6 | Error de sintaxis -> mensaje claro, no traza cruda, servidor vivo | [OK] | parentesis sin cerrar -> {ok:false, tipo:"error_sintaxis"}; servidor responde despues |
| A7 | Interfaz operable desde un telefono movil | [VISUAL] / [OK diseno] | HTML responsive, viewport, canvas que reescala; sin verificacion fisica en movil aqui |
| A8 | No se requiere internet en runtime; no hay Java en la imagen | [OK] | dentro del contenedor: `which java` -> no instalado; Python 3.11.15; deps instaladas en build (no se requiere red en runtime) |

### Integracion Docker (ejecutada por QA)

| Prueba | Resultado | Detalle |
|---|---|---|
| `docker compose build` | [OK] | imagen app_pddl-app:latest; base python:3.11-slim (Debian, glibc 2.41 >= 2.28); pip install del wheel binario en build |
| `docker compose up -d` | [OK] | contenedor app_pddl-app-1 Up; PORTS 0.0.0.0:8003->8003 (accesible en la LAN) |
| Readiness | [OK] | GET /api/examples -> 200 inmediato |
| Plan 14/26/30 en contenedor | [OK] | POST /api/plan -> 14, 26, 30 (ultima accion: mover a c_4_4) |
| Frontend servido por contenedor | [OK] | GET / -> 200, 8269 bytes |
| Sin Java en la imagen | [OK] | `which java` -> "java no esta instalado" |
| Concurrencia en contenedor (Linux/fork) | [OK] | 25 peticiones concurrentes -> 25/25 correctas en ~5.5 s |

### Verificaciones de integracion ejecutadas por QA

| Prueba | Resultado | Detalle |
|---|---|---|
| GET / sirve index.html | [OK] | HTTP 200, 8269 bytes, text/html |
| Estaticos /css /js servidos localmente | [OK] | styles.css, app.js, animation.js -> HTTP 200 |
| Sin dependencias de CDN en runtime | [OK] | grep de http(s):// y CDNs en frontend/: sin coincidencias |
| GET /api/examples | [OK] | dominio + 3 problemas (p1/p2/p3) |
| POST /api/plan (HTTP real) 14/26/30 | [OK] | num_acciones 14, 26, 30; ok=true |
| RF-07 sin plan / RF-08 error sintaxis (HTTP) | [OK] | tipos sin_plan / error_sintaxis; servidor sigue vivo |
| Body invalido -> 422 | [OK] | Pydantic valida campos faltantes |
| Concurrencia RNF-02 | [OK] | 30 peticiones concurrentes -> 30/30 correctas en ~4.3 s |

### Hallazgo de QA corregido durante la integracion

- DEFECTO (concurrencia): el motor fast-downward de unified-planning no es seguro
  ejecutado concurrentemente en hilos del mismo proceso. Una primera prueba de 20-30
  peticiones simultaneas produjo ~30-45% de respuestas "sin_plan" espurias y errores
  de decodificacion (Fast Downward escribe archivos intermedios en el directorio de
  trabajo, que se compartia entre hilos).
- CORRECCION: cada planificacion se ejecuta ahora en un proceso worker dedicado
  (ProcessPoolExecutor) con directorio de trabajo aislado por peticion (os.chdir al
  tempdir). El handler /api/plan es async y delega al pool con run_in_executor.
- RE-VERIFICACION: 30 peticiones concurrentes -> 30/30 correctas. Documentado en
  ARQUITECTURA_Y_CONTRATOS.md y en el docstring de backend/main.py.

---

## COMPONENTE B — Demo PyBullet dos brazos juegan gato

### Criterios de aceptacion del SRS

| # | Criterio | Resultado | Evidencia |
|---|---|---|---|
| B1 | Al ejecutar, abre GUI de PyBullet con tablero 3x3 y dos brazos visibles | [VISUAL] / [OK escena] | inicializar_escena() carga plane + tablero (lineas debug + placa) + 2 KUKA; camara encuadrada |
| B2 | Los brazos juegan partida completa alternando turnos, colocando X/O por IK | [OK headless] | 3 partidas headless completas; IK + setJointMotorControlArray; marcas estaticas X(rojo)/O(azul) |
| B3 | Detecta y anuncia ganador o empate | [OK] | mensajes "Gana X/O" / "Empate"; minimax vs minimax -> empate (correcto) |
| B4 | La partida puede reiniciarse | [OK] | reiniciar(): removeBody de marcas + estado logico reiniciado; tecla r en GUI |
| B5 | Ritmo permite narracion dentro de ~5 min | [VISUAL] / [OK parametros] | PASOS_* y PAUSA_ENTRE_JUGADAS ajustables; ~9 jugadas por partida |
| B6 | Simulacion estable (sin comportamientos erraticos) | [OK headless] | marcas baseMass=0 (no salen volando); setRealTimeSimulation(0); IK suave; sin excepciones |

### Verificaciones ejecutadas por QA (modo headless, env conda pybullet-lab)

| Prueba | Resultado | Detalle |
|---|---|---|
| Partida headless completa (DIRECT) | [OK] | 3 partidas, 9 turnos c/u, terminan en empate, sin excepciones |
| Logica de gato (tictactoe.py) | [OK] | minimax vs aleatorio: 50/50 victorias de X (nunca pierde); deteccion linea/empate/bloqueo |
| IK alcanza las 9 casillas desde ambos brazos | [OK] | calcular_ik para casillas 0..8 sin excepciones (validacion en verify y en juego) |
| Colocacion fisica de marcas | [OK] | crear_marca con createVisualShape + createMultiBody(baseMass=0) |
| Reinicio | [OK] | tras cada partida se limpian marcas y se reinicia el estado |

### Pendiente de verificacion VISUAL por el instructor (no automatizable aqui)

- Abrir la GUI real: `conda run -n pybullet-lab python demo_gato/gato_pybullet.py`
  y confirmar encuadre de camara, visibilidad de tablero y brazos, y legibilidad a
  distancia para proyeccion (RNF-01).
- Recomendado para el taller: ESTRATEGIA_BRAZO2 = "aleatorio" para que X gane de forma
  visible y la partida sea mas dinamica para narrar.

---

## Entregables

### Componente A (carpeta `app_pddl/`)
- backend/ (FastAPI): main.py, planner.py, schemas.py, __init__.py
- frontend/: index.html, css/styles.css, js/app.js, js/animation.js, vendor/
- examples/: dominio.pddl, problema1.pddl, problema2.pddl, problema3.pddl (identicos a la guia)
- requirements.txt, Dockerfile, docker-compose.yml, .dockerignore, README.md

### Componente B (carpeta `demo_gato/`)
- gato_pybullet.py (script principal), tictactoe.py (logica pura), README.md

### Documentacion de proyecto
- ARQUITECTURA_Y_CONTRATOS.md (decisiones e interfaces; fuente de verdad)
- REPORTE_QA.md (este documento)
- phase0/ (scripts de verificacion de Fase 0; utiles para re-validar)

---

## Resultado global

- Componente A: criterios funcionales y de robustez verificados por ejecucion (API,
  errores, concurrencia, servido de frontend) tanto en local como en el contenedor
  Docker. Despliegue Docker verificado: build sin Java, contenedor en 8003 accesible,
  14/26/30 correctos, 25 peticiones concurrentes correctas. Quedan para verificacion
  VISUAL rapida del instructor: la fidelidad de la animacion en pantalla y la operacion
  fisica en un telefono movil (el contrato de animacion y la simulacion JS ya estan OK).
- Componente B: logica, IK, fisica, deteccion de fin y reinicio verificados en headless.
  Queda para verificacion VISUAL del instructor: la experiencia en la GUI de PyBullet
  (encuadre, legibilidad a distancia).

Conclusion: ambos componentes cumplen sus criterios de aceptacion verificables por
ejecucion. Los unicos puntos abiertos son verificaciones puramente visuales que
requieren la pantalla del instructor (animacion 2D en pantalla/movil y GUI 3D de PyBullet).
