/**
 * app.js — Orquestador principal de la interfaz web PDDL.
 *
 * Responsabilidades:
 *   - Carga los ejemplos via GET /api/examples al inicio.
 *   - Gestiona el selector de problema (P1/P2/P3).
 *   - Envia {dominio, problema} a POST /api/plan.
 *   - Muestra el plan en el panel de acciones.
 *   - Coordina el motor de animacion (animation.js).
 *   - Maneja errores: sin_plan, error_sintaxis, red.
 *   - Modo mock para desarrollo/prueba sin backend (USAR_MOCK = false por defecto).
 */

'use strict';

// ------------------------------------------------------------
// Modo simulado (mock) para desarrollo sin backend
// Cambiar a true SOLO para pruebas sin servidor.
// ------------------------------------------------------------
var USAR_MOCK = false;

// Datos de referencia del Problema 1 (8 acciones) para el mock
var MOCK_EXAMPLES = {
    dominio: [
        '(define (domain almacen)',
        '  (:requirements :strips :typing)',
        '',
        '  (:types',
        '    robot',
        '    caja',
        '    ubicacion',
        '  )',
        '',
        '  (:predicates',
        '    (robot-en ?r - robot ?l - ubicacion)',
        '    (caja-en ?c - caja ?l - ubicacion)',
        '    (conectado ?desde - ubicacion ?hacia - ubicacion)',
        '    (cargando ?r - robot ?c - caja)',
        '    (libre ?r - robot)',
        '  )',
        '',
        '  (:action mover',
        '    :parameters (?r - robot ?desde - ubicacion ?hacia - ubicacion)',
        '    :precondition (and',
        '      (robot-en ?r ?desde)',
        '      (conectado ?desde ?hacia)',
        '    )',
        '    :effect (and',
        '      (not (robot-en ?r ?desde))',
        '      (robot-en ?r ?hacia)',
        '    )',
        '  )',
        '',
        '  (:action recoger',
        '    :parameters (?r - robot ?c - caja ?l - ubicacion)',
        '    :precondition (and',
        '      (robot-en ?r ?l)',
        '      (caja-en ?c ?l)',
        '      (libre ?r)',
        '    )',
        '    :effect (and',
        '      (not (caja-en ?c ?l))',
        '      (not (libre ?r))',
        '      (cargando ?r ?c)',
        '    )',
        '  )',
        '',
        '  (:action soltar',
        '    :parameters (?r - robot ?c - caja ?l - ubicacion)',
        '    :precondition (and',
        '      (robot-en ?r ?l)',
        '      (cargando ?r ?c)',
        '    )',
        '    :effect (and',
        '      (caja-en ?c ?l)',
        '      (libre ?r)',
        '      (not (cargando ?r ?c))',
        '    )',
        '  )',
        ')'
    ].join('\n'),
    problemas: [
        {
            id: 'p1',
            nombre: 'Problema 1 - una caja',
            problema: [
                '(define (problem almacen-p1)',
                '  (:domain almacen)',
                '',
                '  (:objects',
                '    robot1 - robot',
                '    caja1 - caja',
                '    c_1_1 c_1_2 c_1_3 c_1_4',
                '    c_2_1 c_2_2 c_2_3 c_2_4',
                '    c_3_1 c_3_2 c_3_3 c_3_4',
                '    c_4_1 c_4_2 c_4_3 c_4_4 - ubicacion',
                '  )',
                '',
                '  (:init',
                '    (robot-en robot1 c_4_4)',
                '    (libre robot1)',
                '    (caja-en caja1 c_3_3)',
                '    (conectado c_1_1 c_2_1) (conectado c_1_1 c_1_2)',
                '    (conectado c_1_2 c_1_1) (conectado c_1_2 c_2_2) (conectado c_1_2 c_1_3)',
                '    (conectado c_1_3 c_1_2) (conectado c_1_3 c_2_3) (conectado c_1_3 c_1_4)',
                '    (conectado c_1_4 c_1_3) (conectado c_1_4 c_2_4)',
                '    (conectado c_2_1 c_1_1) (conectado c_2_1 c_3_1) (conectado c_2_1 c_2_2)',
                '    (conectado c_2_2 c_1_2) (conectado c_2_2 c_2_1) (conectado c_2_2 c_3_2) (conectado c_2_2 c_2_3)',
                '    (conectado c_2_3 c_1_3) (conectado c_2_3 c_2_2) (conectado c_2_3 c_3_3) (conectado c_2_3 c_2_4)',
                '    (conectado c_2_4 c_1_4) (conectado c_2_4 c_2_3) (conectado c_2_4 c_3_4)',
                '    (conectado c_3_1 c_2_1) (conectado c_3_1 c_4_1) (conectado c_3_1 c_3_2)',
                '    (conectado c_3_2 c_2_2) (conectado c_3_2 c_3_1) (conectado c_3_2 c_4_2) (conectado c_3_2 c_3_3)',
                '    (conectado c_3_3 c_2_3) (conectado c_3_3 c_3_2) (conectado c_3_3 c_4_3) (conectado c_3_3 c_3_4)',
                '    (conectado c_3_4 c_2_4) (conectado c_3_4 c_3_3) (conectado c_3_4 c_4_4)',
                '    (conectado c_4_1 c_3_1) (conectado c_4_1 c_4_2)',
                '    (conectado c_4_2 c_3_2) (conectado c_4_2 c_4_1) (conectado c_4_2 c_4_3)',
                '    (conectado c_4_3 c_3_3) (conectado c_4_3 c_4_2) (conectado c_4_3 c_4_4)',
                '    (conectado c_4_4 c_3_4) (conectado c_4_4 c_4_3)',
                '  )',
                '',
                '  (:goal (and',
                '    (caja-en caja1 c_1_1)',
                '  ))',
                ')'
            ].join('\n')
        },
        {
            id: 'p2',
            nombre: 'Problema 2 - dos cajas',
            problema: ''   // En modo mock solo P1 tiene mock de plan
        },
        {
            id: 'p3',
            nombre: 'Problema 3 - tres cajas',
            problema: ''
        }
    ]
};

