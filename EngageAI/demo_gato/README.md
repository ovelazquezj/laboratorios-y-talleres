# Demo: Dos Brazos KUKA Juegan Gato — Componente B

Demo de Embodied AI para el taller de captacion de la carrera de Ingenieria en IA,
Global University. Dos brazos roboticos KUKA iiwa simulados juegan una partida de
gato (tres en linea) en un entorno de fisica PyBullet.

---

## Dependencias y versiones

| Paquete        | Version verificada | Notas                                      |
|----------------|-------------------|--------------------------------------------|
| Python         | 3.10              | Requerido; pybullet no compila en 3.13 en Windows sin compilador C++ |
| pybullet       | 3.x (API 202010061) | Instalado via conda en el env `pybullet-lab` |
| pybullet_data  | incluido con pybullet | URDF de KUKA iiwa y plane incluidos      |

### Nota importante — Windows y Python 3.13

En Windows, `pip install pybullet` con Python 3.13 falla porque no existe wheel
binario en PyPI y se requiere un compilador C++ (MSVC) para compilar desde fuente.
Se recomienda usar el entorno conda `pybullet-lab` que ya tiene pybullet funcional
con Python 3.10.

---

## Crear y activar el entorno (si no existe aun)

```bash
conda create -n pybullet-lab python=3.10 -y
conda activate pybullet-lab
pip install pybullet
```

Si el entorno `pybullet-lab` ya existe con pybullet instalado, no es necesario
volver a crearlo.

---

## Comando de ejecucion

Desde la raiz del proyecto (o desde cualquier directorio con ruta absoluta):

```bash
# Modo GUI — para el instructor (requiere entorno grafico):
conda run -n pybullet-lab python demo_gato/gato_pybullet.py

# Modo GUI con validacion de alcance IK al inicio:
conda run -n pybullet-lab python demo_gato/gato_pybullet.py --validar-ik

# Modo headless — pruebas automatizadas sin ventana (3 partidas por defecto):
conda run -n pybullet-lab python demo_gato/gato_pybullet.py --headless

# Modo headless con numero de partidas personalizado:
conda run -n pybullet-lab python demo_gato/gato_pybullet.py --headless --partidas 5

# Prueba aislada de la logica de gato (sin pybullet):
conda run -n pybullet-lab python demo_gato/tictactoe.py
```

---

## Administracion con scripts (punto unico)

Alternativa a los comandos anteriores: el script de administracion inicia, detiene,
reinicia, da estado y muestra logs de la demo. Hay version PowerShell (`manage.ps1`,
recomendada en Windows) y Bash (`manage.sh`). Gestiona el proceso por PID y registra la
salida en `gato.log`.

PowerShell (Windows):

    cd demo_gato
    .\manage.ps1 start             # abre la ventana de PyBullet (la demo arranca)
    .\manage.ps1 status            # indica si esta en ejecucion (PID) y ultimas lineas del log
    .\manage.ps1 logs              # sigue el log en tiempo real (Ctrl+C para salir)
    .\manage.ps1 restart           # reinicia la demo
    .\manage.ps1 stop              # cierra la demo y su ventana

Bash (Linux/Mac o Git Bash):

    cd demo_gato
    bash manage.sh start
    bash manage.sh status
    bash manage.sh stop

Puedes pasar argumentos extra a la demo tras `start`, por ejemplo: `.\manage.ps1 start
--partidas 5`. Verbos en espanol: `iniciar`, `detener`, `reiniciar`, `estatus`. El entorno
conda por defecto es `pybullet-lab`; para usar otro, define la variable `GATO_ENV`.

---

## Controles del instructor (modo GUI)

| Tecla           | Accion                                      |
|-----------------|---------------------------------------------|
| `ESPACIO` o `p` | Pausar / continuar el juego automatico      |
| `n`             | Avanzar una jugada (paso a paso)            |
| `b`             | Retroceder una jugada (deshacer la ultima)  |
| `r`             | Reiniciar la partida                        |
| `+` / `-`       | Mas lento / mas rapido (en vivo)            |
| `q` o `ESC`     | Salir de la demo                            |

Los controles se imprimen en consola al iniciar la demo. Para revisar la partida paso a
paso: pulsa ESPACIO para pausar y avanza con `n` o retrocede con `b`; o arranca ya en modo
paso a paso poniendo `MODO_PASO_A_PASO = True`.

---

## Parametros ajustables

Todos los parametros estan al inicio del archivo `gato_pybullet.py`,
claramente identificados con comentarios. Los mas relevantes son:

### Velocidad y ritmo

