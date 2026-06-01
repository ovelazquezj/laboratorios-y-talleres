"""
Modelos Pydantic para los endpoints de la API PDDL.
Siguiendo el contrato definido en ARQUITECTURA_Y_CONTRATOS.md.
"""
from typing import List, Optional
from pydantic import BaseModel


# ---- Request ----

class PlanRequest(BaseModel):
    """Cuerpo de la peticion POST /api/plan."""
    dominio: str
    problema: str


# ---- Submodelos de respuesta exitosa ----

class AccionPlan(BaseModel):
    """Una accion dentro del plan resultante."""
    indice: int          # posicion 0-based en el plan completo
    nombre: str          # nombre de la accion, ej: "mover"
    parametros: List[str]  # nombres limpios de objetos, ej: ["robot1","c_4_4","c_3_4"]
    texto: str           # formato legible: "mover(robot1, c_4_4, c_3_4)"


class EstadoRobot(BaseModel):
    """Posicion inicial del robot."""
    id: str
    celda: str


class EstadoCaja(BaseModel):
    """Posicion inicial de una caja."""
    id: str
    celda: str


class EstadoInicial(BaseModel):
    """Estado inicial extraido del problema PDDL."""
    robot: EstadoRobot
    cajas: List[EstadoCaja]


class Meta(BaseModel):
    """Una meta de tipo caja-en (caja debe quedar en celda)."""
    caja: str
    celda: str


# ---- Respuestas del endpoint /api/plan ----

class RespuestaPlanOk(BaseModel):
    """Respuesta cuando el planificador encuentra un plan."""
    ok: bool = True
    status: str                  # ej: "SOLVED_SATISFICING"
    num_acciones: int
    plan: List[AccionPlan]
    estado_inicial: EstadoInicial
    metas: List[Meta]


class RespuestaError(BaseModel):
    """Respuesta cuando no hay plan o hay error de sintaxis."""
    ok: bool = False
    tipo: str    # "sin_plan" o "error_sintaxis"
    mensaje: str


# ---- Respuesta del endpoint /api/examples ----

class ProblemaEjemplo(BaseModel):
    """Un problema de ejemplo individual."""
    id: str
    nombre: str
    problema: str


class RespuestaExamples(BaseModel):
    """Respuesta de GET /api/examples."""
    dominio: str
    problemas: List[ProblemaEjemplo]