var MOCK_PLAN_P1 = {
    ok: true,
    status: 'SOLVED_SATISFICING',
    num_acciones: 8,
    plan: [
        { indice: 0, nombre: 'mover',  parametros: ['robot1','c_4_4','c_3_4'], texto: 'mover(robot1, c_4_4, c_3_4)' },
        { indice: 1, nombre: 'mover',  parametros: ['robot1','c_3_4','c_3_3'], texto: 'mover(robot1, c_3_4, c_3_3)' },
        { indice: 2, nombre: 'recoger',parametros: ['robot1','caja1','c_3_3'], texto: 'recoger(robot1, caja1, c_3_3)' },
        { indice: 3, nombre: 'mover',  parametros: ['robot1','c_3_3','c_3_2'], texto: 'mover(robot1, c_3_3, c_3_2)' },
        { indice: 4, nombre: 'mover',  parametros: ['robot1','c_3_2','c_2_2'], texto: 'mover(robot1, c_3_2, c_2_2)' },
        { indice: 5, nombre: 'mover',  parametros: ['robot1','c_2_2','c_2_1'], texto: 'mover(robot1, c_2_2, c_2_1)' },
        { indice: 6, nombre: 'mover',  parametros: ['robot1','c_2_1','c_1_1'], texto: 'mover(robot1, c_2_1, c_1_1)' },
        { indice: 7, nombre: 'soltar', parametros: ['robot1','caja1','c_1_1'], texto: 'soltar(robot1, caja1, c_1_1)' }
    ],
    estado_inicial: {
        robot: { id: 'robot1', celda: 'c_4_4' },
        cajas: [ { id: 'caja1', celda: 'c_3_3' } ]
    },
    metas: [ { caja: 'caja1', celda: 'c_1_1' } ]
};

// ------------------------------------------------------------
// Estado global de la aplicacion
// ------------------------------------------------------------

var ejemplosCargados = null;   // respuesta de GET /api/examples
var motorAnimacion   = null;   // instancia de crearMotorAnimacion
var planActual       = null;   // ultima respuesta ok:true de POST /api/plan

// ------------------------------------------------------------
// Inicio: esperar a que el DOM este listo
// ------------------------------------------------------------

document.addEventListener('DOMContentLoaded', function() {
    inicializarUI();
    cargarEjemplos();
});

// ------------------------------------------------------------
// Inicializacion de UI
// ------------------------------------------------------------

