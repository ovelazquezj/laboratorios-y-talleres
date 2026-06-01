# SRS — Demo PyBullet: Dos Brazos Robóticos Juegan Gato

**Documento:** Especificación de Requisitos de Software (SRS)
**Proyecto:** Taller de captación — Ingeniería en IA, Global University
**Componente:** Demostración local de Embodied AI (simulación física)
**Versión:** 1.0
**Destinatario:** Agente de desarrollo (Claude Code)
**Estándar de referencia:** IEEE 830 (adaptado)

---

## 1. Introducción

### 1.1 Propósito

Especificar una demostración visual en la que dos brazos robóticos simulados juegan una partida de gato (tres en línea) entre sí dentro de un entorno de física PyBullet. La demo es apoyo narrativo para explicar Embodied AI: el lazo percepción-decisión-acción materializado en un cuerpo robótico que actúa sobre el mundo físico simulado.

### 1.2 Alcance

La demo:

- Corre localmente en la laptop del instructor con interfaz gráfica de PyBullet (modo GUI).
- Muestra dos brazos robóticos, uno por cada jugador del gato (símbolos X y O).
- Ejecuta una partida automática brazo contra brazo, sin intervención del público.
- Es estrictamente visual y narrada por el instructor. No se conecta a la web ni a la app PDDL.

No es interactiva para los asistentes. No transmite a otros dispositivos.

### 1.3 Definiciones

- **PyBullet:** motor de simulación física con bindings de Python.
- **URDF:** Unified Robot Description Format. Formato de descripción de robots usado por PyBullet.
- **Cinemática inversa (IK):** cálculo de los ángulos articulares necesarios para que el efector final alcance una posición objetivo.
- **Efector final:** extremo del brazo (la "mano") que interactúa con el entorno.
- **Gato / tres en línea:** juego de tablero 3×3; gana quien alinee tres símbolos.

### 1.4 Referencias

- Coumans, E., & Bai, Y. (2016–2021). PyBullet, a Python module for physics simulation. https://pybullet.org
- Documentación oficial PyBullet (Quickstart Guide). https://github.com/bulletphysics/bullet3
- Modelos URDF incluidos en `pybullet_data` (p. ej. KUKA iiwa).

> Nota para el agente: verificar contra la documentación oficial de PyBullet las funciones de IK, carga de URDF y control de articulaciones vigentes. No asumir firmas.

---

## 2. Descripción general

### 2.1 Perspectiva del producto

Script de Python autónomo ejecutado en la laptop del instructor. Abre una ventana de PyBullet en modo GUI que se proyecta a la audiencia. No expone servicios de red.

### 2.2 Funciones del producto

1. Inicializar la escena: plano/superficie, tablero 3×3, dos brazos robóticos.
2. Determinar la jugada de cada brazo mediante una lógica de gato.
3. Mover el brazo correspondiente para colocar su marca en la casilla elegida.
4. Detectar fin de partida (línea ganadora o empate).
5. Repetir o reiniciar la partida para fines demostrativos.

### 2.3 Usuarios

- **Instructor:** ejecuta y narra. Puede requerir controles mínimos (iniciar, reiniciar, pausar).
- **Asistentes:** observan. No interactúan.

### 2.4 Restricciones

- Ejecución local con GUI; requiere entorno gráfico (la laptop del instructor).
- Debe ser visualmente claro a distancia (cámara/vista del simulador bien encuadrada al tablero).
- Duración de una partida acorde al bloque de 5 minutos: el ritmo de los movimientos debe permitir narrar sin que la partida sea ni demasiado lenta ni instantánea.
- Sin emojis en salidas de texto del programa.

### 2.5 Supuestos y dependencias

- Disponibilidad de modelos URDF de brazo robótico (preferentemente los incluidos en `pybullet_data`, p. ej. KUKA iiwa, para evitar dependencias externas).
- La laptop soporta la simulación en GUI con dos brazos (confirmado por el instructor).

---

## 3. Requisitos específicos

### 3.1 Requisitos funcionales

**RF-01 — Escena.**
El sistema debe construir una escena con: superficie de apoyo, un tablero de gato 3×3 claramente visible, y dos brazos robóticos ubicados de modo que cada uno pueda alcanzar las nueve casillas.

