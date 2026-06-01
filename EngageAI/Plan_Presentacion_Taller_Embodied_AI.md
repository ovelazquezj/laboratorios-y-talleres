# Plan de la Presentación — Taller de Embodied AI

**Evento:** Taller de captación para aspirantes a Ingeniería en Inteligencia Artificial
**Institución:** Global University, Aguascalientes
**Audiencia:** Estudiantes de último semestre de preparatoria e interesados en la carrera
**Duración:** 60 minutos
**Objetivo:** Despertar interés en el programa de Ingeniería en IA, demostrando que la IA es mucho más que chatbots de lenguaje: es inteligencia que percibe y actúa en el mundo físico (Embodied AI).

---

## Estructura del taller

| Bloque | Tiempo | Tema | Soporte |
|---|---|---|---|
| 1 | 5 min | Presentación y demo Edge AI (ESP32 + Xiaozhi) | Hardware + diapositivas |
| 2 | 5 min | ¿Qué es Embodied AI? | Diapositivas |
| 3 | 5 min | Dos brazos robóticos juegan gato | PyBullet (proyección) |
| 4 | 5 min | Cómo funciona el brazo en la realidad | Diapositivas |
| 5 | 30 min | Ejercicio PDDL: robot en almacén | App web (`http://<IP>:8003`) + guía |
| 6 | 10 min | Cierre y preguntas | — |

**Hilo narrativo:** Inicio → Análisis → Propuesta → Validación → Conclusión.
La IA vive fuera de la nube (Edge), tiene cuerpo (Embodied), actúa físicamente (brazo), percibe el mundo (sensores) y se le instruye declarando metas, no escribiendo instrucciones paso a paso (PDDL).

---

## Bloque 1 — Presentación y demo de Edge AI (5 min)

**Inicio.** Encender el dispositivo ESP32 con Xiaozhi y hablar con él frente al público antes de presentarte. La IA respondiendo desde un chip diminuto es el gancho.

**Mensajes a transmitir:**

- Presentación personal: quién eres, tu rol como especialista en Edge AI, qué haces como profesional.
- Definición rápida de Edge AI: inteligencia artificial que corre en el propio dispositivo, sin enviar todo a la nube. Más privacidad, menor latencia, funciona sin internet.
- El chatbot que acaban de ver no consulta un servidor lejano para "pensar": la inteligencia está en el borde, en el hardware que tienen enfrente.

**Analogía sugerida:** la nube es como llamar por teléfono a un experto cada vez que necesitas algo; el Edge AI es tener al experto contigo, en tu bolsillo, respondiendo al instante aunque se caiga el internet.

**Transición:** "Este dispositivo escucha y responde, pero no tiene cuerpo. ¿Qué pasa cuando la IA sí tiene un cuerpo y puede actuar sobre el mundo?"

---

## Bloque 2 — ¿Qué es Embodied AI? (5 min)

**Análisis.** Romper la idea de que IA = chatbot de texto.

**Contenido conceptual (diapositivas):**

- **Definición:** Embodied AI (IA encarnada) es inteligencia artificial dotada de un cuerpo físico o simulado que percibe su entorno y actúa sobre él. No solo procesa texto: cierra el lazo entre percepción y acción.
- **El lazo percepción-decisión-acción (sense-think-act):**
  1. **Percepción:** el sistema capta el mundo con sensores (cámaras, micrófonos, sensores de fuerza, lidar).
  2. **Decisión:** procesa esa información y decide qué hacer.
  3. **Acción:** ejecuta movimientos físicos (motores, articulaciones) que cambian el mundo.
  4. El resultado se vuelve a percibir, y el ciclo se repite.
- **Por qué importa:** un chatbot vive en un mundo de palabras; un agente encarnado vive en el mundo real, donde la gravedad, la fricción y los errores existen. Resolver eso es uno de los grandes retos de la IA actual.
- **Ejemplos cotidianos:** robots de almacén (Amazon), vehículos autónomos, brazos robóticos industriales, robots domésticos, drones.

**Analogía sugerida:** un chatbot es como alguien que solo puede escribir cartas; un agente encarnado es como alguien que puede levantarse, mirar alrededor, caminar y mover objetos. El segundo necesita entender el espacio, el tiempo y las consecuencias físicas.

**Transición:** "Veamos un cuerpo en acción. Estos dos brazos no escriben texto: deciden y se mueven."