function inicializarUI() {
    var canvas = document.getElementById('canvas-rejilla');

    // Crear motor de animacion
    motorAnimacion = crearMotorAnimacion(
        canvas,
        onPasoAnimacionCambia,
        onFinAnimacion,
        mostrarAvisoAnimacion
    );

    // Ajustar tamano del canvas al contenedor
    ajustarCanvas();
    window.addEventListener('resize', ajustarCanvas);

    // Selector de problema
    var selectorProblema = document.getElementById('selector-problema');
    selectorProblema.addEventListener('change', function() {
        cargarProblemaSeleccionado();
    });

    // Botones principales
    document.getElementById('btn-planificar').addEventListener('click', ejecutarPlan);
    document.getElementById('btn-restablecer').addEventListener('click', restablecerEjemplo);

    // Controles de animacion
    document.getElementById('btn-reproducir').addEventListener('click', function() {
        if (!motorAnimacion.tienePlan()) return;
        motorAnimacion.reproducir();
        actualizarBotonesAnimacion();
    });

    document.getElementById('btn-pausar').addEventListener('click', function() {
        motorAnimacion.pausar();
        actualizarBotonesAnimacion();
    });

    document.getElementById('btn-reiniciar-anim').addEventListener('click', function() {
        motorAnimacion.reiniciar();
        actualizarBotonesAnimacion();
    });

    document.getElementById('btn-paso').addEventListener('click', function() {
        if (!motorAnimacion.tienePlan()) return;
        motorAnimacion.pasoASiguiente();
        actualizarBotonesAnimacion();
    });

    actualizarBotonesAnimacion();
}

/**
 * Ajusta el canvas para que sea cuadrado y se adapte al contenedor.
 */
function ajustarCanvas() {
    var contenedor = document.getElementById('contenedor-canvas');
    if (!contenedor) return;
    var lado = contenedor.clientWidth;
    if (lado < 100) lado = 100;
    var canvas = document.getElementById('canvas-rejilla');
    if (canvas.width !== lado || canvas.height !== lado) {
        if (motorAnimacion) {
            motorAnimacion.redimensionar(lado);
        } else {
            canvas.width  = lado;
            canvas.height = lado;
        }
    }
}

// ------------------------------------------------------------
// Carga de ejemplos
// ------------------------------------------------------------

function cargarEjemplos() {
    if (USAR_MOCK) {
        procesarEjemplos(MOCK_EXAMPLES);
        return;
    }

    fetch('/api/examples')
        .then(function(resp) {
            if (!resp.ok) throw new Error('Error HTTP ' + resp.status);
            return resp.json();
        })
        .then(function(data) {
            procesarEjemplos(data);
        })
        .catch(function(err) {
            mostrarError('No se pudo cargar los ejemplos del servidor. Recarga la pagina o verifica la conexion.');
            console.error('Error al cargar ejemplos:', err);
        });
}

function procesarEjemplos(data) {
    ejemplosCargados = data;

    // Poblar el selector de problemas
    var selector = document.getElementById('selector-problema');
    selector.innerHTML = '';
    (data.problemas || []).forEach(function(p, idx) {
        var opt = document.createElement('option');
        opt.value = idx;
        opt.textContent = p.nombre;
        selector.appendChild(opt);
    });

    // Precargar dominio y Problema 1
    document.getElementById('editor-dominio').value = data.dominio || '';
    if (data.problemas && data.problemas.length > 0) {
        document.getElementById('editor-problema').value = data.problemas[0].problema || '';
    }

    ocultarError();
    dibujarRejillaVacia();
}

/**
 * Carga el problema seleccionado en el area de texto.
 */
function cargarProblemaSeleccionado() {
    if (!ejemplosCargados) return;
    var idx = parseInt(document.getElementById('selector-problema').value, 10);
    var problema = ejemplosCargados.problemas[idx];
    if (problema) {
        document.getElementById('editor-problema').value = problema.problema || '';
    }
}

/**
 * Restablecer: dominio + problema actualmente seleccionado.
 */
function restablecerEjemplo() {
    if (!ejemplosCargados) {
        cargarEjemplos();
        return;
    }
    document.getElementById('editor-dominio').value = ejemplosCargados.dominio || '';
    cargarProblemaSeleccionado();
    ocultarError();
    ocultarPlan();
    ocultarAvisoAnimacion();
    dibujarRejillaVacia();
    planActual = null;
    actualizarBotonesAnimacion();
}

// ------------------------------------------------------------
// Ejecucion del plan
// ------------------------------------------------------------

