"""
gato_pybullet.py — Demo: dos brazos KUKA iiwa juegan gato (tres en linea).

Componente B — Embodied AI demo para el taller de captacion Global University.

Uso:
  # Modo GUI (para el instructor — requiere entorno grafico):
  conda run -n pybullet-lab python demo_gato/gato_pybullet.py

  # Modo headless (pruebas automatizadas — sin ventana):
  conda run -n pybullet-lab python demo_gato/gato_pybullet.py --headless

Controles de teclado (solo en modo GUI):
  espacio / p -> pausar o continuar el juego automatico
  n           -> avanzar una jugada (paso a paso)
  b           -> retroceder una jugada (deshacer la ultima)
  r           -> reiniciar la partida
  + / -       -> mas lento / mas rapido
  q / ESC     -> salir

  Nota: en la ventana grafica tambien hay BOTONES clicables en el panel derecho,
  utiles cuando las teclas no responden porque la ventana no tiene el foco.

Sin emojis. Toda salida de texto en espanol.
"""

# =============================================================================
# PARAMETROS AJUSTABLES
# =============================================================================

# Movimiento por cinematica inversa. El brazo se mueve HASTA ALCANZAR el objetivo (con
# tolerancia) o hasta agotar estos pasos MAXIMOS; asi siempre llega al tablero antes de
# soltar la marca, en cualquier casilla (no se queda a medio bajar). Mas pasos = mas margen.
PASOS_APROX        = 350   # pasos maximos para aproximarse (corta antes al llegar)
PASOS_DESCENSO     = 450   # pasos maximos para descender a la casilla (corta antes al llegar)
PASOS_REGRESO      = 160   # pasos para regresar a pose neutra
TOLERANCIA_ALCANCE = 0.03  # m: distancia efector-objetivo que se considera "alcanzado"

# Pausa entre jugadas en segundos (solo en GUI; en headless se salta).
PAUSA_ENTRE_JUGADAS = 1.2   # segundos que el brazo descansa tras colocar una marca

# Ritmo del movimiento en modo GUI (para que sea perceptible y narrable).
#   FACTOR_TIEMPO escala el tiempo real de cada movimiento del brazo:
#   1.0 = tiempo real; 2.0 = al doble de tiempo (mas lento); 0.5 = mas rapido.
#   Tambien se ajusta EN VIVO con las teclas + (mas lento) y - (mas rapido).
FACTOR_TIEMPO = 2.0

# Continuidad: que la demo no se detenga tras una sola partida.
#   AUTO_REINICIAR = True -> al terminar, inicia otra partida automaticamente.
#   PAUSA_FIN_PARTIDA     -> segundos que se muestra el resultado antes de reiniciar.
AUTO_REINICIAR = True
PAUSA_FIN_PARTIDA = 3.0

# Modo de avance inicial.
#   MODO_PASO_A_PASO = True  -> arranca pausado; cada jugada se ejecuta al pulsar 'n'.
#   MODO_PASO_A_PASO = False -> juega solo; puedes pausar con espacio y usar 'n'/'b'.
MODO_PASO_A_PASO = False

# Numero de partidas a jugar en modo headless antes de terminar.
PARTIDAS_HEADLESS = 3

# Estrategia de cada brazo: "minimax" | "aleatorio"
ESTRATEGIA_BRAZO1 = "minimax"   # X
ESTRATEGIA_BRAZO2 = "minimax"   # O

# Tamano del tablero (metros). El KUKA iiwa alcanza ~0.8 m desde su base.
# Con lado=0.3 m las casillas miden 0.1 m.
LADO_TABLERO = 0.30    # metros
CENTRO_TABLERO = [0.0, 0.0, 0.0]   # centro del tablero en el plano XY

# Altura de trabajo del efector sobre el tablero.
ALTURA_APROX      = 0.25   # altura de aproximacion sobre la casilla
ALTURA_COLOCACION = 0.07   # altura al colocar la marca (contacto con el tablero)
ALTURA_TABLERO    = 0.01   # z de la superficie del tablero (plano + epsilon)

# Posiciones base de los brazos.
# Brazo 1 (X, rojo) al sur (+Y), Brazo 2 (O, azul) al norte (-Y).
# Separados ~0.5 m del centro para que ambos alcancen las casillas mas lejanas.
BASE_BRAZO1 = [0.0,  0.55, 0.0]   # sur
BASE_BRAZO2 = [0.0, -0.55, 0.0]   # norte

# Fuerza maxima de los motores (N*m).
FUERZA_MOTOR = 200

# Configuracion de la camara inicial.
CAM_DISTANCIA = 1.8
CAM_YAW       = 45
CAM_PITCH     = -35
CAM_TARGET    = [0.0, 0.0, 0.1]

