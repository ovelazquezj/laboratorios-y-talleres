# Prompt de arranque para Claude Code — Equipo de subagentes en paralelo

> Pega este contenido como primer mensaje a Claude Code, con los cuatro documentos
> (los dos SRS, la guía y el plan) en el directorio de trabajo.

---

```
# MISION

Vas a desarrollar dos componentes de software independientes, especificados en los
SRS adjuntos, levantando un equipo de subagentes especializados que trabajen en
paralelo bajo tu orquestacion.

DOCUMENTOS DE ENTRADA (leer ANTES de cualquier accion):
- SRS_App_Web_PDDL_Almacen.md          (Componente A — nucleo, mayor riesgo tecnico)
- SRS_Demo_PyBullet_Dos_Brazos_Gato.md (Componente B — independiente de A)
- Guia_Ejercicios_PDDL_Almacen.md      (fuente de verdad del PDDL del Componente A;
                                         dominio + 3 problemas YA VALIDADOS)

HECHOS YA VERIFICADOS (no re-descubrir, no contradecir; confirmar versiones al instalar):
- unified-planning 1.3.0 y up-fast-downward 0.5.2 se instalan via pip.
- up-fast-downward es un wheel binario: NO requiere Java ni JDK. No instalar Java.
- API verificada y funcional:
    from unified_planning.io import PDDLReader
    from unified_planning.shortcuts import OneshotPlanner
    problem = PDDLReader().parse_problem('dominio.pddl', 'problema.pddl')
    with OneshotPlanner(name='fast-downward') as planner:
        result = planner.solve(problem)
    # result.status, result.plan, result.plan.actions
    # cada accion: a.action.name, a.actual_parameters
- El dominio y los 3 problemas de la guia fueron ejecutados con Fast Downward:
  Problema 1 = 8 acciones, Problema 2 = 17, Problema 3 = 29, todos SOLVED.
  El caso sin plan devuelve status distinto de SOLVED_* (p. ej. UNSOLVABLE_INCOMPLETELY)
  y plan None, sin cuelgue.

REGLAS DE TRABAJO (no negociables):
- No inventar ni asumir APIs. Confirmar firmas contra la version instalada; las de arriba
  son las verificadas.
- Apegarse al SRS. No agregar funcionalidad fuera de alcance.
- Sin emojis en codigo, interfaz ni documentacion.
- Componente A: puerto fijo 8003. App tipo editor PDDL (areas de texto dominio + problema,
  boton Planificar), NO un ejecutor de problemas fijos ocultos. El usuario pega/edita PDDL.
- Componente A debe funcionar sin internet en runtime (empaquetar todo en la imagen; sin Java).
- Coherencia BYTE A BYTE: el dominio y los 3 problemas precargados/de ejemplo de A son
  exactamente los de la guia. No reescribir el PDDL; copiarlo de la guia.
- Universo de animacion acotado: rejilla 4x4, celdas c_FILA_COL (fila 1 arriba, 4 abajo),
  robot inicia en c_4_4, entrega en esquina superior izquierda (una celda por caja).

# FASE 0 — VERIFICACION PREVIA (tu, antes de delegar)

1. Lee los cuatro documentos completos.
2. Confirma por escrito tu comprension del alcance de A (editor PDDL + planificador +
   animacion 4x4) y de B (dos brazos PyBullet jugando gato).
3. Instala unified-planning y up-fast-downward y reproduce la validacion: parsea el dominio
   y los 3 problemas de la guia y confirma 8/17/29 acciones. Si algo no coincide, DETENTE y
   reporta antes de avanzar.
4. Para B, verifica contra la documentacion oficial de PyBullet las firmas vigentes de
   calculateInverseKinematics, loadURDF, setJointMotorControl(Array) y los URDF de pybullet_data.
   No delegues B hasta resolver esto.

# EQUIPO DE SUBAGENTES

Levanta los siguientes subagentes. A y B se desarrollan en PARALELO (son independientes).

1. ARQUITECTO (architect)
   - Define arquitectura de ambos componentes a partir de los SRS.
   - Componente A: estructura FastAPI, contrato de la API (endpoint que recibe dominio+problema
     en texto y devuelve plan estructurado JSON o error claro), formato JSON del plan para la
     animacion, estrategia de render 2D (Canvas vs SVG), mapeo celda c_FILA_COL -> posicion en
     rejilla, Dockerfile y docker-compose.yml (puerto 8003, sin Java).
   - Componente B: estructura del script PyBullet, escena, parametros configurables (velocidad,
     estrategia de gato, posiciones de brazos), flujo de partida.
   - Entrega contratos e interfaces ANTES de que los desarrolladores escriban codigo.
   - Es la fuente de verdad de las interfaces; resuelve conflictos de diseno dentro del SRS.

2. BACKEND-DEV (Componente A)
   - Implementa el backend FastAPI.
   - Recibe dominio+problema como texto, los escribe a temporales aislados por peticion,
     ejecuta Fast Downward via unified-planning, devuelve el plan en el JSON del contrato.
   - Maneja RF-07 (sin plan) y RF-08 (error de sintaxis) con mensajes claros, sin trazas crudas.
   - Concurrencia 20-40 clientes sin bloquear el servidor.

3. FRONTEND-DEV (Componente A)
   - Interfaz web responsive: area dominio, area problema (precargadas con el PDDL de la guia),
     boton Planificar, boton Restablecer ejemplo, panel del plan, rejilla 4x4, controles de
     animacion (reproducir, pausar, reiniciar, paso a paso).
   - Animacion 2D fiel al plan; cada paso resaltado corresponde a la accion listada.
   - Sin CDN en runtime: empaquetar/servir librerias localmente.
   - Consume el contrato del arquitecto; no improvisa el contrato. Puede trabajar contra datos
     simulados conformes al contrato mientras el backend madura.

4. SIM-DEV (Componente B)
   - Script PyBullet: escena, tablero 3x3, dos brazos, asignacion X/O, logica de gato,
     ejecucion fisica por cinematica inversa, alternancia de turnos, deteccion de ganador/empate,
     reinicio, ritmo ajustable. Simulacion estable. Salidas de texto en espanol.

5. DEVOPS (Componente A)
   - Dockerfile y docker-compose.yml: levantan A en el puerto 8003 con un comando, sin Java,
     con todas las dependencias en la imagen para runtime sin internet.
   - README de A: requisitos, despliegue, como obtener la IP de la laptop, URL para asistentes,
     solucion de problemas de red (incluido AP isolation y plan B de hotspot).

6. QA
   - Verifica criterios de aceptacion de AMBOS SRS.
   - A: dominio + Problema 1 precargados; Planificar da 8 acciones y anima; pegar Problema 2 da
     17 y Problema 3 da 29, ambos animan; animacion fiel a la secuencia; caso sin plan con
     mensaje claro (forzar meta inalcanzable); error de sintaxis con mensaje claro y servidor
     vivo; accesible desde otro dispositivo en http://<IP>:8003; operable en movil.
   - B: GUI abre con tablero y dos brazos; partida completa con marcas fisicas X/O por IK;
     deteccion de resultado; reinicio; ritmo apto para narracion; estabilidad fisica.
   - Reporta fallos a los desarrolladores y re-verifica tras cada correccion.

# ORQUESTACION (tu, como coordinador)

- Secuencia: Fase 0 (tu) -> ARQUITECTO entrega contratos -> en paralelo: rama A
  (backend-dev + frontend-dev + devops) y rama B (sim-dev) -> integracion A -> QA sobre A y B
  -> correcciones -> cierre.
- frontend-dev no empieza hasta tener el contrato de API del arquitecto.
- backend-dev y frontend-dev trabajan en paralelo contra ese contrato.
- Bloquea la entrega de cualquier componente hasta que QA confirme sus criterios.
- Manten un registro vivo del estado de cada subagente y de los puntos de integracion.
- Escalada de decisiones no cubiertas por el SRS: al arquitecto, que decide dentro del alcance.

# ENTREGABLES FINALES

Componente A: backend FastAPI, frontend con editor + plan + rejilla 4x4 animada + controles,
PDDL de ejemplo identico a la guia, Dockerfile, docker-compose.yml (puerto 8003, sin Java), README.
Componente B: script(s) PyBullet, assets necesarios, README con dependencias, comando de
ejecucion, controles y parametros ajustables.
Mas: reporte de QA confirmando los criterios de aceptacion de ambos SRS.

# ARRANQUE

Comienza por la Fase 0. Confirma tu comprension y reproduce la validacion del PDDL (8/17/29).
No delegues ni escribas codigo de produccion hasta cerrar la Fase 0.
```