function ejecutarPlan() {
    var dominio  = document.getElementById('editor-dominio').value.trim();
    var problema = document.getElementById('editor-problema').value.trim();

    if (!dominio || !problema) {
        mostrarError('Por favor, completa los campos de dominio y problema antes de planificar.');
        return;
    }

    ocultarError();
    ocultarAvisoAnimacion();
    mostrarCargando(true);
    ocultarPlan();
    planActual = null;
    actualizarBotonesAnimacion();

    if (USAR_MOCK) {
        // Simular respuesta del servidor
        setTimeout(function() {
            mostrarCargando(false);
            procesarRespuestaPlan(MOCK_PLAN_P1);
        }, 600);
        return;
    }

    fetch('/api/plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dominio: dominio, problema: problema })
    })
    .then(function(resp) {
        if (!resp.ok) {
            return resp.json().then(function(err) {
                throw { tipo: 'http', mensaje: err.detail || 'Error HTTP ' + resp.status };
            });
        }
        return resp.json();
    })
    .then(function(data) {
        mostrarCargando(false);
        procesarRespuestaPlan(data);
    })
    .catch(function(err) {
        mostrarCargando(false);
        var msg;
        if (err && err.mensaje) {
            msg = err.mensaje;
        } else if (err instanceof TypeError) {
            msg = 'No se pudo conectar con el servidor. Verifica que la aplicacion este activa.';
        } else {
            msg = 'Error inesperado al comunicar con el servidor.';
        }
        mostrarError(msg);
    });
}

/**
 * Procesa la respuesta JSON de POST /api/plan.
 */
function procesarRespuestaPlan(data) {
    if (!data.ok) {
        // Casos sin_plan y error_sintaxis
        var tipo = data.tipo || 'error';
        var msg  = data.mensaje || 'Error desconocido.';
        if (tipo === 'sin_plan') {
            mostrarMensajeSinPlan(msg);
        } else {
            mostrarError(msg);
        }
        dibujarRejillaVacia();
        return;
    }

    // Plan encontrado
    planActual = data;
    mostrarPlan(data.plan || []);
    motorAnimacion.cargarPlan(data);
    actualizarBotonesAnimacion();
}

// ------------------------------------------------------------
// Renderizado del panel del plan
// ------------------------------------------------------------

/**
 * Muestra la lista numerada de acciones en el panel del plan.
 */
function mostrarPlan(acciones) {
    var panel = document.getElementById('panel-plan');
    var contenido = document.getElementById('lista-plan');
    var vacio = document.getElementById('plan-vacio');

    contenido.innerHTML = '';

    if (!acciones || acciones.length === 0) {
        vacio.style.display = '';
        panel.style.display = '';
        return;
    }

    vacio.style.display = 'none';

    acciones.forEach(function(accion, idx) {
        var li = document.createElement('li');
        li.className = 'accion-plan';
        li.dataset.indice = accion.indice !== undefined ? accion.indice : idx;
        li.textContent = accion.texto || accion.nombre;
        contenido.appendChild(li);
    });

    panel.style.display = '';
    ocultarMensajeSinPlan();
}

function ocultarPlan() {
    var panel = document.getElementById('panel-plan');
    panel.style.display = 'none';
    document.getElementById('lista-plan').innerHTML = '';
}

/**
 * Resalta la accion correspondiente al paso actual en el panel.
 */
function onPasoAnimacionCambia(indice) {
    var contenedor = document.getElementById('panel-plan');
    var items = document.querySelectorAll('#lista-plan .accion-plan');
    var activo = null;
    items.forEach(function(item) {
        var itemIndice = parseInt(item.dataset.indice, 10);
        if (itemIndice === indice) {
            item.classList.add('paso-activo');
            activo = item;
        } else {
            item.classList.remove('paso-activo');
        }
    });
    if (activo) {
        mantenerVisibleEnPanel(contenedor, activo);
    }
}

/**
 * Mantiene visible el paso activo desplazando UNICAMENTE el scroll interno del
 * panel del plan. No usa scrollIntoView (que arrastra la ventana y hace que la
 * pagina salte durante la animacion); ajusta solo contenedor.scrollTop con deltas
 * calculados a partir de getBoundingClientRect. Si el item ya esta visible, no
 * mueve nada. La ventana nunca se desplaza.
 */
