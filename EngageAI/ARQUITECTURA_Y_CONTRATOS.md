# Arquitectura y Contratos — Fuente de verdad de interfaces

Este documento lo produce el rol Arquitecto y es la fuente de verdad de las interfaces
de ambos componentes. Backend, frontend, devops y sim se apegan a el. Cualquier decision
no cubierta por el SRS se resuelve aqui, siempre dentro del alcance del SRS.

Hechos ya verificados en Fase 0 (no re-descubrir):
- unified-planning 1.3.0 + up-fast-downward 0.5.2 via pip. Sin Java.
- Planes validados: P1=8, P2=17, P3=29 acciones, status SOLVED_SATISFICING.
- Caso sin plan: status UNSOLVABLE_INCOMPLETELY, plan None, sin cuelgue.
- Error de sintaxis: PDDLReader lanza pyparsing.ParseException (capturable).
- Extraccion desde el problema parseado (VERIFICADA):
    problem.initial_values -> dict FNode:FNode
      filtrar val.is_bool_constant() and val.bool_constant_value()
      fnode.fluent().name in {"robot-en","caja-en"}; [str(a) for a in fnode.args]
    problem.goals -> lista de FNode; si g.is_and() usar g.args; por nodo:
      node.is_fluent_exp() and node.fluent().name=="caja-en"; [str(x) for x in node.args]
    plan: a.action.name, [str(p) for p in a.actual_parameters]

---

## COMPONENTE A — App web PDDL (puerto 8003)

### Estructura de archivos (cada agente escribe en su zona, sin colisiones)

```
app_pddl/
  backend/
    __init__.py
    main.py            # FastAPI: monta API y sirve estaticos del frontend
    planner.py         # logica de planificacion + extraccion estado/metas/plan
    schemas.py         # modelos Pydantic de request/response
  frontend/
    index.html
    css/styles.css
    js/app.js          # carga ejemplos, llama API, pinta plan, orquesta UI
    js/animation.js    # render de la rejilla 4x4 y reproduccion del plan
    vendor/            # cualquier libreria local (sin CDN). Vacio si se usa JS puro.
  examples/
    dominio.pddl       # YA CREADOS, identicos a la guia. NO modificar.
    problema1.pddl
    problema2.pddl
    problema3.pddl
  requirements.txt
  Dockerfile
  docker-compose.yml
  README.md
```

Decision de stack frontend: HTML/CSS/JavaScript puro (sin framework, sin build step) y
animacion con Canvas 2D. Justificacion: cero dependencias de CDN, carga instantanea en
movil, render simple de una rejilla 4x4 con un robot y hasta 3 cajas. No se requiere SVG.

Decision de servido: el propio FastAPI sirve los estaticos del frontend (un solo contenedor).
- GET /            -> devuelve frontend/index.html
- /css, /js, /vendor -> StaticFiles montados.

### Contrato de la API

Todas las respuestas son JSON. El servidor NUNCA vuelca trazas crudas al cliente.

#### GET /api/examples
Devuelve el dominio y los 3 problemas, leidos de los archivos de examples/ (fuente unica
de verdad; garantiza coherencia byte a byte con la guia).

Respuesta 200:
```json
{
  "dominio": "(define (domain almacen) ...)\n",
  "problemas": [
    { "id": "p1", "nombre": "Problema 1 - una caja",   "problema": "(define (problem almacen-p1) ...)\n" },
    { "id": "p2", "nombre": "Problema 2 - dos cajas",  "problema": "(define (problem almacen-p2) ...)\n" },
    { "id": "p3", "nombre": "Problema 3 - tres cajas", "problema": "(define (problem almacen-p3) ...)\n" }
  ]
}
```
El frontend precarga el area de dominio con `dominio` y el area de problema con `problemas[0].problema`
(Problema 1). "Restablecer ejemplo" vuelve a poner el dominio y el problema actualmente seleccionado.
Un selector permite cargar P2 y P3 en el area de problema (apoyo al taller); el usuario igual puede pegar.

#### POST /api/plan
Request body:
```json
{ "dominio": "<texto PDDL del dominio>", "problema": "<texto PDDL del problema>" }
```

Respuesta 200 con plan (caso exito):
```json
{
  "ok": true,
  "status": "SOLVED_SATISFICING",
  "num_acciones": 8,
  "plan": [
    { "indice": 0, "nombre": "mover",   "parametros": ["robot1","c_4_4","c_3_4"], "texto": "mover(robot1, c_4_4, c_3_4)" },
    { "indice": 2, "nombre": "recoger", "parametros": ["robot1","caja1","c_3_3"], "texto": "recoger(robot1, caja1, c_3_3)" }
  ],
  "estado_inicial": {
    "robot": { "id": "robot1", "celda": "c_4_4" },
    "cajas": [ { "id": "caja1", "celda": "c_3_3" } ]
  },
  "metas": [ { "caja": "caja1", "celda": "c_1_1" } ]
}
```