| Parametro             | Valor por defecto | Descripcion                                         |
|-----------------------|-------------------|-----------------------------------------------------|
| `FACTOR_TIEMPO`       | 2.0               | Escala el tiempo real del movimiento del brazo: 1.0 = tiempo real, 2.0 = al doble de tiempo (mas lento), 0.5 = mas rapido. Ajustable en vivo con + / - |
| `PASOS_APROX`         | 350               | Pasos MAXIMOS para aproximarse (el brazo se detiene antes al llegar) |
| `PASOS_DESCENSO`      | 450               | Pasos MAXIMOS para descender a la casilla (se detiene antes al llegar) |
| `PASOS_REGRESO`       | 160               | Pasos para regresar a pose neutra                   |
| `TOLERANCIA_ALCANCE`  | 0.03              | Distancia (m) efector-objetivo que se considera "alcanzado" |
| `PAUSA_ENTRE_JUGADAS` | 1.2               | Segundos de pausa tras colocar una marca (solo GUI) |

Nota tecnica: el brazo se mueve HASTA ALCANZAR el objetivo (con `TOLERANCIA_ALCANCE`) o
hasta agotar los pasos maximos; asi siempre baja correctamente al tablero en cualquier
casilla, incluida la ultima jugada. Los dos brazos se orientan para MIRAR al tablero
(el Brazo 2 se carga girado 180 grados) y la IK usa null-space para soluciones estables.

En modo GUI los movimientos ahora se reproducen en TIEMPO REAL (antes eran casi
instantaneos). Para narrar con calma: sube `FACTOR_TIEMPO` (p. ej. 3.0) o pulsa `+` durante
la demo. Para acelerar: baja `FACTOR_TIEMPO` (p. ej. 1.0) o pulsa `-`.

### Estrategia de juego

| Parametro          | Opciones              | Descripcion                              |
|--------------------|-----------------------|------------------------------------------|
| `ESTRATEGIA_BRAZO1`| `"minimax"` / `"aleatorio"` | Estrategia del Brazo 1 (X, rojo)   |
| `ESTRATEGIA_BRAZO2`| `"minimax"` / `"aleatorio"` | Estrategia del Brazo 2 (O, azul)   |

Con ambos en `"minimax"` la partida siempre termina en empate (juego perfecto).
Con uno en `"aleatorio"` el minimax gana de manera consistente, lo que resulta
mas dinamico para la demostracion.

Recomendacion para el taller:
  - `ESTRATEGIA_BRAZO1 = "minimax"` y `ESTRATEGIA_BRAZO2 = "aleatorio"`
  - Esto produce partidas variadas donde Brazo 1 (X) gana o empata.

### Continuidad y reinicio

| Parametro           | Valor por defecto | Descripcion                                              |
|---------------------|-------------------|----------------------------------------------------------|
| `AUTO_REINICIAR`    | True              | En GUI, al terminar una partida inicia otra automaticamente (la demo no se detiene tras un solo juego) |
| `PAUSA_FIN_PARTIDA` | 3.0               | Segundos que se muestra el resultado antes de reiniciar  |
| `MODO_PASO_A_PASO`  | False             | True: arranca pausado; cada jugada se ejecuta al pulsar `n` |

En modo GUI tambien puedes reiniciar en cualquier momento con `r`. En modo headless la demo
juega `PARTIDAS_HEADLESS` partidas (default 3) y termina; `--partidas N` cambia el numero.

### Geometria del tablero y posicion de brazos

| Parametro       | Valor por defecto | Descripcion                                  |
|-----------------|-------------------|----------------------------------------------|
| `LADO_TABLERO`  | 0.30              | Lado del tablero en metros (casillas de 0.1 m)|
| `CENTRO_TABLERO`| [0.0, 0.0, 0.0]   | Centro del tablero en el plano XY            |
| `BASE_BRAZO1`   | [0.0, 0.55, 0.0]  | Posicion base del Brazo 1 (X, al sur)        |
| `BASE_BRAZO2`   | [0.0, -0.55, 0.0] | Posicion base del Brazo 2 (O, al norte)      |
| `ALTURA_APROX`  | 0.25              | Altura de aproximacion sobre la casilla (m)  |
| `ALTURA_COLOCACION` | 0.07          | Altura al colocar la marca (m)               |

---

## Estructura de archivos

```
demo_gato/
  gato_pybullet.py   # Script principal: escena, IK, turnos, GUI, controles
  tictactoe.py       # Logica pura del gato (minimax) — sin dependencia de pybullet
  README.md          # Este archivo
```

---

## Descripcion de la demo

Al ejecutar en modo GUI:

1. Se abre la ventana de PyBullet con el tablero 3x3 visible y ambos brazos KUKA
   en posicion de reposo a lados opuestos del tablero.
2. Los brazos juegan automaticamente: el Brazo 1 (X, marca roja) mueve su efector
   a la casilla elegida usando cinematica inversa, desciende y materializa la marca.
3. Luego el Brazo 2 (O, marca azul) hace lo mismo con un cilindro azul.
4. Al detectar ganador o empate, se anuncia en consola en espanol.
5. Al terminar, la demo inicia otra partida automaticamente. El instructor tambien puede
   reiniciar con `r`, pausar con ESPACIO y revisar jugada por jugada con `n` (avanzar) y `b` (retroceder).

La simulacion usa `setRealTimeSimulation(0)` y avanza con `stepSimulation` a ritmo
controlado, lo que garantiza estabilidad (las marcas son estaticas, baseMass=0).
