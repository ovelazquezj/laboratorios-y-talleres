# SRS — Aplicación Web PDDL: Editor y Planificador de Almacén 4x4

**Documento:** Especificación de Requisitos de Software (SRS)
**Proyecto:** Taller de captación — Ingeniería en IA, Global University
**Componente:** Aplicación web editor/ejecutor de PDDL con animación
**Versión:** 2.0
**Destinatario:** Agente de desarrollo (Claude Code)
**Estándar de referencia:** IEEE 830 (adaptado)

> Cambio respecto a v1.0: la aplicación deja de ser un ejecutor de problemas fijos
> y pasa a ser un editor de PDDL al estilo de editor.planning.domains, reducido a lo
> esencial. El usuario pega/edita PDDL real (dominio y problema) y lo ejecuta. El
> universo de animación está acotado por diseño a una rejilla 4x4 conocida.

---

## 1. Introducción

### 1.1 Propósito

Especificar una aplicación web que permita a los asistentes de un taller pegar y editar
código PDDL real (un dominio y un problema), ejecutarlo con un planificador automático
(Fast Downward) y observar el plan resultante tanto en texto como en una animación 2D
sobre una rejilla de almacén de 4x4.

El objetivo pedagógico es demostrar el paradigma declarativo: el usuario no escribe la
secuencia de pasos del robot (no hay if-then-else); declara un estado inicial y una meta
en PDDL, y el planificador deriva la secuencia de acciones.

### 1.2 Alcance

La aplicación:

- Sirve una interfaz web responsive accesible desde teléfonos y laptops en la red local.
- Presenta dos áreas de texto editables: una para el dominio PDDL y otra para el problema PDDL.
- Permite ejecutar el planificador sobre el PDDL que el usuario tenga en las áreas de texto.
- Muestra el plan resultante como secuencia legible de acciones.
- Anima el plan paso a paso sobre una rejilla 2D de 4x4.
- Maneja errores de sintaxis PDDL y el caso sin plan con mensajes claros.

El usuario edita PDDL libremente. La animación está garantizada para el universo acotado
descrito en la sección 3.2 (rejilla 4x4, nomenclatura de celdas conocida); ese universo es
el que la guía de ejercicios entrega ya escrito para copiar.

### 1.3 Definiciones

- PDDL: Planning Domain Definition Language. Lenguaje declarativo de planificación.
- Dominio: tipos, predicados y acciones del mundo (qué puede pasar).
- Problema: objetos, estado inicial y meta (qué resolver).
- Plan: secuencia de acciones que lleva del estado inicial a la meta.
- Planificador (solver): programa que busca un plan. Aquí: Fast Downward.

### 1.4 Referencias

- McDermott et al. (1998). PDDL — The Planning Domain Definition Language. Yale Center for Computational Vision and Control.
- Helmert, M. (2006). The Fast Downward Planning System. Journal of Artificial Intelligence Research, 26, 191-246.
- AIPlan4EU. unified-planning (documentación oficial): https://unified-planning.readthedocs.io
- AIPlan4EU. up-fast-downward: https://github.com/aiplan4eu/up-fast-downward
- Muise, C. PDDL Editor (referencia de modelo de interacción): https://editor.planning.domains

---

## 2. Descripción general

### 2.1 Perspectiva del producto

Sistema autocontenido desplegado con Docker Compose en la laptop del instructor. Expone un
servidor HTTP en el puerto 8003. Los asistentes acceden vía http://<IP_DEL_INSTRUCTOR>:8003.

No requiere conexión a internet en tiempo de ejecución. Todas las dependencias quedan dentro
de la imagen Docker.

### 2.2 Stack verificado

Las siguientes versiones y hechos fueron verificados mediante ejecución real, no asumidos:

- unified-planning 1.3.0 y up-fast-downward 0.5.2 se instalan vía pip.
- up-fast-downward se distribuye como wheel binario (Fast Downward compilado). NO requiere
  Java ni JDK en la imagen. No instalar Java.
- La API usada y verificada: unified_planning.io.PDDLReader().parse_problem(dominio, problema)
  y unified_planning.shortcuts.OneshotPlanner(name='fast-downward').solve(problem).
- El resultado expone result.status y result.plan; cuando hay plan, result.plan.actions es la
  lista de acciones, cada una con .action.name y .actual_parameters.
- Caso sin plan: status distinto de SOLVED_* (p. ej. UNSOLVABLE_INCOMPLETELY) y plan None,
  sin cuelgue.