# =============================================================================
# IMPORTS
# =============================================================================

import sys
import os
import time
import argparse
import math

# Agregar la carpeta padre al path para importar tictactoe
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tictactoe import (
    tablero_inicial, casillas_libres, ganador, es_empate, es_terminal,
    hacer_jugada, indice_a_fila_col, elegir_jugada, linea_ganadora,
    _oponente,
)

# =============================================================================
# CONSTANTES
# =============================================================================

JUGADORES = ("X", "O")
NOMBRE_BRAZO = {"X": "Brazo 1 (X, rojo)", "O": "Brazo 2 (O, azul)"}

# Modelo de los brazos simulados (URDF kuka_iiwa/model.urdf de pybullet_data).
# Se muestra en pantalla para que el publico sepa que robot real se esta simulando.
MODELO_BRAZO = "KUKA LBR iiwa (7 GDL)"

# Pose neutra de reposo (angulos articulares en radianes).
POSE_NEUTRA = [0.0, -0.3, 0.0, -1.0, 0.0, 0.7, 0.0]

# Limites articulares del KUKA iiwa (rad) y pose de reposo para la IK con null-space:
# hacen la solucion ESTABLE (sin saltos de configuracion) y permiten alcanzar las 9 casillas
# de forma fiable. Sin esto, la IK posicion-solo saltaba y el brazo no bajaba bien.
IK_LIM_INF = [-2.9671, -2.0944, -2.9671, -2.0944, -2.9671, -2.0944, -3.0543]
IK_LIM_SUP = [ 2.9671,  2.0944,  2.9671,  2.0944,  2.9671,  2.0944,  3.0543]
IK_RANGOS  = [s - i for s, i in zip(IK_LIM_SUP, IK_LIM_INF)]

NUM_JOINTS = 7       # KUKA iiwa tiene 7 joints revolutos
EE_LINK    = 6       # indice del link del efector final

# Paso de simulacion por defecto de PyBullet (para reproducir en tiempo real en GUI).
DT_SIMULACION = 1.0 / 240.0

# Colores de las marcas
COLOR_X = [0.9, 0.1, 0.1, 1.0]   # rojo
COLOR_O = [0.1, 0.3, 0.9, 1.0]   # azul

# Dimensiones de las marcas
MARCA_X_HALF = [0.035, 0.035, 0.010]   # GEOM_BOX delgada
MARCA_O_RADIUS = 0.040
MARCA_O_LENGTH = 0.020

# =============================================================================
# UTILIDADES DE ESCENA
# =============================================================================

def calcular_centro_casilla(indice):
    """
    Devuelve la posicion (x, y, z) del centro de la casilla con indice 0..8.
    El tablero esta centrado en CENTRO_TABLERO, en el plano XY.
    Fila 0 = parte superior (+Y), fila 2 = parte inferior (-Y).
    Col 0 = izquierda (-X), col 2 = derecha (+X).
    """
    fila, col = indice_a_fila_col(indice)
    paso = LADO_TABLERO / 3.0
    cx = CENTRO_TABLERO[0] + (col - 1) * paso
    cy = CENTRO_TABLERO[1] + (1 - fila) * paso   # fila 0 arriba -> +Y
    cz = ALTURA_TABLERO
    return [cx, cy, cz]


def construir_tablero_visual(p):
    """
    Dibuja el tablero 3x3 con lineas de debug y una placa base semitransparente.
    Devuelve lista de body ids creados.
    """
    ids = []
    paso = LADO_TABLERO / 3.0
    cx, cy, _ = CENTRO_TABLERO
    z_lin = ALTURA_TABLERO + 0.002  # ligeramente sobre el plano
    color_linea = [0.2, 0.2, 0.2]

    # Limites del tablero
    x_min = cx - LADO_TABLERO / 2.0
    x_max = cx + LADO_TABLERO / 2.0
    y_min = cy - LADO_TABLERO / 2.0
    y_max = cy + LADO_TABLERO / 2.0

    # Lineas horizontales (3 lineas de separacion + bordes = 4 lineas)
    for i in range(4):
        y = y_min + i * paso
        p.addUserDebugLine([x_min, y, z_lin], [x_max, y, z_lin], color_linea, lineWidth=3)

    # Lineas verticales
    for j in range(4):
        x = x_min + j * paso
        p.addUserDebugLine([x, y_min, z_lin], [x, y_max, z_lin], color_linea, lineWidth=3)

    # Placa base del tablero (superficie blanca/gris claro)
    vis = p.createVisualShape(
        p.GEOM_BOX,
        halfExtents=[LADO_TABLERO / 2.0, LADO_TABLERO / 2.0, 0.003],
        rgbaColor=[0.95, 0.93, 0.87, 1.0],
    )
    body = p.createMultiBody(
        baseMass=0,
        baseVisualShapeIndex=vis,
        basePosition=[cx, cy, ALTURA_TABLERO - 0.003],
    )
    ids.append(body)
    return ids


