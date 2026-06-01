# Guía de Ejercicios — Programar un Robot con PDDL

**Taller de Embodied AI — Ingeniería en Inteligencia Artificial, Global University**

En esta actividad vas a programar un robot de almacén de una forma que probablemente
no esperas: sin escribir ni una sola instrucción de "si pasa esto, haz aquello". En vez
de decirle al robot los pasos, le vas a describir el mundo y lo que quieres lograr, y un
programa llamado planificador va a descubrir los pasos por ti.

No necesitas saber programar. Vas a copiar el código que está en esta guía, pegarlo en la
aplicación, y ejecutarlo. Después, si quieres, vas a cambiar pequeñas cosas para ver qué pasa.

---

## Parte 1 — La idea que vas a comprobar hoy

Imagina un almacén visto desde arriba como una cuadrícula de 4 por 4 casillas.

- El robot empieza en su estación de carga, en la esquina inferior derecha.
- Hay cajas repartidas por el almacén.
- Tú quieres que las cajas terminen en la zona de entrega, la esquina superior izquierda.
- Y que, una vez movidas todas las cajas, el robot regrese a su estación de carga.

La forma tradicional de programar esto sería escribir cada paso a mano: avanza, gira,
recoge, avanza, suelta. Si cambias una caja de lugar, reescribes todo. Eso es programación
imperativa: tú dictas el cómo.

Hoy vas a usar otra forma, llamada planificacion automatica, escrita en un lenguaje llamado
PDDL. Le das al sistema tres cosas y el planificador hace el resto:

1. El dominio: las reglas del mundo. Qué sabe hacer el robot (mover, recoger, soltar).
2. El estado inicial: cómo está el almacén al empezar (dónde está el robot, dónde las cajas).
3. La meta: qué quieres lograr (las cajas en la zona de entrega y el robot de vuelta en su estación de carga).

Con eso, el planificador Fast Downward calcula solo la secuencia de acciones. A esa
secuencia se le llama plan.

La frase que queremos que te lleves a casa:

> Tú declaras QUÉ quieres lograr. La máquina descubre CÓMO lograrlo.

---

## Parte 2 — Cómo se nombran las casillas

Cada casilla se llama c_FILA_COLUMNA. La fila 1 es la de arriba, la fila 4 la de abajo.

```
        col1     col2     col3     col4
fila1  c_1_1    c_1_2    c_1_3    c_1_4     <- zona de entrega (esquina sup. izq.: c_1_1)
fila2  c_2_1    c_2_2    c_2_3    c_2_4
fila3  c_3_1    c_3_2    c_3_3    c_3_4
fila4  c_4_1    c_4_2    c_4_3    c_4_4     <- estacion de carga del robot (c_4_4)
```

El robot solo puede moverse entre casillas vecinas (arriba, abajo, izquierda, derecha; no en
diagonal). Eso se le dice al sistema con la palabra "conectado".

---

## Parte 3 — El dominio (las reglas del robot)

Esto define lo que el robot puede hacer. Léelo con calma; abajo te lo explico parte por parte.
Este bloque NO necesitas cambiarlo. Ya viene cargado en la aplicación.