> El agente debe confirmar estas firmas contra la versión que instale, pero estas son las
> verificadas y funcionales al momento de redactar este SRS.

### 2.3 Usuarios

- Asistentes del taller: jóvenes de preparatoria sin conocimientos de planificación. Copian
  PDDL desde la guía, lo pegan, ejecutan, observan y opcionalmente editan.
- Instructor: despliega y administra.

### 2.4 Restricciones

- Frontend operable en navegadores móviles modernos (Chrome/Safari) y de escritorio.
- Servidor en una sola laptop; soportar 20-40 clientes concurrentes.
- Planificación por ejecución < 5 s en hardware de laptop (los problemas del universo acotado
  generan planes de 14 a 30 acciones, resueltos en menos de un segundo en la validación).
- Puerto fijo 8003.
- Sin emojis en interfaz ni textos.

### 2.5 Supuestos y dependencias

- La red local permite conexiones entre dispositivos (sin AP isolation). Fuera del alcance del software.

---

## 3. Requisitos específicos

### 3.1 Requisitos funcionales

RF-01 — Editor de dominio. La interfaz debe ofrecer un área de texto editable para el dominio
PDDL. Debe venir precargada con el dominio de almacén validado (ver 3.2).

RF-02 — Editor de problema. La interfaz debe ofrecer un área de texto editable para el problema
PDDL. Debe venir precargada con el Problema 1 validado.

RF-03 — Ejecución de la planificación. Un botón "Planificar" envía el contenido de ambas áreas
al backend, que construye el problema con unified-planning, invoca Fast Downward y obtiene el plan.

RF-04 — Presentación del plan. El sistema muestra el plan como lista ordenada y legible de
acciones con sus parámetros (ej.: mover(robot1 c_4_4 c_3_4), recoger(robot1 caja1 c_3_3)).

RF-05 — Animación del plan. El sistema anima el plan sobre una rejilla 2D de 4x4: el robot se
desplaza entre celdas adyacentes, recoge y deposita cajas, reflejando cada acción en orden.

RF-06 — Controles de animación. El usuario puede reproducir, pausar, reiniciar y avanzar paso a
paso. Cada paso resaltado corresponde a la acción mostrada en la lista del plan.

RF-07 — Caso sin plan. Si el planificador no encuentra plan (status distinto de SOLVED_*), el
sistema informa de forma clara ("No existe un plan para esta meta") sin volcar trazas crudas.

RF-08 — Errores de sintaxis PDDL. Si el PDDL pegado tiene errores de sintaxis, el sistema captura
la excepción del parser y muestra un mensaje claro en lenguaje llano indicando, en lo posible, la
naturaleza del error, sin volcar la traza completa de Python al usuario.

RF-09 — Independencia entre clientes. Cada dispositivo opera su propia sesión; la edición o
ejecución de un asistente no afecta a las de otros. No hay estado compartido entre clientes.

RF-10 — Restablecer ejemplo. Un control permite restaurar el dominio y el problema de ejemplo
precargados, por si el usuario rompe el contenido y quiere volver al punto de partida.

### 3.2 Universo acotado y PDDL validado

El universo de animación es fijo y conocido. El agente debe usar EXACTAMENTE este dominio y estos
problemas como contenido precargado y como base de la animación. Fueron validados ejecutándolos
con Fast Downward. Cada meta incluye, además de las cajas en la zona de entrega, el regreso del
robot a su estación de carga c_4_4 (P1: 14 acciones, P2: 26, P3: 30; todos SOLVED).

Nomenclatura de celdas: c_FILA_COL, con FILA y COL de 1 a 4. Fila 1 = arriba, fila 4 = abajo.
- Esquina superior izquierda = c_1_1 (zona de entrega).
- Esquina inferior derecha = c_4_4 (estación de carga del robot).
Conectividad ortogonal bidireccional entre celdas adyacentes (sin diagonales): 24 aristas.

La animación mapea cada celda c_FILA_COL a su posición en la rejilla 4x4 de forma determinista.
El robot inicia en c_4_4. La zona de entrega ocupa celdas de la esquina superior izquierda, una
por caja, para que las cajas se vean lado a lado y no encimadas.

#### Dominio (precargado, validado)