def cargar_brazo(p, base_pos, yaw=0.0):
    """
    Carga un KUKA iiwa en base_pos y devuelve su body id. 'yaw' (rad) gira la base
    alrededor de Z para orientar el brazo: ambos brazos deben MIRAR al tablero.
    """
    import pybullet_data
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    orientacion = p.getQuaternionFromEuler([0.0, 0.0, yaw])
    kuka = p.loadURDF(
        "kuka_iiwa/model.urdf",
        basePosition=base_pos,
        baseOrientation=orientacion,
        useFixedBase=True,
    )
    return kuka


def mover_a_pose(p, kuka, angulos, pasos, dormir=0.0):
    """
    Mueve el brazo 'kuka' a los angulos articulares indicados, avanzando 'pasos'
    stepSimulation. Si 'dormir' > 0, espera ese tiempo (segundos) tras cada paso
    para reproducir el movimiento en tiempo real (modo GUI). En headless 'dormir'
    es 0 y el movimiento es instantaneo.
    """
    p.setJointMotorControlArray(
        bodyUniqueId=kuka,
        jointIndices=list(range(NUM_JOINTS)),
        controlMode=p.POSITION_CONTROL,
        targetPositions=list(angulos),
        forces=[FUERZA_MOTOR] * NUM_JOINTS,
    )
    for _ in range(pasos):
        p.stepSimulation()
        if dormir > 0.0:
            time.sleep(dormir)


def mover_hasta(p, kuka, ik_objetivo, pos_objetivo, pasos_max, dormir=0.0,
                tol=0.03, min_pasos=20):
    """
    Comanda el brazo hacia 'ik_objetivo' y avanza la simulacion HASTA que el efector quede
    a menos de 'tol' metros de 'pos_objetivo' (alcanzado) o se agoten 'pasos_max'. Asi el
    brazo realmente llega al objetivo (cuando es alcanzable) antes de continuar, en cualquier
    casilla. 'dormir' reproduce el movimiento en tiempo real (GUI). Devuelve la distancia final.
    """
    p.setJointMotorControlArray(
        bodyUniqueId=kuka,
        jointIndices=list(range(NUM_JOINTS)),
        controlMode=p.POSITION_CONTROL,
        targetPositions=list(ik_objetivo),
        forces=[FUERZA_MOTOR] * NUM_JOINTS,
    )
    dist = None
    for i in range(pasos_max):
        p.stepSimulation()
        if dormir > 0.0:
            time.sleep(dormir)
        if i >= min_pasos:
            ee = p.getLinkState(kuka, EE_LINK)[0]
            dist = math.sqrt(sum((ee[k] - pos_objetivo[k]) ** 2 for k in range(3)))
            if dist <= tol:
                break
    return dist


def calcular_ik(p, kuka, pos_objetivo):
    """
    Calcula IK (posicion) del efector hacia 'pos_objetivo' usando null-space con limites
    articulares y pose de reposo (POSE_NEUTRA). Esto da soluciones ESTABLES y permite
    alcanzar de forma fiable las 9 casillas. (Forzar la orientacion del efector reducia el
    alcance en las casillas lejanas, por eso no se usa.) Devuelve lista de 7 angulos.
    """
    ik = p.calculateInverseKinematics(
        kuka, EE_LINK, pos_objetivo,
        lowerLimits=IK_LIM_INF, upperLimits=IK_LIM_SUP,
        jointRanges=IK_RANGOS, restPoses=list(POSE_NEUTRA))
    return list(ik)


def crear_marca(p, jugador, pos):
    """
    Crea una marca estatica (baseMass=0) en la posicion indicada.
    X: caja roja. O: cilindro azul.
    Devuelve el body id.
    """
    z_marca = pos[2] + 0.010   # ligeramente sobre la casilla

    if jugador == "X":
        vis = p.createVisualShape(
            p.GEOM_BOX,
            halfExtents=MARCA_X_HALF,
            rgbaColor=COLOR_X,
        )
    else:  # O
        vis = p.createVisualShape(
            p.GEOM_CYLINDER,
            radius=MARCA_O_RADIUS,
            length=MARCA_O_LENGTH,
            rgbaColor=COLOR_O,
        )

    body = p.createMultiBody(
        baseMass=0,
        baseVisualShapeIndex=vis,
        basePosition=[pos[0], pos[1], z_marca],
    )
    return body