---

## Bloque 3 — Dos brazos robóticos juegan gato (5 min)

**Propuesta (demostración).** Proyectar la simulación PyBullet. Dos brazos juegan gato entre sí, colocando físicamente sus marcas.

**Qué narrar mientras se ejecuta:**

- Cada brazo es un agente encarnado: no solo "decide" la jugada, tiene que **moverse** físicamente para ejecutarla.
- Señalar el lazo del Bloque 2 en vivo:
  - **Decisión:** el brazo elige la mejor casilla (lógica del juego).
  - **Acción:** calcula cómo doblar sus articulaciones para llegar ahí (cinemática inversa) y se mueve.
- Resaltar la diferencia con un programa de gato normal: aquí no basta saber *qué* casilla; hay que resolver *cómo* mover un cuerpo físico hasta ella, lidiando con el espacio y la mecánica.
- Mencionar que esto es una **simulación física**: la herramienta (PyBullet) modela gravedad y mecánica reales, y es exactamente como se entrenan y prueban robots antes de construirlos.

**Punto clave a sembrar:** "Fíjense que el brazo tuvo que calcular el movimiento. En el mundo real, además, tendría que *ver* dónde están las casillas. Eso es lo que viene."

**Transición:** "Pero en la simulación el brazo ya sabe dónde está todo. En la realidad, ¿cómo se entera?"

---

## Bloque 4 — Cómo funciona el brazo en la realidad (5 min)

**Validación.** Conectar la simulación con el mundo real: el papel de la percepción y el cómputo cognitivo.

**Contenido conceptual (diapositivas):**

- **El salto de la simulación a la realidad:** en la simulación el robot conoce el estado del mundo; en la realidad, debe **percibirlo**.
- **Sistemas de percepción:**
  - **Cámaras:** visión por computadora para identificar objetos, posiciones, casillas, el oponente. El robot "ve" el tablero y reconoce dónde colocar su marca.
  - **Sensores de fuerza/par y de contacto:** para saber cuánta presión aplica, si agarró un objeto, si chocó.
  - **Otros sensores:** profundidad (cámaras RGB-D), encoders en las articulaciones para saber su posición exacta.
- **Cómputo cognitivo:** el procesamiento que convierte datos crudos de sensores en comprensión y decisiones. La cámara da píxeles; el cómputo cognitivo los convierte en "hay una casilla libre en la esquina superior derecha".
- **El lazo completo en el mundo real:** ver (cámara) → entender (cómputo cognitivo / IA de percepción) → decidir (planificación) → mover (control de motores) → verificar (sensores) → repetir.
- **Conexión con Edge AI (Bloque 1):** mucho de este cómputo cognitivo corre hoy en el borde, en el propio robot, sin depender de la nube. Ahí se cierra el círculo de la charla.

**Analogía sugerida:** los sensores son los sentidos del robot (vista, tacto); el cómputo cognitivo es su cerebro interpretando esos sentidos; los motores son sus músculos.

**Transición:** "Ya vimos cuerpo, percepción y movimiento. Falta la parte más sorprendente: ¿cómo se le dice a un robot qué hacer? La respuesta rompe lo que probablemente imaginan sobre programar."

---

## Bloque 5 — Ejercicio PDDL: robot en almacén (30 min)

**Propuesta práctica (manos a la obra).** Los asistentes entran desde sus dispositivos a `http://<IP>:8003`, una aplicación tipo editor de PDDL (modelo editor.planning.domains, reducido a lo esencial). Copian de la guía código PDDL real, lo pegan en la app, lo ejecutan y observan cómo un robot de almacén resuelve la tarea sin que nadie le programe los pasos. El universo es una rejilla 4×4 conocida: robot en la esquina inferior derecha (estación de carga), entrega en la esquina superior izquierda, de 1 a 3 cajas.

**Estructura sugerida de los 30 minutos:**

1. **Romper el paradigma (4 min, diapositiva + voz).**
   - Pregunta al público: "Si yo les pido programar un robot para mover cajas, ¿cómo lo harían?" — esperan que respondan con instrucciones tipo "si la caja está aquí, muévela allá" (`if-then-else`).
   - Plantear la alternativa: ¿y si en lugar de decirle *cómo*, solo le decimos *qué queremos lograr* y el robot averigua los pasos solo? Eso es la **programación declarativa** y la **planificación automática**.