```
(define (domain almacen)
  (:requirements :strips :typing)

  (:types
    robot
    caja
    ubicacion
  )

  (:predicates
    (robot-en ?r - robot ?l - ubicacion)
    (caja-en ?c - caja ?l - ubicacion)
    (conectado ?desde - ubicacion ?hacia - ubicacion)
    (cargando ?r - robot ?c - caja)
    (libre ?r - robot)
  )

  (:action mover
    :parameters (?r - robot ?desde - ubicacion ?hacia - ubicacion)
    :precondition (and
      (robot-en ?r ?desde)
      (conectado ?desde ?hacia)
    )
    :effect (and
      (not (robot-en ?r ?desde))
      (robot-en ?r ?hacia)
    )
  )

  (:action recoger
    :parameters (?r - robot ?c - caja ?l - ubicacion)
    :precondition (and
      (robot-en ?r ?l)
      (caja-en ?c ?l)
      (libre ?r)
    )
    :effect (and
      (not (caja-en ?c ?l))
      (not (libre ?r))
      (cargando ?r ?c)
    )
  )

  (:action soltar
    :parameters (?r - robot ?c - caja ?l - ubicacion)
    :precondition (and
      (robot-en ?r ?l)
      (cargando ?r ?c)
    )
    :effect (and
      (caja-en ?c ?l)
      (libre ?r)
      (not (cargando ?r ?c))
    )
  )
)
```

#### Bloque de conectividad (parte del :init de todos los problemas)

```
    (conectado c_1_1 c_2_1) (conectado c_1_1 c_1_2)
    (conectado c_1_2 c_1_1) (conectado c_1_2 c_2_2) (conectado c_1_2 c_1_3)
    (conectado c_1_3 c_1_2) (conectado c_1_3 c_2_3) (conectado c_1_3 c_1_4)
    (conectado c_1_4 c_1_3) (conectado c_1_4 c_2_4)
    (conectado c_2_1 c_1_1) (conectado c_2_1 c_3_1) (conectado c_2_1 c_2_2)
    (conectado c_2_2 c_1_2) (conectado c_2_2 c_2_1) (conectado c_2_2 c_3_2) (conectado c_2_2 c_2_3)
    (conectado c_2_3 c_1_3) (conectado c_2_3 c_2_2) (conectado c_2_3 c_3_3) (conectado c_2_3 c_2_4)
    (conectado c_2_4 c_1_4) (conectado c_2_4 c_2_3) (conectado c_2_4 c_3_4)
    (conectado c_3_1 c_2_1) (conectado c_3_1 c_4_1) (conectado c_3_1 c_3_2)
    (conectado c_3_2 c_2_2) (conectado c_3_2 c_3_1) (conectado c_3_2 c_4_2) (conectado c_3_2 c_3_3)
    (conectado c_3_3 c_2_3) (conectado c_3_3 c_3_2) (conectado c_3_3 c_4_3) (conectado c_3_3 c_3_4)
    (conectado c_3_4 c_2_4) (conectado c_3_4 c_3_3) (conectado c_3_4 c_4_4)
    (conectado c_4_1 c_3_1) (conectado c_4_1 c_4_2)
    (conectado c_4_2 c_3_2) (conectado c_4_2 c_4_1) (conectado c_4_2 c_4_3)
    (conectado c_4_3 c_3_3) (conectado c_4_3 c_4_2) (conectado c_4_3 c_4_4)
    (conectado c_4_4 c_3_4) (conectado c_4_4 c_4_3)
```

#### Problema 1 (precargado, validado: 14 acciones)

Objetos: robot1, caja1, las 16 celdas. Init: robot en c_4_4, libre, caja1 en c_3_3, conectividad.
Goal: (and (caja-en caja1 c_1_1) (robot-en robot1 c_4_4)).

#### Problema 2 (validado: 26 acciones)

Objetos: robot1, caja1, caja2, las 16 celdas. Init: robot en c_4_4, libre, caja1 en c_3_3,
caja2 en c_2_4, conectividad. Goal: (and (caja-en caja1 c_1_1) (caja-en caja2 c_1_2)
(robot-en robot1 c_4_4)).

#### Problema 3 (validado: 30 acciones)

Objetos: robot1, caja1, caja2, caja3, las 16 celdas. Init: robot en c_4_4, libre, caja1 en c_4_1,
caja2 en c_3_3, caja3 en c_2_4, conectividad. Goal: (and (caja-en caja1 c_1_1)
(caja-en caja2 c_1_2) (caja-en caja3 c_2_1) (robot-en robot1 c_4_4)).

> El texto completo de los tres problemas está en la guía de ejercicios, que es la fuente de
> verdad del contenido que copia el asistente. El agente debe mantener coherencia byte a byte
> con la guía.