# =============================================================================
# CLASE PRINCIPAL DE LA DEMO
# =============================================================================

class DemoGato:
    """Gestiona la escena, los brazos, el estado del juego y el bucle principal."""

    def __init__(self, p, headless=False):
        self.p = p
        self.headless = headless

        # Estado del juego
        self.tablero = tablero_inicial()
        self.turno_actual = "X"   # X siempre empieza
        self.marcas_ids = []      # body ids de las marcas colocadas
        self.historial = []       # jugadas: {casilla, jugador, marca_id} para retroceder
        self.tablero_ids = []     # body ids del tablero
        self.fin = False
        self.pausado = (MODO_PASO_A_PASO and not headless)  # arranca pausado en paso a paso
        self.partidas_jugadas = 0
        self.resultados = []
        # Tiempo de espera por paso de simulacion: 0 en headless (maxima velocidad),
        # en GUI escala el ritmo segun FACTOR_TIEMPO para que sea narrable.
        self.dt = 0.0 if headless else (DT_SIMULACION * FACTOR_TIEMPO)

        # Cuerpos de la escena
        self.plano_id = None
        self.brazo1_id = None    # X
        self.brazo2_id = None    # O

        # Botones de control en pantalla (panel de parametros de la ventana GUI).
        # Quedan vacios en headless; _leer_comandos los ignora si no hay ninguno.
        self.botones = {}          # clave de comando -> id de parametro
        self.botones_estado = {}   # clave de comando -> ultimo valor leido


    # ------------------------------------------------------------------
    # Inicializacion de la escena
    # ------------------------------------------------------------------

    def inicializar_escena(self):
        """Configura fisica, carga el plano, el tablero y los dos brazos."""
        import pybullet_data
        self.p.setGravity(0, 0, -9.81)
        self.p.setRealTimeSimulation(0)   # RNF-02: control manual del paso
        self.p.setAdditionalSearchPath(pybullet_data.getDataPath())

        self.plano_id = self.p.loadURDF("plane.urdf")
        self.tablero_ids = construir_tablero_visual(self.p)

        # Brazo 2 girado 180 grados para que MIRE al tablero, igual que el Brazo 1
        # (si no, ambos miran al mismo lado y el Brazo 2 no alcanza varias casillas).
        self.brazo1_id = cargar_brazo(self.p, BASE_BRAZO1, yaw=0.0)
        self.brazo2_id = cargar_brazo(self.p, BASE_BRAZO2, yaw=math.pi)

        # Configurar camara y controles en pantalla (solo en GUI)
        if not self.headless:
            self.p.resetDebugVisualizerCamera(
                cameraDistance=CAM_DISTANCIA,
                cameraYaw=CAM_YAW,
                cameraPitch=CAM_PITCH,
                cameraTargetPosition=CAM_TARGET,
            )
            # Etiquetas (modelo de los brazos + identidad) y botones de control con raton.
            self._crear_hud()
            self._crear_botones()

        # Llevar ambos brazos a pose neutra
        mover_a_pose(self.p, self.brazo1_id, POSE_NEUTRA, 200)
        mover_a_pose(self.p, self.brazo2_id, POSE_NEUTRA, 200)

        print("Escena inicializada.")
        print("  Brazo 1 (X, rojo) en Y=+{:.2f}".format(BASE_BRAZO1[1]))
        print("  Brazo 2 (O, azul) en Y={:.2f}".format(BASE_BRAZO2[1]))
        print("  Tablero: centro {}, lado {:.2f} m".format(CENTRO_TABLERO, LADO_TABLERO))

    # ------------------------------------------------------------------
    # HUD y botones de control en pantalla (solo GUI)
    # ------------------------------------------------------------------

    def _crear_hud(self):
        """
        Dibuja el HUD en la escena 3D: un unico encabezado con el modelo de los brazos
        y el nombre de cada robot flotando sobre su brazo (sin repetir el modelo). Son
        permanentes (lifeTime=0), se crean una sola vez y sobreviven a reiniciar la
        partida. El texto siempre mira a la camara (billboard), legible al girar la vista.
        """
        rojo = [0.80, 0.10, 0.10]
        azul = [0.10, 0.25, 0.85]
        gris = [0.15, 0.15, 0.15]

        # Encabezado: el modelo de los brazos, una sola vez, centrado y arriba.
        self.p.addUserDebugText(
            MODELO_BRAZO,
            [0.0, 0.0, 0.85],
            textColorRGB=gris, textSize=1.5)

        # Nombre de cada robot, flotando sobre su brazo (sin repetir modelo ni GDL).
        self.p.addUserDebugText(
            NOMBRE_BRAZO["X"],
            [BASE_BRAZO1[0], BASE_BRAZO1[1], 0.50],
            textColorRGB=rojo, textSize=1.2)
        self.p.addUserDebugText(
            NOMBRE_BRAZO["O"],
            [BASE_BRAZO2[0], BASE_BRAZO2[1], 0.50],
            textColorRGB=azul, textSize=1.2)

    def _crear_botones(self):
        """
        Crea botones clicables en el panel de parametros de la ventana de PyBullet.
        Resuelven el problema de que las teclas no respondan cuando la ventana no
        tiene el foco: con estos botones se controla todo con el raton. Cada boton
        se mapea a la MISMA clave de comando que su tecla equivalente, de modo que
        el resto del bucle no distingue entre raton y teclado.
        """
        # Garantizar que el panel lateral (donde aparecen los botones) este visible.
        self.p.configureDebugVisualizer(self.p.COV_ENABLE_GUI, 1)

        definiciones = [
            ("Pausar / Continuar", "pausa"),
            ("Siguiente jugada (n)", "siguiente"),
            ("Retroceder (b)", "atras"),
            ("Reiniciar partida (r)", "reiniciar"),
            ("Mas lento (+)", "mas_lento"),
            ("Mas rapido (-)", "mas_rapido"),
            ("Salir (q)", "salir"),
        ]
        # rangeMin > rangeMax convierte el parametro en un BOTON; readUserDebugParameter
        # devuelve un contador que arranca en el startValue (1) y sube en cada clic.
        for etiqueta, clave in definiciones:
            pid = self.p.addUserDebugParameter(etiqueta, 1, 0, 1)
            self.botones[clave] = pid
            # Guardar la linea base. En GUI lee el valor real; si por algun motivo no se
            # puede leer (p.ej. modo DIRECT en pruebas), cae al startValue conocido (1.0).
            try:
                self.botones_estado[clave] = self.p.readUserDebugParameter(pid)
            except Exception:
                self.botones_estado[clave] = 1.0

    # ------------------------------------------------------------------
    # Movimiento de un brazo para colocar una marca
    # ------------------------------------------------------------------

    def _brazo_de(self, jugador):
        return self.brazo1_id if jugador == "X" else self.brazo2_id

    def ejecutar_jugada_fisica(self, jugador, casilla):
        """
        Mueve el brazo del jugador para colocar su marca en la casilla.
        Fases: aproximacion -> descenso -> materializar marca -> regreso.
        """
        kuka = self._brazo_de(jugador)
        pos_casilla = calcular_centro_casilla(casilla)

        # Posicion de aproximacion (sobre la casilla)
        pos_aprox = [pos_casilla[0], pos_casilla[1], ALTURA_APROX]

        # --- Fase 1: Aproximacion (hasta alcanzar el punto sobre la casilla) ---
        ik_aprox = calcular_ik(self.p, kuka, pos_aprox)
        mover_hasta(self.p, kuka, ik_aprox, pos_aprox, PASOS_APROX,
                    dormir=self.dt, tol=TOLERANCIA_ALCANCE)

        # --- Fase 2: Descenso a la casilla (hasta llegar al tablero) ---
        pos_colocacion = [pos_casilla[0], pos_casilla[1], ALTURA_COLOCACION]
        ik_col = calcular_ik(self.p, kuka, pos_colocacion)
        mover_hasta(self.p, kuka, ik_col, pos_colocacion, PASOS_DESCENSO,
                    dormir=self.dt, tol=TOLERANCIA_ALCANCE)

        # --- Fase 3: Materializar la marca ---
        marca_id = crear_marca(self.p, jugador, pos_casilla)
        self.marcas_ids.append(marca_id)

        # --- Fase 4: Regreso a pose neutra ---
        mover_a_pose(self.p, kuka, POSE_NEUTRA, PASOS_REGRESO, dormir=self.dt)

        return marca_id

    # ------------------------------------------------------------------
    # Logica de un turno
    # ------------------------------------------------------------------

    def ejecutar_turno(self):
        """
        Ejecuta el turno del jugador actual:
        1. Elige casilla (segun estrategia).
        2. Actualiza tablero logico.
        3. Mueve el brazo y coloca la marca.
        4. Verifica si la partida termino.
        """
        jugador = self.turno_actual
        estrategia = ESTRATEGIA_BRAZO1 if jugador == "X" else ESTRATEGIA_BRAZO2

        print("\nTurno de {}".format(jugador))

        casilla = elegir_jugada(self.tablero, jugador, estrategia)
        if casilla is None:
            # No hay casillas libres (no deberia ocurrir aqui, pero por seguridad)
            self._verificar_fin()
            return

        fila, col = indice_a_fila_col(casilla)
        print("{} juega en casilla ({}, {}) [indice={}]".format(jugador, fila, col, casilla))

        # Actualizar tablero logico
        self.tablero = hacer_jugada(self.tablero, casilla, jugador)

        # Mover fisicamente y registrar la jugada (para poder retroceder)
        marca_id = self.ejecutar_jugada_fisica(jugador, casilla)
        self.historial.append({"casilla": casilla, "jugador": jugador, "marca_id": marca_id})

        # Verificar fin (la pausa entre jugadas la gestiona el bucle GUI, de forma interrumpible)
        self._verificar_fin()

        # Alternar turno
        if not self.fin:
            self.turno_actual = _oponente(jugador)

    def _leer_comandos(self):
        """
        Lee el teclado Y los botones del panel, y devuelve los comandos disparados en
        este instante. Un clic de boton dispara la misma clave que su tecla equivalente,
        asi que el resto del bucle no necesita distinguir entre raton y teclado.
        """
        ev = self.p.getKeyboardEvents()
        T = self.p.KEY_WAS_TRIGGERED
        def trig(k):
            return (k in ev) and bool(ev[k] & T)
        cmd = {
            "salir":      trig(ord('q')) or trig(27),
            "reiniciar":  trig(ord('r')),
            "siguiente":  trig(ord('n')),
            "atras":      trig(ord('b')),
            "pausa":      trig(ord('p')) or trig(32),
            "mas_lento":  trig(ord('+')) or trig(ord('=')),
            "mas_rapido": trig(ord('-')),
        }
        # Fundir los clics de boton: si el contador de un boton cambio, fue pulsado.
        for clave, pid in self.botones.items():
            val = self.p.readUserDebugParameter(pid)
            if val != self.botones_estado[clave]:
                self.botones_estado[clave] = val
                cmd[clave] = True
        return cmd

    def _idle_un_paso(self):
        """Avanza la simulacion un paso en estado de espera (sin saturar la CPU)."""
        self.p.stepSimulation()
        time.sleep(1.0 / 120.0)

    def _ajustar_velocidad(self, factor):
        """factor > 1 hace mas lento (aumenta dt); factor < 1 hace mas rapido."""
        self.dt = max(0.0, self.dt * factor)
        equivalente = (self.dt / DT_SIMULACION) if DT_SIMULACION else 0.0
        print("Velocidad ajustada: factor de tiempo ~{:.2f} (mas alto = mas lento).".format(equivalente))

    def _esperar_interrumpible(self, segundos):
        """
        Avanza la simulacion en tiempo real durante 'segundos', atento al teclado:
        si llega un comando relevante (salir, pausa, reiniciar, atras) corta la espera
        y lo devuelve. Permite ajustar la velocidad (+/-) durante la espera.
        """
        acc = {"salir": False, "reiniciar": False, "atras": False,
               "pausa": False, "siguiente": False, "mas_lento": False, "mas_rapido": False}
        fin = time.time() + segundos
        while time.time() < fin:
            c = self._leer_comandos()
            for k in acc:
                if c.get(k):
                    acc[k] = True
            if c["mas_lento"]:
                self._ajustar_velocidad(1.5)
            if c["mas_rapido"]:
                self._ajustar_velocidad(1.0 / 1.5)
            if acc["salir"] or acc["pausa"] or acc["reiniciar"] or acc["atras"]:
                break
            self.p.stepSimulation()
            time.sleep(DT_SIMULACION)
        return acc

    def _verificar_fin(self):
        """Comprueba si la partida termino y anuncia el resultado."""
        g = ganador(self.tablero)
        if g:
            self.fin = True
            print("\n*** Gana {} ***".format(g))
            self.resultados.append("Gana {}".format(g))
            return
        if es_empate(self.tablero):
            self.fin = True
            print("\n*** Empate ***")
            self.resultados.append("Empate")
            return

    # ------------------------------------------------------------------
    # Reinicio
    # ------------------------------------------------------------------

    def reiniciar(self):
        """Elimina las marcas, reinicia el estado del tablero y vuelve a pose neutra."""
        print("\n--- Reiniciando partida ---")
        for mid in self.marcas_ids:
            self.p.removeBody(mid)
        self.marcas_ids = []
        self.historial = []
        self.tablero = tablero_inicial()
        self.turno_actual = "X"
        self.fin = False
        self.partidas_jugadas += 1

        # Regresar brazos a pose neutra
        mover_a_pose(self.p, self.brazo1_id, POSE_NEUTRA, 150)
        mover_a_pose(self.p, self.brazo2_id, POSE_NEUTRA, 150)
        print("Partida {} iniciada.".format(self.partidas_jugadas + 1))

    def deshacer_ultima_jugada(self):
        """Retrocede una jugada: quita la ultima marca, revierte el tablero y el turno."""
        if not self.historial:
            print("No hay jugadas que deshacer.")
            return
        ultima = self.historial.pop()
        try:
            self.p.removeBody(ultima["marca_id"])
        except Exception:
            pass
        if ultima["marca_id"] in self.marcas_ids:
            self.marcas_ids.remove(ultima["marca_id"])
        self.tablero[ultima["casilla"]] = None
        self.turno_actual = ultima["jugador"]
        self.fin = False
        fila, col = indice_a_fila_col(ultima["casilla"])
        print("Retroceso: deshecha la jugada {} en casilla ({}, {}).".format(
            ultima["jugador"], fila, col))

    # ------------------------------------------------------------------
    # Bucle principal — modo GUI
    # ------------------------------------------------------------------

    def bucle_gui(self):
        """Bucle principal en modo GUI: juego automatico con pausa, paso a paso y reinicio."""
        print("\n=== DEMO: Dos brazos KUKA juegan gato ===")
        print("Controles:")
        print("  espacio / p : pausar o continuar el juego automatico")
        print("  n           : avanzar una jugada (paso a paso)")
        print("  b           : retroceder una jugada (deshacer la ultima)")
        print("  r           : reiniciar la partida")
        print("  + / -       : mas lento / mas rapido")
        print("  q / ESC     : salir")
        print("  (En la ventana grafica tambien hay BOTONES clicables en el panel derecho.)")
        print("Estrategia Brazo 1 (X): {}".format(ESTRATEGIA_BRAZO1))
        print("Estrategia Brazo 2 (O): {}".format(ESTRATEGIA_BRAZO2))
        if self.pausado:
            print("\nModo PASO A PASO: pulsa 'n' para ejecutar cada jugada.\n")
        else:
            print("\nPartida 1 en curso. Pulsa espacio para pausar.\n")

        while True:
            cmd = self._leer_comandos()

            if cmd["salir"]:
                print("Saliendo.")
                break
            if cmd["reiniciar"]:
                self.reiniciar()
                continue
            if cmd["atras"]:
                self.deshacer_ultima_jugada()
                continue
            if cmd["pausa"]:
                self.pausado = not self.pausado
                print("PAUSADO" if self.pausado else "CONTINUANDO")
            if cmd["mas_lento"]:
                self._ajustar_velocidad(1.5)
            if cmd["mas_rapido"]:
                self._ajustar_velocidad(1.0 / 1.5)

            # --- Partida terminada ---
            if self.fin:
                if AUTO_REINICIAR and not self.pausado:
                    inter = self._esperar_interrumpible(PAUSA_FIN_PARTIDA)
                    if inter["salir"]:
                        print("Saliendo.")
                        break
                    if inter["pausa"]:
                        self.pausado = True
                        print("PAUSADO")
                        continue
                    if inter["atras"]:
                        self.deshacer_ultima_jugada()
                        continue
                    self.reiniciar()
                else:
                    # Pausado o sin auto-reinicio: esperar accion del usuario (r para reiniciar, b para deshacer)
                    self._idle_un_paso()
                continue

            # --- Modo paso a paso (pausado): avanzar solo al pulsar 'n' ---
            if self.pausado:
                if cmd["siguiente"]:
                    self.ejecutar_turno()
                else:
                    self._idle_un_paso()
                continue

            # --- Juego automatico: una jugada y una pausa interrumpible entre jugadas ---
            self.ejecutar_turno()
            if not self.fin:
                inter = self._esperar_interrumpible(PAUSA_ENTRE_JUGADAS)
                if inter["salir"]:
                    print("Saliendo.")
                    break
                if inter["pausa"]:
                    self.pausado = True
                    print("PAUSADO")
                elif inter["reiniciar"]:
                    self.reiniciar()
                elif inter["atras"]:
                    self.deshacer_ultima_jugada()

        print("\nResumen de la sesion:")
        for i, r in enumerate(self.resultados, 1):
            print("  Partida {}: {}".format(i, r))

    # ------------------------------------------------------------------
    # Bucle principal — modo headless
    # ------------------------------------------------------------------

    def bucle_headless(self, num_partidas=PARTIDAS_HEADLESS):
        """
        Modo headless: juega num_partidas completas y sale.
        Valida: IK, colocacion de marcas, deteccion de fin y reinicio.
        """
        print("\n=== MODO HEADLESS: {} partidas ===".format(num_partidas))
        print("Estrategia Brazo 1 (X): {}".format(ESTRATEGIA_BRAZO1))
        print("Estrategia Brazo 2 (O): {}".format(ESTRATEGIA_BRAZO2))

        for n_partida in range(1, num_partidas + 1):
            if n_partida > 1:
                self.reiniciar()
                # Ajustar contador para que el reinicio no cuente como partida 0
                self.partidas_jugadas = n_partida - 2

            print("\n--- Partida {} ---".format(n_partida))
            while not self.fin:
                self.ejecutar_turno()

        print("\n=== RESUMEN HEADLESS ===")
        print("Partidas jugadas: {}".format(num_partidas))
        for i, r in enumerate(self.resultados, 1):
            print("  Partida {}: {}".format(i, r))
        print("Prueba headless completada sin excepciones.")


