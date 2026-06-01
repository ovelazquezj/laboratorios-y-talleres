"""
tictactoe.py — Logica pura del juego gato (tres en linea).

Sin dependencia de pybullet. Puede probarse de forma aislada.
Exporta: Tablero, evaluar, minimax, elegir_jugada.
"""

import random
import math

# Representacion del tablero: lista de 9 elementos (indices 0..8)
#   fila 0: [0,1,2], fila 1: [3,4,5], fila 2: [6,7,8]
# Valores: None = libre, "X" = jugador X, "O" = jugador O

LINEAS_GANADORAS = [
    (0, 1, 2),  # fila 0
    (3, 4, 5),  # fila 1
    (6, 7, 8),  # fila 2
    (0, 3, 6),  # columna 0
    (1, 4, 7),  # columna 1
    (2, 5, 8),  # columna 2
    (0, 4, 8),  # diagonal principal
    (2, 4, 6),  # diagonal secundaria
]


def tablero_inicial():
    """Devuelve un tablero vacio (lista de 9 None)."""
    return [None] * 9


def casillas_libres(tablero):
    """Devuelve lista de indices de casillas libres."""
    return [i for i, v in enumerate(tablero) if v is None]


def ganador(tablero):
    """Devuelve 'X', 'O' o None segun quien haya ganado (o nadie)."""
    for a, b, c in LINEAS_GANADORAS:
        if tablero[a] is not None and tablero[a] == tablero[b] == tablero[c]:
            return tablero[a]
    return None


def es_empate(tablero):
    """True si el tablero esta lleno y no hay ganador."""
    return ganador(tablero) is None and len(casillas_libres(tablero)) == 0


def es_terminal(tablero):
    """True si la partida termino (ganador o empate)."""
    return ganador(tablero) is not None or es_empate(tablero)


def linea_ganadora(tablero):
    """Devuelve la tupla (i,j,k) de la linea ganadora, o None."""
    for linea in LINEAS_GANADORAS:
        a, b, c = linea
        if tablero[a] is not None and tablero[a] == tablero[b] == tablero[c]:
            return linea
    return None


def hacer_jugada(tablero, casilla, jugador):
    """Devuelve nuevo tablero con la jugada aplicada (no muta el original)."""
    nuevo = tablero[:]
    nuevo[casilla] = jugador
    return nuevo


def indice_a_fila_col(indice):
    """Convierte indice 0..8 a (fila, col) con base 0."""
    return divmod(indice, 3)


def fila_col_a_indice(fila, col):
    """Convierte (fila, col) a indice 0..8."""
    return fila * 3 + col


# ---------------------------------------------------------------------------
# Minimax
# ---------------------------------------------------------------------------

def _puntaje(tablero, jugador_max, profundidad):
    """Puntaje desde la perspectiva del jugador_max."""
    g = ganador(tablero)
    if g == jugador_max:
        return 10 - profundidad
    if g is not None:
        return profundidad - 10
    return 0  # empate


def _oponente(jugador):
    return "O" if jugador == "X" else "X"


def minimax(tablero, jugador_actual, jugador_max, profundidad=0):
    """
    Retorna (puntaje, mejor_casilla).
    jugador_max: el jugador que maximiza (el que llama).
    jugador_actual: de quien es el turno en este nivel.
    """
    if es_terminal(tablero):
        return _puntaje(tablero, jugador_max, profundidad), None

    libres = casillas_libres(tablero)
    maximizando = (jugador_actual == jugador_max)

    mejor_puntaje = -math.inf if maximizando else math.inf
    mejor_casilla = None

    for casilla in libres:
        nuevo_tablero = hacer_jugada(tablero, casilla, jugador_actual)
        puntaje, _ = minimax(nuevo_tablero, _oponente(jugador_actual), jugador_max, profundidad + 1)
        if maximizando:
            if puntaje > mejor_puntaje:
                mejor_puntaje = puntaje
                mejor_casilla = casilla
        else:
            if puntaje < mejor_puntaje:
                mejor_puntaje = puntaje
                mejor_casilla = casilla

    return mejor_puntaje, mejor_casilla


def elegir_jugada(tablero, jugador, estrategia="minimax"):
    """
    Elige la mejor casilla para 'jugador' segun la estrategia.

    estrategia: "minimax" (juego perfecto) | "aleatorio" (casilla al azar)

    Devuelve indice 0..8 de la casilla elegida, o None si no hay libres.
    """
    libres = casillas_libres(tablero)
    if not libres:
        return None

    if estrategia == "aleatorio":
        return random.choice(libres)

    # minimax
    _, casilla = minimax(tablero, jugador, jugador)
    return casilla


# ---------------------------------------------------------------------------
# Tests rapidos (se ejecutan con: python tictactoe.py)
# ---------------------------------------------------------------------------

def _test_bloqueo():
    """X debe bloquear a O si O esta a punto de ganar."""
    tablero = [None, None, None,
               "O",  "O",  None,
               None, None, None]
    casilla = elegir_jugada(tablero, "X", "minimax")
    assert casilla == 5, f"Bloqueo: se esperaba casilla 5, obtuvo {casilla}"
    print("  TEST bloqueo: OK (casilla 5)")


def _test_ganar_inmediato():
    """X debe tomar la casilla ganadora si esta disponible."""
    tablero = ["X", "X",  None,
               "O", "O",  None,
               None, None, None]
    casilla = elegir_jugada(tablero, "X", "minimax")
    assert casilla == 2, f"Ganar inmediato: se esperaba casilla 2, obtuvo {casilla}"
    print("  TEST ganar inmediato: OK (casilla 2)")


def _test_deteccion_ganador():
    tablero = ["X", "X", "X",
               "O", "O", None,
               None, None, None]
    assert ganador(tablero) == "X", "Ganador: deberia ser X"
    print("  TEST deteccion ganador X: OK")


def _test_empate():
    tablero = ["X", "O", "X",
               "X", "X", "O",
               "O", "X", "O"]
    assert es_empate(tablero), "Empate: deberia detectarse empate"
    print("  TEST empate: OK")


def _test_partida_completa():
    """Simula una partida minimax vs minimax (debe terminar en empate)."""
    tablero = tablero_inicial()
    turno = "X"
    movimientos = 0
    while not es_terminal(tablero):
        casilla = elegir_jugada(tablero, turno, "minimax")
        assert casilla is not None
        tablero = hacer_jugada(tablero, casilla, turno)
        turno = _oponente(turno)
        movimientos += 1
    g = ganador(tablero)
    print(f"  TEST partida completa minimax vs minimax: {movimientos} movimientos, resultado={g if g else 'Empate'}")
    # Dos minimax perfectos siempre empatan
    assert g is None, f"Dos minimax perfectos deben empatar, obtuvo ganador={g}"
    print("  TEST partida completa: OK (empate esperado)")


if __name__ == "__main__":
    print("=== Pruebas de tictactoe.py ===")
    _test_deteccion_ganador()
    _test_empate()
    _test_bloqueo()
    _test_ganar_inmediato()
    _test_partida_completa()
    print("=== Todas las pruebas pasaron ===")