### 3.3 Requisitos de animación

- Rejilla 4x4 dibujada con celdas etiquetadas (c_1_1 ... c_4_4) o con coordenadas legibles.
- Robot distinguible; cajas distinguibles entre sí (color/etiqueta caja1, caja2, caja3).
- Estación de carga (c_4_4) y zona de entrega (esquina superior izquierda) señaladas visualmente.
- La animación interpreta las acciones del plan: mover desplaza el robot a la celda destino;
  recoger adjunta la caja al robot; soltar deposita la caja en la celda actual.
- El mapeo acción-a-render se basa en la nomenclatura c_FILA_COL del universo acotado.
- Si el plan proviene de un PDDL editado que respeta el dominio y la nomenclatura, la animación
  funciona. Si el usuario altera la nomenclatura de celdas, el plan textual debe seguir
  mostrándose aunque la animación pueda no representar celdas desconocidas; en ese caso, degradar
  con elegancia (mostrar plan textual, advertir que la animación cubre el universo 4x4 estándar).

### 3.4 Requisitos de interfaz

Frontend:
- Página responsive servida por el backend.
- Componentes: área de texto de dominio, área de texto de problema, botón "Planificar", botón
  "Restablecer ejemplo", panel del plan (lista de acciones), rejilla 2D 4x4, controles de animación.
- Sin dependencias de CDN en runtime: empaquetar o servir localmente toda librería JS/CSS.
- La animación 2D puede implementarse con Canvas o SVG; el agente elige justificando simplicidad
  y rendimiento móvil.

Backend (API):
- Endpoint que recibe dominio + problema (texto PDDL) y devuelve el plan estructurado en JSON
  (lista de acciones con nombre y parámetros) apto para alimentar la animación, o un objeto de
  error claro (sin plan / error de sintaxis).
- Respuestas en JSON. Manejo explícito de RF-07 y RF-08.
- Por simplicidad puede escribir el PDDL recibido a archivos temporales por petición y usar
  PDDLReader().parse_problem(...); aislar temporales por petición para soportar concurrencia.

### 3.5 Requisitos no funcionales

- RNF-01 Rendimiento: planificación < 5 s; respuesta de la API < 1 s para los problemas del universo.
- RNF-02 Concurrencia: 20-40 clientes; planificaciones concurrentes sin bloquear el servidor.
- RNF-03 Portabilidad: docker compose up levanta todo sin pasos manuales.
- RNF-04 Usabilidad: comprensible para usuarios sin formación técnica; textos en español.
- RNF-05 Robustez: errores de sintaxis, sin plan y de red manejados sin caídas del servidor.
- RNF-06 Sin estado persistente: no requiere base de datos.

### 3.6 Stack tecnológico (obligatorio)

- Backend: Python con FastAPI.
- Planificación: unified-planning + up-fast-downward (pip dentro de la imagen). Sin Java.
- Frontend: HTML/CSS/JavaScript responsive; animación con Canvas o SVG.
- Despliegue: Docker + Docker Compose, puerto 8003.
- El frontend puede ser servido por el propio FastAPI (estáticos) para un único contenedor.

---

## 4. Entregables del agente

1. Código backend FastAPI.
2. Frontend web responsive con editor, plan, rejilla 4x4 animada y controles.
3. Dominio y tres problemas precargados, coherentes byte a byte con la guía de ejercicios.
4. Dockerfile y docker-compose.yml (puerto 8003), sin Java, ejecutables con un comando.
5. README con requisitos, despliegue, cómo obtener la IP, URL para asistentes y problemas de red.

---

## 5. Criterios de aceptación

- docker compose up levanta la app accesible en http://<IP>:8003 desde otro dispositivo de la LAN.
- El dominio y el Problema 1 vienen precargados; "Planificar" produce el plan de 14 acciones y lo anima.
- Pegar el Problema 2 produce 26 acciones; el Problema 3 produce 30; ambos se animan correctamente.
- La animación refleja fielmente la secuencia de acciones de cada plan.
- El caso sin plan se maneja con mensaje claro (verificable con una meta inalcanzable).
- Un error de sintaxis PDDL produce mensaje claro, no traza cruda, y el servidor sigue vivo.
- La interfaz es operable desde un teléfono móvil.
- No se requiere internet en runtime. No hay Java en la imagen.

---

## 6. Fuera de alcance

- Autenticación, persistencia de sesiones, multipestaña, plugins (a diferencia del editor de referencia).
- Integración con la demo de PyBullet (componente independiente).