Respuesta 200 sin plan (RF-07):
```json
{ "ok": false, "tipo": "sin_plan", "mensaje": "No existe un plan para esta meta." }
```

Respuesta 200 error de sintaxis / PDDL invalido (RF-08):
```json
{ "ok": false, "tipo": "error_sintaxis", "mensaje": "El PDDL tiene un error de sintaxis. Revisa los parentesis: cada ( necesita su ). Detalle: <resumen corto>." }
```

Reglas de codigos HTTP:
- 200 para exito, sin_plan y error_sintaxis (son resultados esperados; el frontend lee `ok` y `tipo`).
- 422 solo si el body no cumple el schema (campos faltantes). 500 jamas por entrada del usuario.

`parametros` son nombres limpios de objetos (str). `texto` es para mostrar en el panel del plan:
formato `nombre(p1, p2, p3)`. La animacion usa `nombre` + `parametros`, no `texto`.

### Contrato de animacion (frontend)

Mapeo de celda c_FILA_COL -> rejilla 4x4 (determinista):
- Parsear con regex `^c_(\d+)_(\d+)$` -> fila, col (1..4). Fila 1 = arriba.
- En un canvas cuadrado de lado L: `cell = L/4`; `x = (col-1)*cell`; `y = (fila-1)*cell`.
- Centro de celda: `cx = x + cell/2`, `cy = y + cell/2`.

Estado de animacion inicial: tomar `estado_inicial` (robot y cajas). Marcar visualmente
estacion de carga = celda del robot inicial (o c_4_4) y zona de entrega = celdas en `metas`.

Interpretacion de cada accion del plan, en orden:
- `mover(r, desde, hacia)`  -> robot se traslada (interpolado) de `desde` a `hacia`.
- `recoger(r, c, l)`        -> la caja `c` queda "cargada": sigue al robot.
- `soltar(r, c, l)`         -> la caja `c` se deposita en la celda `l` (queda fija ahi).

Controles: Reproducir, Pausar, Reiniciar (vuelve al estado_inicial), Paso a paso (avanza una accion).
El paso actual se resalta en el panel del plan y corresponde 1:1 con la accion animada.

Degradacion elegante: si una celda referida por el plan no cumple `c_FILA_COL` con 1..4,
mostrar el plan textual igualmente y un aviso "La animacion cubre el universo 4x4 estandar".
Nunca romper: el panel del plan siempre se muestra.

### Backend: detalles de implementacion

- Aislar temporales por peticion: `tempfile.TemporaryDirectory()`, escribir dominio.pddl y
  problema.pddl, parsear, planificar, y limpiar. Soporta concurrencia (RF-09/RNF-02).
- Concurrencia sin bloquear el event loop: la planificacion es CPU/IO sincrona; ejecutarla en
  threadpool. En FastAPI, definir el handler de /api/plan como `def` (no `async def`) para que
  corra en threadpool, o usar `await run_in_threadpool(...)`. Elegir una y documentarla.
- RF-08: envolver parse en try/except y capturar `pyparsing.ParseException` (y Exception
  general como red de seguridad) -> tipo "error_sintaxis", mensaje corto y claro, sin traza.
- RF-07: tras solve, si `result.plan is None` o `not result.status.name.startswith("SOLVED")`
  -> tipo "sin_plan".
- Silenciar banner de creditos: `get_environment().credits_stream = None` al inicio.
- Importante: el dominio almacen se llama igual en los 3 problemas; cada peticion es
  independiente, no cachear estado entre peticiones.

### Requisitos de empaquetado (devops)

- `requirements.txt`: fastapi, uvicorn[standard], unified-planning==1.3.0, up-fast-downward==0.5.2,
  pydantic (lo trae fastapi). Fijar versiones.
- `Dockerfile`: base python:3.11-slim (Debian, NO instalar Java). pip install -r requirements.txt en
  build (deja el wheel binario de fast-downward dentro de la imagen -> runtime sin internet). Copiar
  app. Exponer 8003. CMD uvicorn backend.main:app --host 0.0.0.0 --port 8003.
  HECHO VERIFICADO EN FASE 0 sobre los wheels (CRITICO):
  - unified-planning 1.3.0 es wheel pure-python (py3-none-any): cualquier Python 3 sirve.
  - up-fast-downward 0.5.2 publica UN solo wheel: up_fast_downward-0.5.2-py3-none-
    manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl -> ABI-agnostico (cualquier Python 3) pero
    EXIGE glibc >= 2.28. NO existe wheel para manylinux2014 (glibc 2.17).
  - Por tanto: usar imagen Debian (python:3.11-slim / bookworm, glibc 2.36 >= 2.28). PROHIBIDO
    Alpine (musl libc: rechaza wheels manylinux y forzaria compilar). Cualquier python:3.x-slim
    sirve por ser el wheel py3-none; se fija 3.11-slim por estabilidad.