**RF-02 — Asignación de jugadores.**
Cada brazo representa a un jugador: Brazo 1 = X, Brazo 2 = O. Las marcas colocadas deben ser visualmente distinguibles (color y/o forma distintos para X y O).

**RF-03 — Lógica del juego.**
El sistema debe implementar la lógica de gato que decide, en cada turno, la casilla del jugador en turno. Es aceptable una estrategia simple (por ejemplo, minimax o heurística que produzca partidas razonables). El objetivo es demostrativo, no competitivo.

**RF-04 — Ejecución del movimiento físico.**
Para colocar una marca, el brazo del jugador en turno debe: calcular la posición objetivo (centro de la casilla), resolver cinemática inversa, mover el efector hasta la casilla y materializar la marca (colocar un objeto/forma que represente X u O en esa casilla).

**RF-05 — Alternancia de turnos.**
El sistema debe alternar turnos entre los dos brazos hasta que haya ganador o empate.

**RF-06 — Detección de fin de partida.**
El sistema debe detectar línea ganadora (fila, columna o diagonal) o empate (tablero lleno), y señalarlo (por consola y/o visualmente en la escena).

**RF-07 — Reinicio.**
El sistema debe permitir reiniciar la partida para repetir la demostración (limpiar marcas y reiniciar el estado del tablero).

**RF-08 — Ritmo controlado.**
Los movimientos deben ejecutarse a una velocidad que permita la narración (movimientos perceptibles, no instantáneos). El parámetro de velocidad/pausa entre jugadas debe ser ajustable en el código.

### 3.2 Requisitos de interfaz

- **Visual:** ventana GUI de PyBullet con cámara encuadrada al tablero y ambos brazos visibles. Marcas X y O diferenciadas por color.
- **Control del instructor:** mínimo, mediante teclado o parámetros: iniciar, reiniciar la partida. Opcional: pausar. Documentar las teclas/controles disponibles.
- **Salida de texto:** mensajes de estado en consola (turno actual, casilla jugada, resultado), en español, sin emojis.

### 3.3 Requisitos no funcionales

- **RNF-01 Claridad visual:** la escena debe ser legible al proyectarse; evitar saturación visual.
- **RNF-02 Estabilidad:** la simulación no debe volverse inestable (objetos que salen volando, brazos en colisión descontrolada). Los movimientos de IK deben ser suaves y acotados.
- **RNF-03 Reproducibilidad:** ejecutable con un comando tras instalar dependencias; documentar el entorno (versión de Python, `pybullet`).
- **RNF-04 Mantenibilidad:** parámetros clave (velocidad, posiciones de brazos, tamaño de tablero, estrategia) claramente identificados y configurables.

### 3.4 Stack tecnológico (obligatorio)

- **Lenguaje:** Python.
- **Simulación:** PyBullet en modo GUI.
- **Modelos:** preferentemente URDF de `pybullet_data` para minimizar dependencias.
- **Ejecución:** local en la laptop del instructor. No Docker (requiere GUI nativa). Si el agente propone empaquetado, debe preservar el acceso a la GUI; por defecto, ejecución directa con entorno Python.

---

## 4. Entregables del agente

1. Script(s) de Python de la demo.
2. Archivos auxiliares necesarios (si se crean URDF o assets propios para el tablero o las marcas).
3. `README.md` con: dependencias y versiones, instalación (`pip install pybullet`), comando de ejecución, controles del instructor, y parámetros ajustables (velocidad, estrategia, reinicio).

---

## 5. Criterios de aceptación

- Al ejecutar, se abre la GUI de PyBullet con el tablero 3×3 y los dos brazos visibles.
- Los brazos juegan una partida completa de gato alternando turnos, colocando marcas X y O físicamente sobre las casillas mediante cinemática inversa.
- El sistema detecta y anuncia ganador o empate.
- La partida puede reiniciarse para repetir la demostración.
- El ritmo de juego permite narración fluida dentro de un bloque de 5 minutos.
- La simulación es estable (sin comportamientos físicos erráticos).

---

## 6. Fuera de alcance

- Interactividad con los asistentes o sus dispositivos.
- Transmisión web o streaming de la simulación.
- Integración con la app PDDL.
- Reconocimiento por visión/cámara real (la percepción se explica en diapositivas, no se implementa aquí). El movimiento se basa en el estado interno del juego, no en visión simulada.
