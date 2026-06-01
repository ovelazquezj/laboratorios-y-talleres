"""
Verificacion de Fase 0 para el Componente B.

PyBullet expone funciones implementadas en C; inspect.signature no aplica.
La verificacion real es invocarlas en modo DIRECT (sin GUI) y comprobar:
  - version de pybullet y ruta de pybullet_data
  - existencia del URDF KUKA iiwa en pybullet_data
  - loadURDF, getNumJoints, getJointInfo
  - calculateInverseKinematics (firma vigente: bodyUniqueId, endEffectorLinkIndex,
    targetPosition) y variante con targetOrientation
  - setJointMotorControl2 y setJointMotorControlArray (control de articulaciones)
  - creacion de cuerpos visuales para marcas (createVisualShape/createMultiBody)
"""

import os
import sys


def main():
    import pybullet as p
    import pybullet_data

    print(f"pybullet version (getAPIVersion): {p.getAPIVersion()}")
    data_path = pybullet_data.getDataPath()
    print(f"pybullet_data path: {data_path}")

    # URDF candidatos en pybullet_data
    candidatos = [
        "kuka_iiwa/model.urdf",
        "kuka_iiwa/kuka_with_gripper2.sdf",
        "franka_panda/panda.urdf",
        "plane.urdf",
    ]
    print("\n--- URDF/recursos en pybullet_data ---")
    for c in candidatos:
        existe = os.path.exists(os.path.join(data_path, c))
        print(f"  {'OK ' if existe else 'NO '} {c}")

    # Conexion DIRECT (sin ventana)
    cid = p.connect(p.DIRECT)
    print(f"\nconnect(DIRECT) -> client id {cid}")
    p.setAdditionalSearchPath(data_path)
    p.setGravity(0, 0, -9.81)

    plane = p.loadURDF("plane.urdf")
    print(f"loadURDF('plane.urdf') -> body id {plane}")

    kuka = p.loadURDF("kuka_iiwa/model.urdf", [0, 0, 0], useFixedBase=True)
    print(f"loadURDF('kuka_iiwa/model.urdf', useFixedBase=True) -> body id {kuka}")

    n = p.getNumJoints(kuka)
    print(f"getNumJoints(kuka) -> {n}")
    print("--- articulaciones ---")
    for i in range(n):
        info = p.getJointInfo(kuka, i)
        joint_name = info[1].decode("utf-8")
        joint_type = info[2]
        print(f"  joint {i}: name={joint_name}, type={joint_type}")
    end_effector = n - 1
    print(f"end effector link index asumido: {end_effector}")

    # calculateInverseKinematics - firma posicional vigente
    target = [0.4, 0.0, 0.4]
    ik = p.calculateInverseKinematics(kuka, end_effector, target)
    print(f"\ncalculateInverseKinematics(kuka, {end_effector}, {target})")
    print(f"  -> {len(ik)} valores articulares: {[round(x, 3) for x in ik]}")

    # variante con orientacion (quaternion apuntando hacia abajo)
    orient = p.getQuaternionFromEuler([3.1416, 0, 0])
    ik2 = p.calculateInverseKinematics(kuka, end_effector, target, orient)
    print(f"calculateInverseKinematics(... , targetOrientation) -> {len(ik2)} valores")

    # setJointMotorControl2 (un joint)
    p.setJointMotorControl2(
        bodyUniqueId=kuka,
        jointIndex=0,
        controlMode=p.POSITION_CONTROL,
        targetPosition=ik[0],
        force=200,
    )
    print("\nsetJointMotorControl2(POSITION_CONTROL) -> OK")

    # setJointMotorControlArray (varios joints) - firma vigente
    p.setJointMotorControlArray(
        bodyUniqueId=kuka,
        jointIndices=list(range(n)),
        controlMode=p.POSITION_CONTROL,
        targetPositions=list(ik),
        forces=[200] * n,
    )
    print("setJointMotorControlArray(POSITION_CONTROL) -> OK")

    # avanzar la simulacion unos pasos y leer estado del efector
    for _ in range(50):
        p.stepSimulation()
    ls = p.getLinkState(kuka, end_effector)
    pos = ls[0]
    print(f"\ntras 50 pasos, posicion efector: {[round(x, 3) for x in pos]}")

    # creacion de marca visual (para X / O fisicas)
    vis = p.createVisualShape(p.GEOM_BOX, halfExtents=[0.03, 0.03, 0.01], rgbaColor=[1, 0, 0, 1])
    body = p.createMultiBody(baseMass=0, baseVisualShapeIndex=vis, basePosition=[0.4, 0.0, 0.01])
    print(f"createVisualShape + createMultiBody (marca) -> body id {body}")

    p.disconnect()
    print("\n======================================================================")
    print("VERIFICACION PYBULLET: OK - firmas vigentes confirmadas")
    print("======================================================================")
    print("Resumen para el Componente B:")
    print(f"  - URDF: kuka_iiwa/model.urdf en pybullet_data ({n} joints, efector link {end_effector})")
    print("  - IK posicional: calculateInverseKinematics(body, eeLink, targetPos[, targetOrn])")
    print("  - Control: setJointMotorControl2 y setJointMotorControlArray con POSITION_CONTROL")
    print("  - Marcas: createVisualShape(GEOM_BOX/...) + createMultiBody(baseMass=0)")
    sys.exit(0)


if __name__ == "__main__":
    main()
