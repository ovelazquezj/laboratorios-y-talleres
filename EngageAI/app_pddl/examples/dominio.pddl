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
