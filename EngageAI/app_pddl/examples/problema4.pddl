(define (problem almacen-p4)
  (:domain almacen)

  (:objects
    robot1 - robot
    caja1 caja2 caja3 caja4 - caja
    c_1_1 c_1_2 c_1_3 c_1_4
    c_2_1 c_2_2 c_2_3 c_2_4
    c_3_1 c_3_2 c_3_3 c_3_4
    c_4_1 c_4_2 c_4_3 c_4_4 - ubicacion
  )

  (:init
    (robot-en robot1 c_1_1)
    (libre robot1)
    (caja-en caja1 c_4_4)
    (caja-en caja2 c_4_1)
    (caja-en caja3 c_1_4)
    (caja-en caja4 c_2_1)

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
    (caja-en caja2 c_2_2)
    (caja-en caja3 c_3_3)
    (caja-en caja4 c_4_4)
    (robot-en robot1 c_1_4)
  ))
)