function mantenerVisibleEnPanel(contenedor, item) {
    if (!contenedor || !item) return;
    var cRect = contenedor.getBoundingClientRect();
    var iRect = item.getBoundingClientRect();
    var margen = 8; // pequeno respiro visual respecto a los bordes del panel
    if (iRect.top < cRect.top + margen) {
        contenedor.scrollTop -= (cRect.top + margen - iRect.top);
    } else if (iRect.bottom > cRect.bottom - margen) {
        contenedor.scrollTop += (iRect.bottom - (cRect.bottom - margen));
    }
}

function onFinAnimacion() {
    actualizarBotonesAnimacion();
}

// ------------------------------------------------------------
// Mensajes de estado
// ------------------------------------------------------------

function mostrarError(msg) {
    var el = document.getElementById('mensaje-error');
    el.textContent = msg;
    el.style.display = '';
    ocultarMensajeSinPlan();
}

function ocultarError() {
    var el = document.getElementById('mensaje-error');
    el.style.display = 'none';
    el.textContent = '';
}

function mostrarMensajeSinPlan(msg) {
    var el = document.getElementById('mensaje-sin-plan');
    el.textContent = msg;
    el.style.display = '';
    ocultarError();
}

function ocultarMensajeSinPlan() {
    var el = document.getElementById('mensaje-sin-plan');
    el.style.display = 'none';
    el.textContent = '';
}

function mostrarAvisoAnimacion(msg) {
    var el = document.getElementById('aviso-animacion');
    el.textContent = msg;
    el.style.display = '';
}

function ocultarAvisoAnimacion() {
    var el = document.getElementById('aviso-animacion');
    el.style.display = 'none';
    el.textContent = '';
}

function mostrarCargando(activo) {
    var el = document.getElementById('estado-cargando');
    el.style.display = activo ? '' : 'none';
    var btn = document.getElementById('btn-planificar');
    btn.disabled = activo;
    btn.textContent = activo ? 'Planificando...' : 'Planificar';
}

// ------------------------------------------------------------
// Dibujo inicial de la rejilla (sin plan)
// ------------------------------------------------------------

function dibujarRejillaVacia() {
    if (!motorAnimacion) return;
    // Si no hay plan cargado, mostrar rejilla neutra
    if (!planActual) {
        var canvas = document.getElementById('canvas-rejilla');
        var ctx = canvas.getContext('2d');
        var L = canvas.width;
        ctx.clearRect(0, 0, L, L);
        // Dibujar rejilla simple sin estado
        dibujarRejillaSimple(ctx, L);
    }
}

/**
 * Dibuja la rejilla base 4x4 sin robot ni cajas.
 */
function dibujarRejillaSimple(ctx, L) {
    var cell = L / 4;
    for (var fila = 1; fila <= 4; fila++) {
        for (var col = 1; col <= 4; col++) {
            var nombre = 'c_' + fila + '_' + col;
            var x = (col - 1) * cell;
            var y = (fila - 1) * cell;

            // Marcar c_4_4 como estacion de carga y c_1_1 como zona de entrega
            if (nombre === 'c_4_4') {
                ctx.fillStyle = '#fff3cd';
            } else if (nombre === 'c_1_1') {
                ctx.fillStyle = '#d1e7dd';
            } else {
                ctx.fillStyle = '#f8f9fa';
            }
            ctx.fillRect(x, y, cell, cell);

            ctx.strokeStyle = '#ced4da';
            ctx.lineWidth = 1;
            ctx.strokeRect(x, y, cell, cell);

            var tamF = Math.max(8, Math.floor(cell * 0.16));
            ctx.fillStyle = '#6c757d';
            ctx.font = tamF + 'px monospace';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'top';
            ctx.fillText(nombre, x + cell / 2, y + 4);
        }
    }
}

// ------------------------------------------------------------
// Estado de los botones de animacion
// ------------------------------------------------------------

function actualizarBotonesAnimacion() {
    if (!motorAnimacion) return;
    var tienePlan = motorAnimacion.tienePlan();
    var reproduciendo = motorAnimacion.estaReproduciendo();
    var pasoActual = motorAnimacion.getPasoActual();
    var totalPasos = motorAnimacion.getTotalPasos();
    var terminado = tienePlan && pasoActual >= totalPasos - 1;

    document.getElementById('btn-reproducir').disabled    = !tienePlan || reproduciendo || terminado;
    document.getElementById('btn-pausar').disabled        = !reproduciendo;
    document.getElementById('btn-reiniciar-anim').disabled = !tienePlan;
    document.getElementById('btn-paso').disabled          = !tienePlan || reproduciendo || terminado;
}
