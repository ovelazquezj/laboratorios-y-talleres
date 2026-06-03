# ¿Qué tan cerca de la realidad?
### Simular física para diseñar Embodied AI y robótica

> **En una frase:** la simulación física **no** es un juguete didáctico — es la herramienta
> central con la que hoy se diseña, entrena y valida robótica real.
> Es *necesaria pero no suficiente*: al final siempre se valida en hardware.

---

## Lo que SÍ es fiel a la realidad

- **El modelo del robot es el real.** El KUKA LBR iiwa de la demo usa el URDF oficial:
  longitudes de eslabón, masas y **límites articulares reales**.
- **La cinemática es exacta.** La IK que lleva el brazo a cada casilla es el mismo cálculo
  que corre un controlador real (alcance, singularidades, colisiones).
- **Dinámica de cuerpo rígido fundamentada:** gravedad, fricción, torques de motor y
  contactos (motor de física Bullet) [1].

## Lo que AÚN no captura bien — el *"sim-to-real gap"* [9]

- **Contacto y fricción finos:** agarrar, deslizar, deformar (lo más difícil de simular).
- **Imperfecciones del hardware:** ruido y latencia de sensores, holgura, flexión, desgaste.
- **Percepción real:** el render es "demasiado limpio" frente a cámaras con luz y sombras.

## Cómo se cierra el hueco

- **Domain randomization:** aleatorizar física y visuales en sim para que la política
  generalice al mundo real [5].
- **System identification:** calibrar la simulación con mediciones del robot físico.
- **Digital twins:** réplicas virtuales de fábricas reales (Industria 4.0) [12].

---

## Ejemplos reales verificables

- **Robot Minitaur (Google) aprende a caminar** — entrenado en **PyBullet** y transferido
  al robot físico [2].
- **Mano robótica resuelve el cubo Rubik (OpenAI)** — entrenada **100% en simulación** con
  domain randomization, desplegada en una mano Shadow real [3].
- **Cuadrúpedo ANYmal (ETH Zúrich)** — marchas ágiles aprendidas en simulación y ejecutadas
  en el robot real [4].
- *Industria:* Tesla (Optimus), Figure y Boston Dynamics iteran su control en simulación
  antes de tocar hardware.

## El espectro de herramientas

| Herramienta | Para qué sirve |
|---|---|
| **PyBullet** [1] | Gratis y ligero — prototipado y enseñanza (**esta demo**) |
| **MuJoCo** [6] | Contacto preciso — estándar en aprendizaje por refuerzo |
| **NVIDIA Isaac Sim** [7] | Fotorrealista + GPU — sim-to-real industrial |
| **Gazebo** [8] | Integración con ROS (robots reales) |

---

## Conexión con el taller

- **PDDL** = *qué hacer y en qué orden* (planificación de tareas). Se conecta a robots
  reales con ROSPlan [10] y usa el planificador Fast Downward [11].
- **PyBullet** = *cómo ejecutarlo con un cuerpo físico* (cinemática + dinámica).
- Juntos son los **dos pilares** de la Embodied AI.

## Para llevar

> El ingeniero de IA encarnada vive el **80–90 % del tiempo en un simulador como éste**.
> Lo que ves aquí es, literalmente, el *pipeline* con el que se diseña un robot real hoy.

---

## Fuentes

1. Coumans, E. & Bai, Y. (2016–2021). *PyBullet, a Python module for physics simulation for
   games, robotics and machine learning.* https://pybullet.org
2. Tan, J., Zhang, T., Coumans, E., et al. (2018). *Sim-to-Real: Learning Agile Locomotion
   for Quadruped Robots.* Robotics: Science and Systems (RSS). arXiv:1804.10332.
   *(Entrenado en PyBullet y transferido al robot Minitaur real.)*
3. OpenAI et al. (2019). *Solving Rubik's Cube with a Robot Hand.* arXiv:1910.07113.
   https://openai.com/research/solving-rubiks-cube-with-a-robot-hand
4. Hwangbo, J., Lee, J., Dosovitskiy, A., et al. (2019). *Learning agile and dynamic motor
   skills for legged robots.* Science Robotics, 4(26). DOI:10.1126/scirobotics.aau5872.
   arXiv:1901.08652.
5. Tobin, J., Fong, R., Ray, A., et al. (2017). *Domain Randomization for Transferring Deep
   Neural Networks from Simulation to the Real World.* IEEE/RSJ IROS. arXiv:1703.06907.
6. Todorov, E., Erez, T. & Tassa, Y. (2012). *MuJoCo: A physics engine for model-based
   control.* IEEE/RSJ IROS. https://mujoco.org *(Liberado como código abierto por Google
   DeepMind en 2022.)*
7. Makoviychuk, V., Wawrzyniak, L., Guo, Y., et al. (2021). *Isaac Gym: High Performance
   GPU-Based Physics Simulation for Robot Learning.* arXiv:2108.10470.
   NVIDIA Isaac Sim: https://developer.nvidia.com/isaac/sim
8. Koenig, N. & Howard, A. (2004). *Design and use paradigms for Gazebo, an open-source
   multi-robot simulator.* IEEE/RSJ IROS. https://gazebosim.org
9. Zhao, W., Queralta, J. P. & Westerlund, T. (2020). *Sim-to-Real Transfer in Deep
   Reinforcement Learning for Robotics: a Survey.* IEEE SSCI. arXiv:2009.13303.
10. Cashmore, M., Fox, M., Long, D., et al. (2015). *ROSPlan: Planning in the Robot Operating
    System.* ICAPS. *(Integra planificación PDDL con ROS — el puente al robot real.)*
11. Helmert, M. (2006). *The Fast Downward Planning System.* Journal of Artificial
    Intelligence Research, 26, 191–246. *(El planificador que usa el componente PDDL del taller.)*
12. NVIDIA Omniverse — *Digital twins industriales* (p. ej., gemelo digital de fábrica del
    BMW Group, 2021). https://www.nvidia.com/en-us/omniverse/