2. **Conceptos mínimos de PDDL (5 min, diapositiva + voz).** Apoyarse en la guía de ejercicios. Explicar en lenguaje llano:
   - **Dominio:** las reglas del mundo (qué puede hacer el robot: mover, recoger, soltar).
   - **Problema:** la situación concreta (dónde están las cajas, a dónde deben llegar).
   - **Estado inicial** y **meta**.
   - **Plan:** la secuencia de acciones que el planificador (Fast Downward) genera automáticamente.
   - Insistir: nadie escribió los pasos. El planificador los descubrió.

3. **Conexión a la app y primer ejercicio guiado (6 min).**
   - Repartir la IP. Verificar que todos cargan la página. El dominio y el Problema 1 vienen precargados.
   - Mostrar el PDDL real en pantalla: leer juntos el dominio (acciones mover/recoger/soltar) y el problema (init y goal). Señalar que son las "reglas" y la "situación + meta".
   - Pulsar Planificar. El plan del Problema 1 tiene 8 acciones (validado). Leerlo, reproducir la animación, usar paso a paso. Señalar que la secuencia la creó la máquina, no nadie escribiéndola.

4. **Ejercicios autónomos (12 min).**
   - Los asistentes copian de la guía el Problema 2 (dos cajas, 17 acciones) y el Problema 3 (tres cajas, 29 acciones), los pegan, ejecutan y animan.
   - Quien quiera, edita: cambia una caja de posición en el `:init` o una meta en el `:goal`, vuelve a planificar y ve cómo cambia el plan entero. El momento clave: "solo cambié la meta y el robot recalculó todos los pasos solo".
   - Mensaje a reforzar: el mismo dominio (las mismas reglas) resuelve problemas distintos sin reprogramar nada. Solo cambió el qué.

5. **Discusión (3 min).**
   - Preguntar qué notaron: planes más largos al sumar cajas (8 → 17 → 29), rutas con rodeos obligados por la conectividad, el orden que eligió el robot.
   - Cerrar la idea: así se programan robots reales de logística, vehículos, misiones espaciales. Declarando metas, no escribiendo cada paso.

**Notas operativas:**
- Tener la app ya desplegada y probada antes de iniciar el taller.
- Tener plan B de red (hotspot propio) por si la red de la sala aísla clientes.
- La guía `.md` debe estar disponible para los asistentes (proyectada, impresa o por enlace).

**Transición:** "Vimos IA en un chip, IA con cuerpo, IA que percibe y IA que planea sola. Todo esto es lo que van a aprender a construir."

---

## Bloque 6 — Cierre y preguntas (10 min)

**Conclusión.**

**Síntesis del recorrido (recapitular el hilo):**

- **Edge AI:** la IA cabe en dispositivos pequeños y funciona sin la nube.
- **Embodied AI:** la IA puede tener cuerpo y actuar en el mundo físico.
- **Percepción y cómputo cognitivo:** los robots ven y entienden con cámaras y sensores.
- **Planificación declarativa (PDDL):** a los robots se les dice qué lograr, y ellos descubren cómo. La IA es mucho más que `if-then-else` y mucho más que chatbots.

**Mensaje de captación:**

- En la Ingeniería en IA de Global University aprenderán a construir todo esto: desde la IA en el borde hasta robots que perciben, deciden y actúan.
- Invitar explícitamente a unirse al programa. Indicar a quién acercarse, próximos pasos de admisión, contacto.

**Preguntas y respuestas:** abrir el espacio. Tener a la mano:
- Qué se estudia en la carrera (materias representativas).
- Salidas profesionales y campo laboral.
- Qué proyectos podrán hacer como estudiantes.

---

## Lista de verificación previa al taller

- [ ] ESP32 + Xiaozhi cargado y probado.
- [ ] Demo PyBullet ejecutándose correctamente en la laptop, encuadre de cámara listo.
- [ ] App PDDL desplegada (`docker compose up`) y probada desde un teléfono ajeno.
- [ ] IP de la laptop verificada; URL `http://<IP>:8003` accesible en la LAN de la sala.
- [ ] Plan B de red disponible (hotspot propio).
- [ ] Guía `.md` de ejercicios accesible para los asistentes.
- [ ] Diapositivas de los bloques 1, 2 y 4 listas.
- [ ] Proyector y audio probados.