# =============================================================================
# VALIDACION DE ALCANCE IK (diagnostico al arrancar)
# =============================================================================

def validar_alcance_ik(p_mod, brazo1, brazo2):
    """
    Verifica que ambos brazos pueden alcanzar (aproximadamente) las 9 casillas
    mediante IK. Imprime advertencias si algun efector queda lejos del objetivo.
    No lanza excepciones; solo informa.
    """
    max_err = 0.0
    errores = []

    # Se replica el movimiento real (aproximar -> descender, regresando a neutra como en la
    # partida). Se evalua UN brazo a la vez con el otro aparcado en pose neutra (compacto),
    # igual que durante el juego: el brazo en reposo no estorba al que juega.
    def evaluar(brazo, otro, nombre):
        nonlocal max_err
        mover_a_pose(p_mod, otro, POSE_NEUTRA, 150)
        for casilla in range(9):
            mover_a_pose(p_mod, brazo, POSE_NEUTRA, 150)
            pos = calcular_centro_casilla(casilla)
            pos_aprox = [pos[0], pos[1], ALTURA_APROX]
            pos_col = [pos[0], pos[1], ALTURA_COLOCACION]
            mover_hasta(p_mod, brazo, calcular_ik(p_mod, brazo, pos_aprox), pos_aprox,
                        PASOS_APROX, tol=TOLERANCIA_ALCANCE)
            err = mover_hasta(p_mod, brazo, calcular_ik(p_mod, brazo, pos_col), pos_col,
                              PASOS_DESCENSO, tol=TOLERANCIA_ALCANCE)
            max_err = max(max_err, err)
            if err > TOLERANCIA_ALCANCE + 0.005:
                errores.append(
                    "  ADVERTENCIA: {} casilla {} error IK = {:.3f} m".format(nombre, casilla, err)
                )

    evaluar(brazo1, brazo2, "Brazo1(X)")
    evaluar(brazo2, brazo1, "Brazo2(O)")

    if errores:
        print("\n--- Validacion de alcance IK ---")
        for e in errores:
            print(e)
        print("  (error maximo: {:.3f} m)".format(max_err))
    else:
        print("Validacion IK: ambos brazos alcanzan las 9 casillas (error max={:.3f} m).".format(max_err))

    # Regresar a pose neutra tras validacion
    mover_a_pose(p_mod, brazo1, POSE_NEUTRA, 100)
    mover_a_pose(p_mod, brazo2, POSE_NEUTRA, 100)


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Demo: dos brazos KUKA juegan gato con PyBullet."
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Ejecutar en modo DIRECT sin ventana grafica (para pruebas).",
    )
    parser.add_argument(
        "--partidas",
        type=int,
        default=PARTIDAS_HEADLESS,
        help="Numero de partidas a jugar en modo headless (default={}).".format(PARTIDAS_HEADLESS),
    )
    parser.add_argument(
        "--validar-ik",
        action="store_true",
        help="Ejecutar validacion de alcance IK al inicio (demora ~30 s).",
    )
    args = parser.parse_args()

    import pybullet as p
    import pybullet_data

    # Conectar al motor de fisica
    modo = p.DIRECT if args.headless else p.GUI
    cid = p.connect(modo)
    print("PyBullet conectado (modo={}, client_id={}).".format(
        "DIRECT" if args.headless else "GUI", cid
    ))

    try:
        demo = DemoGato(p, headless=args.headless)
        demo.inicializar_escena()

        if args.validar_ik:
            print("\nEjecutando validacion de alcance IK (puede tardar ~30 s)...")
            validar_alcance_ik(p, demo.brazo1_id, demo.brazo2_id)

        if args.headless:
            demo.bucle_headless(num_partidas=args.partidas)
        else:
            demo.bucle_gui()

    finally:
        p.disconnect()
        print("PyBullet desconectado.")


if __name__ == "__main__":
    main()