- `docker-compose.yml`: servicio `app`, build ., ports "8003:8003", restart unless-stopped.
- README: requisitos, `docker compose up --build`, como obtener IP (ipconfig en Windows -> IPv4),
  URL http://<IP>:8003 para asistentes, troubleshooting de red (AP isolation -> plan B hotspot),
  firewall de Windows permitiendo el puerto 8003.

---

## COMPONENTE B — Demo PyBullet dos brazos juegan gato

FIRMAS VERIFICADAS EN FASE 0 (env conda pybullet-lab, Python 3.10, API 202010061):
- kuka_iiwa/model.urdf en pybullet_data: 7 joints revolutos, link del efector = indice 6.
- p.calculateInverseKinematics(body, eeLinkIndex, targetPos)            -> 7 valores articulares.
  p.calculateInverseKinematics(body, eeLinkIndex, targetPos, targetOrn) -> tambien valido.
- p.setJointMotorControl2(bodyUniqueId, jointIndex, p.POSITION_CONTROL, targetPosition=, force=)
- p.setJointMotorControlArray(bodyUniqueId, jointIndices, p.POSITION_CONTROL, targetPositions=, forces=)
- Marcas: p.createVisualShape(GEOM_BOX/GEOM_CYLINDER, ...) + p.createMultiBody(baseMass=0,
  baseVisualShapeIndex=, basePosition=).
- p.connect(p.GUI) para la demo; p.setAdditionalSearchPath(pybullet_data.getDataPath()).
- Disponibles tambien: plane.urdf, franka_panda/panda.urdf.

ENTORNO DE EJECUCION (importante, verificado): en Windows pybullet NO tiene wheel binario en
PyPI (intentar `pip install pybullet` con Python 3.13 falla por falta de compilador C++).
Usar el env conda `pybullet-lab` (Python 3.10) que ya tiene pybullet funcional, o crear un env
Python 3.10/3.11 con compilador disponible. El README de B debe documentar esto.

### Estructura de archivos

```
demo_gato/
  gato_pybullet.py   # script principal de la demo (escena, IK, turnos, GUI)
  tictactoe.py       # logica pura del juego (minimax) - sin dependencia de pybullet
  README.md
```

### Decisiones de diseno (firmes)

- URDF: kuka_iiwa/model.urdf de pybullet_data (sin assets externos). 7 joints, efector = link 6.
- Escena: plane.urdf + tablero 3x3 dibujado con lineas (addUserDebugLine) o placas finas,
  centrado en el origen, en el plano XY a z pequeno. Los dos brazos en lados opuestos del tablero.
- Posicion de brazos: separados en X de modo que ambos alcancen las 9 casillas. El KUKA iiwa
  tiene alcance ~0.8 m; tablero de lado ~0.3 m centrado, brazos a ~0.0 en una orilla. El agente
  ajusta basePosition de cada brazo y valida que la IK alcanza las 9 casillas (esquinas incluidas).
- Brazo 1 = X (marca roja, GEOM_BOX delgada o cruz); Brazo 2 = O (marca azul, GEOM_CYLINDER).
- Colocar marca: IK al centro de la casilla (con orientacion del efector hacia abajo, opcional),
  mover por POSITION_CONTROL en varios stepSimulation para movimiento suave, descender, "soltar"
  la marca como cuerpo estatico (baseMass=0) en la casilla, regresar a pose neutra.
- Logica de juego en tictactoe.py: minimax (juego perfecto) -> produce partidas razonables y a
  menudo empate; aceptable para demo. Estrategia configurable (minimax | aleatorio).
- Parametros configurables al inicio del archivo: PASOS_POR_MOVIMIENTO (velocidad), PAUSA_ENTRE_JUGADAS,
  posiciones de los brazos, ALTURA_APROX/ALTURA_COLOCACION, tamano y centro del tablero, estrategia.
- Camara: p.resetDebugVisualizerCamera encuadrada al tablero (distancia, yaw, pitch, target).
- Controles de teclado (p.getKeyboardEvents), documentados: r = reiniciar partida, p o espacio =
  pausa/continuar, q o ESC = salir. Texto de estado en consola en espanol, sin emojis
  (turno actual, casilla jugada, resultado: "Gana X" / "Gana O" / "Empate").
- Estabilidad (RNF-02): marcas con baseMass=0 (estaticas, no salen volando); movimientos IK
  suaves y acotados; setRealTimeSimulation(0) y avanzar con stepSimulation a ritmo controlado.
- Ritmo apto para narracion: una partida completa dentro de ~5 min; movimientos perceptibles.
```