```pddl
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

### Qué significa cada parte

- (define (domain almacen)): le pone nombre al mundo. Se llama "almacen".

- (:requirements :strips :typing): le dice al planificador qué funciones del lenguaje vamos a
  usar. :strips es lo básico (acciones con condiciones y efectos). :typing nos deja clasificar
  las cosas por tipo. No te preocupes por memorizarlo.

- (:types): los tipos de cosas que existen. Aquí hay tres: robot, caja y ubicacion (las casillas).

- (:predicates): los hechos que pueden ser verdaderos o falsos sobre el mundo. Son como casillas
  de verificación que describen la situación:
  - (robot-en ?r ?l): el robot ?r está en la casilla ?l.
  - (caja-en ?c ?l): la caja ?c está en la casilla ?l.
  - (conectado ?desde ?hacia): se puede ir directo de una casilla a otra vecina.
  - (cargando ?r ?c): el robot ?r lleva cargada la caja ?c.
  - (libre ?r): el robot ?r no lleva ninguna caja.
  El signo ? indica un hueco que se rellena con un objeto concreto (por ejemplo robot1 o caja1).

- (:action ...): aquí está lo importante. Cada acción tiene tres partes:
  - :parameters: qué cosas participan.
  - :precondition: qué tiene que ser verdad ANTES para poder hacerla.
  - :effect: qué cambia DESPUÉS de hacerla.

  Leamos "recoger" en español natural:
  > Para que el robot recoja una caja, tiene que estar en la misma casilla que la caja y tener
  > las manos libres. Despues de recogerla, la caja ya no esta en el suelo, el robot deja de
  > estar libre y pasa a cargar la caja.

  Eso es todo. No le dijimos al robot CUÁNDO recoger ni en qué orden. Solo qué significa recoger.
  El planificador usará estas reglas para armar la secuencia.

---

## Parte 4 — Conéctate a la aplicación

1. Conéctate a la red local que indique el instructor.
2. Abre el navegador (Chrome, Safari, el que uses).
3. Escribe la dirección que te dé el instructor:

   ```
   http://<IP-DEL-INSTRUCTOR>:8003
   ```

   El puerto siempre es 8003. Incluye http:// al inicio.
4. Verás dos áreas de texto (una para el dominio, otra para el problema), un botón Planificar y
   una cuadrícula. El dominio y el primer problema ya vienen cargados.

Si no carga, revisa "Si algo sale mal" al final.

---

## Parte 5 — Ejercicio 1: una caja (lo haremos juntos)

Este problema ya viene cargado. Pégalo si hace falta en el área de problema:

```pddl
(define (problem almacen-p1)
  (:domain almacen)

  (:objects
    robot1 - robot
    caja1 - caja
    c_1_1 c_1_2 c_1_3 c_1_4
    c_2_1 c_2_2 c_2_3 c_2_4
    c_3_1 c_3_2 c_3_3 c_3_4
    c_4_1 c_4_2 c_4_3 c_4_4 - ubicacion
  )

  (:init
    (robot-en robot1 c_4_4)
    (libre robot1)
    (caja-en caja1 c_3_3)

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
  )

  (:goal (and
    (caja-en caja1 c_1_1)
    (robot-en robot1 c_4_4)
  ))
)
```

### Cómo leer el problema

- (:objects): las cosas concretas que existen en este problema. Un robot (robot1), una caja
  (caja1) y las 16 casillas.
- (:init): cómo empieza todo. El robot en c_4_4, con las manos libres, la caja en c_3_3, y la
  lista de conexiones entre casillas (qué casilla es vecina de cuál).
- (:goal): lo que queremos lograr. Que la caja1 termine en c_1_1, la esquina de entrega, y que el
  robot regrese a c_4_4, su estación de carga.

### Pasos

1. Asegúrate de que el área de problema tiene este texto.
2. Antes de ejecutar, piensa: ¿qué pasos darías tú?
3. Pulsa Planificar.
4. Lee el plan que aparece. Verás algo como: el robot se mueve hacia la caja, la recoge, viaja a
   la esquina, la suelta y regresa a su estación de carga. Son alrededor de 14 acciones.
5. Pulsa Reproducir y observa la animación en la cuadrícula.
6. Usa Paso a paso para ver cómo cada línea del plan corresponde a un movimiento.

Reflexiona: tú no escribiste estos pasos. Solo dijiste "quiero la caja en c_1_1". El planificador
encontró el resto.

---

## Parte 6 — Ejercicio 2: dos cajas (por tu cuenta)

Borra el problema anterior y pega este. Lo único que cambió respecto al anterior está marcado en
los comentarios; la lista de conexiones es la misma.

```pddl
(define (problem almacen-p2)
  (:domain almacen)

  (:objects
    robot1 - robot
    caja1 caja2 - caja
    c_1_1 c_1_2 c_1_3 c_1_4
    c_2_1 c_2_2 c_2_3 c_2_4
    c_3_1 c_3_2 c_3_3 c_3_4
    c_4_1 c_4_2 c_4_3 c_4_4 - ubicacion
  )

  (:init
    (robot-en robot1 c_4_4)
    (libre robot1)
    (caja-en caja1 c_3_3)
    (caja-en caja2 c_2_4)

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
  )

  (:goal (and
    (caja-en caja1 c_1_1)
    (caja-en caja2 c_1_2)
    (robot-en robot1 c_4_4)
  ))
)
```

Qué cambió: ahora hay dos cajas (caja1 y caja2 en :objects), una segunda caja en el :init
(caja2 en c_2_4) y tres metas en el :goal: cada caja a una casilla de la zona de entrega, y el
robot de vuelta en c_4_4, su estación de carga.

Planifica y observa:
- El plan es más largo (alrededor de 26 acciones). ¿Por qué?
- El robot lleva una caja a la vez (la regla dice que solo puede cargar una). Fíjate cómo entrega
  la primera, regresa por la segunda.
- ¿En qué orden las movió? ¿Tú lo habrías hecho igual?

---

## Parte 7 — Ejercicio 3: tres cajas (por tu cuenta)

Pega este. Tres cajas, con orígenes más repartidos, incluida una en la esquina opuesta.

```pddl
(define (problem almacen-p3)
  (:domain almacen)

  (:objects
    robot1 - robot
    caja1 caja2 caja3 - caja
    c_1_1 c_1_2 c_1_3 c_1_4
    c_2_1 c_2_2 c_2_3 c_2_4
    c_3_1 c_3_2 c_3_3 c_3_4
    c_4_1 c_4_2 c_4_3 c_4_4 - ubicacion
  )

  (:init
    (robot-en robot1 c_4_4)
    (libre robot1)
    (caja-en caja1 c_4_1)
    (caja-en caja2 c_3_3)
    (caja-en caja3 c_2_4)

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
  )

  (:goal (and
    (caja-en caja1 c_1_1)
    (caja-en caja2 c_1_2)
    (caja-en caja3 c_2_1)
    (robot-en robot1 c_4_4)
  ))
)
```

Planifica y observa:
- Este es el plan más largo (alrededor de 30 acciones). Cuéntalas.
- El robot a veces hace rodeos que parecen raros pero son necesarios para respetar las conexiones.
- Imagina cuántas instrucciones if-then-else necesitarías para programar esto a mano. El
  planificador lo resolvió solo, a partir de tres metas.

---

## Parte 8 — Atrévete a editar (opcional)

Ahora cambia cosas tú y vuelve a planificar. Sugerencias seguras:

1. Mueve una caja de lugar. En el :init cambia, por ejemplo, (caja-en caja1 c_3_3) por
   (caja-en caja1 c_1_4). Planifica de nuevo y mira cómo cambia el plan completo. No tocaste
   ningún paso: solo dijiste dónde empieza la caja.

2. Cambia una meta. En el :goal cambia (caja-en caja1 c_1_1) por (caja-en caja1 c_4_1).
   El robot ahora llevará la caja a otra esquina. Otra vez: cambiaste el QUÉ, no el CÓMO.

3. Pon una meta imposible a propósito. Cambia una caja en el :init a una casilla y pide en el
   :goal algo que el robot no pueda lograr (por ejemplo, déjalo igual pero quítale al robot la
   forma de llegar... esto es difícil de romper en esta cuadrícula). Si alguna vez ves el mensaje
   "No existe un plan para esta meta", significa justo eso: con las reglas y la situación dadas,
   no hay forma de cumplir la meta.

Regla de oro al editar: respeta los paréntesis. Cada ( debe tener su ). Si algo falla, usa el
botón Restablecer ejemplo para volver al punto de partida.

---

## Parte 9 — La gran conclusión

En los tres ejercicios, las reglas del robot (el dominio: mover, recoger, soltar) nunca
cambiaron. Lo único que cambió fue la situación y la meta. No reprogramaste al robot ni una sola
vez. Solo cambiaste qué querías, y el planificador encontró cómo.

Eso es la programación declarativa y la planificación automática. Es una de las muchas caras de
la Inteligencia Artificial que vas a aprender a dominar en la carrera, mucho más allá de los
chatbots: robots de logística, vehículos autónomos y misiones espaciales se programan así.

---

## Si algo sale mal — Guía de errores comunes

La página no carga.
- Verifica que estás en la misma red que indicó el instructor (no en tus datos móviles).
- Revisa la dirección: http:// al inicio (no https://), la IP correcta y :8003 al final.
- Recarga. Si sigue sin abrir, avisa al instructor: la red de la sala puede bloquear conexiones
  entre dispositivos.

Escribí la dirección pero el navegador busca en Google.
- Te faltó http:// al principio. Sin eso, el navegador cree que es una búsqueda.

Pulsé Planificar y aparece un error de sintaxis.
- Casi siempre es un paréntesis de más o de menos. Cada ( necesita su ).
- Revisa que no borraste por accidente una línea al pegar.
- Usa Restablecer ejemplo para volver a un texto que funciona y vuelve a intentar tu cambio.

Aparece "No existe un plan para esta meta".
- El planificador buscó y no hay forma de cumplir la meta con la situación dada. Si no era lo que
  buscabas, revisa que la caja tenga camino hasta su destino y que no pediste algo contradictorio.

La animación no se mueve.
- Primero pulsa Planificar, luego Reproducir.
- Usa Reiniciar y reintenta. Prueba Paso a paso para avanzar manualmente.

Se ve mal en mi teléfono.
- Gira el teléfono a horizontal. Acerca o aleja con los dedos si el navegador lo permite.

Rompí el código y ya no sé qué cambié.
- Pulsa Restablecer ejemplo. Vuelve al dominio y problema originales y empiezas de nuevo.
