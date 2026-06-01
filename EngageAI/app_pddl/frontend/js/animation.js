/**
 * animation.js — Render Canvas 2D de la rejilla 4x4 y reproduccion del plan.
 *
 * Responsabilidades:
 *   - Dibujar la rejilla 4x4 con etiquetas de celda.
 *   - Dibujar el robot y las cajas segun el estado actual.
 *   - Interpretar cada accion del plan (mover, recoger, soltar).
 *   - Controles: reproducir, pausar, reiniciar, paso a paso.
 *   - Resaltar el paso actual 1:1 con el panel del plan.
 *   - Degradacion elegante: si una celda no cumple c_FILA_COL 1..4, avisa sin romper.
 */

'use strict';

// ------------------------------------------------------------
// Colores y estilos
// ------------------------------------------------------------
var COLORES = {
    fondo_celda:        '#f8f9fa',
    borde_celda:        '#ced4da',
    borde_celda_hover:  '#adb5bd',
    estacion_carga:     '#fff3cd',   // amarillo suave (c_4_4)
    zona_entrega:       '#d1e7dd',   // verde suave (metas)
    robot_relleno:      '#0d6efd',   // azul
    robot_borde:        '#0a4fc4',
    cajas: [
        { relleno: '#fd7e14', borde: '#c25c00' },   // caja1: naranja
        { relleno: '#6f42c1', borde: '#4c2c8a' },   // caja2: violeta
        { relleno: '#d63384', borde: '#9c1e5e' },   // caja3: rosa
    ],
    etiqueta_celda:     '#6c757d',
    paso_resaltado:     '#ffc107',
    texto_celda_meta:   '#0a5e38',
    texto_carga:        '#7a5000',
    aviso:              '#dc3545',
};

// Duracion de la interpolacion de movimiento en milisegundos
var DURACION_MOVIMIENTO = 500;
// Pausa entre acciones en modo reproducir (ms)
var PAUSA_ENTRE_ACCIONES = 800;

// ------------------------------------------------------------
// Utilidades de celda
// ------------------------------------------------------------

/**
 * Parsea una cadena "c_FILA_COL" y devuelve { fila, col } (ambos 1..4).
 * Retorna null si el formato no es valido o los valores estan fuera de 1..4.
 */
function parsearCelda(cadena) {
    var m = /^c_(\d+)_(\d+)$/.exec(cadena);
    if (!m) return null;
    var fila = parseInt(m[1], 10);
    var col  = parseInt(m[2], 10);
    if (fila < 1 || fila > 4 || col < 1 || col > 4) return null;
    return { fila: fila, col: col };
}

/**
 * Convierte fila/col a coordenadas de pixel del centro de la celda.
 * L = lado del canvas (cuadrado).
 */
function celdaACentro(fila, col, L) {
    var cell = L / 4;
    var x = (col - 1) * cell + cell / 2;
    var y = (fila - 1) * cell + cell / 2;
    return { x: x, y: y };
}

/**
 * Verifica si todas las celdas referidas por el plan son validas (c_FILA_COL con 1..4).
 * Retorna array de cadenas con celdas invalidas encontradas (vacio si todo OK).
 */
function celdasInvalidasEnPlan(plan) {
    var invalidas = [];
    (plan || []).forEach(function(accion) {
        (accion.parametros || []).forEach(function(p) {
            if (/^c_/.test(p) && parsearCelda(p) === null) {
                if (invalidas.indexOf(p) === -1) invalidas.push(p);
            }
        });
    });
    return invalidas;
}

// ------------------------------------------------------------
// Motor de animacion
// ------------------------------------------------------------

/**
 * Crea y devuelve una instancia del motor de animacion.
 *
 * @param {HTMLCanvasElement} canvas  - El elemento canvas donde se dibuja.
 * @param {Function} onPasoChange     - Callback(indice) llamado cuando cambia el paso activo.
 * @param {Function} onFinAnimacion   - Callback() cuando termina la reproduccion automatica.
 * @param {Function} onAviso          - Callback(mensaje) para avisos de degradacion.
 */
function crearMotorAnimacion(canvas, onPasoChange, onFinAnimacion, onAviso) {

    // Estado interno
    var estadoInicial = null;   // { robot: {id,celda}, cajas: [{id,celda}] }
    var metas = [];             // [ {caja, celda} ]
    var plan = [];              // lista de acciones del contrato
    var estadoActual = null;    // estado simulado en el frame actual
    var pasoActual = -1;        // indice de la accion recien aplicada (-1 = antes del inicio)
    var reproduciendo = false;
    var timerReproducir = null;

    // Interpolacion de movimiento del robot
    var interpolacion = null;   // { desde:{x,y}, hasta:{x,y}, t: 0..1, robotEnMovimiento: true }

    // Referencia al requestAnimationFrame activo
    var rafId = null;

    // Tamano del canvas
    var L = canvas.width;

    // --------------------------------------------------------
    // Inicializacion
    // --------------------------------------------------------

    /**
     * Carga un nuevo plan completo y reinicia el estado.
     * Debe llamarse tras recibir la respuesta del backend.
     */
    function cargarPlan(respuesta) {
        detener();

        estadoInicial = JSON.parse(JSON.stringify(respuesta.estado_inicial));
        metas = respuesta.metas || [];
        plan  = respuesta.plan  || [];

        // Verificar degradacion elegante
        var invalidas = celdasInvalidasEnPlan(plan);
        if (invalidas.length > 0) {
            if (typeof onAviso === 'function') {
                onAviso(
                    'La animacion cubre el universo 4x4 estandar. ' +
                    'Celdas no reconocidas en el plan: ' + invalidas.join(', ') + '.'
                );
            }
        }

        reiniciar();
    }

    /**
     * Reconstruye el estado actual desde el estado inicial.
     */
    function reiniciar() {
        detener();
        estadoActual = clonarEstado(estadoInicial);
        pasoActual = -1;
        interpolacion = null;
        notificarPaso(-1);
        dibujar();
    }

    // --------------------------------------------------------
    // Controles publicos
    // --------------------------------------------------------

    function reproducir() {
        if (!plan || plan.length === 0) return;
        if (pasoActual >= plan.length - 1) return;
        reproduciendo = true;
        avanzarConTimer();
    }

    function pausar() {
        reproduciendo = false;
        if (timerReproducir !== null) {
            clearTimeout(timerReproducir);
            timerReproducir = null;
        }
    }

    function detener() {
        pausar();
        if (rafId !== null) {
            cancelAnimationFrame(rafId);
            rafId = null;
        }
    }

    function pasoASiguiente() {
        if (!plan || plan.length === 0) return;
        if (pasoActual >= plan.length - 1) return;
        pausar();
        aplicarSiguienteAccion(false);
    }

    // --------------------------------------------------------
    // Aplicacion de acciones
    // --------------------------------------------------------

    /**
     * Avanza una accion con animacion interpolada y luego, si reproduciendo, programa la siguiente.
     */
    function avanzarConTimer() {
        if (!reproduciendo) return;
        if (pasoActual >= plan.length - 1) {
            reproduciendo = false;
            if (typeof onFinAnimacion === 'function') onFinAnimacion();
            return;
        }
        aplicarSiguienteAccion(true);
    }

    /**
     * Aplica la accion en plan[pasoActual+1].
     * @param {boolean} conInterpolacion - true para animar movimiento; false para snap inmediato.
     */
    function aplicarSiguienteAccion(conInterpolacion) {
        var siguientePaso = pasoActual + 1;
        if (siguientePaso >= plan.length) return;

        var accion = plan[siguientePaso];
        pasoActual = siguientePaso;
        notificarPaso(pasoActual);

        var nombre = (accion.nombre || '').toLowerCase();
        var params  = accion.parametros || [];

        if (nombre === 'mover') {
            // mover(r, desde, hacia)
            var hacia = params[2] || '';
            var celDesde = parsearCelda(estadoActual.robot.celda);
            var celHacia = parsearCelda(hacia);

            if (celDesde && celHacia && conInterpolacion) {
                // Animar interpolacion
                var desde_px = celdaACentro(celDesde.fila, celDesde.col, L);
                var hasta_px = celdaACentro(celHacia.fila,  celHacia.col,  L);
                interpolacion = {
                    desde: desde_px,
                    hasta: hasta_px,
                    t: 0,
                    iniciado: null
                };
                animarInterpolacion(function() {
                    // Cuando termina la interpolacion, actualizar estado y continuar
                    estadoActual.robot.celda = hacia;
                    // Cajas cargadas siguen al robot (posicion visual actualizada al dibujar)
                    interpolacion = null;
                    if (reproduciendo) {
                        timerReproducir = setTimeout(avanzarConTimer, PAUSA_ENTRE_ACCIONES);
                    } else {
                        dibujar();
                    }
                });
            } else {
                // Sin interpolacion o celda invalida: snap inmediato
                estadoActual.robot.celda = hacia;
                interpolacion = null;
                dibujar();
                if (reproduciendo) {
                    timerReproducir = setTimeout(avanzarConTimer, PAUSA_ENTRE_ACCIONES);
                }
            }

        } else if (nombre === 'recoger') {
            // recoger(r, c, l) — la caja queda cargada
            var idCaja = params[1] || '';
            var caja = estadoActual.cajas.find(function(c) { return c.id === idCaja; });
            if (caja) {
                caja.cargada = true;
                // La posicion de la caja queda indeterminada; al dibujar se usa la del robot
            }
            dibujar();
            if (reproduciendo) {
                timerReproducir = setTimeout(avanzarConTimer, PAUSA_ENTRE_ACCIONES);
            }

        } else if (nombre === 'soltar') {
            // soltar(r, c, l) — la caja queda fija en la celda l
            var idCaja2 = params[1] || '';
            var celda   = params[2] || '';
            var caja2 = estadoActual.cajas.find(function(c) { return c.id === idCaja2; });
            if (caja2) {
                caja2.cargada = false;
                caja2.celda   = celda;
            }
            dibujar();
            if (reproduciendo) {
                timerReproducir = setTimeout(avanzarConTimer, PAUSA_ENTRE_ACCIONES);
            }

        } else {
            // Accion desconocida: ignorar y continuar
            dibujar();
            if (reproduciendo) {
                timerReproducir = setTimeout(avanzarConTimer, PAUSA_ENTRE_ACCIONES);
            }
        }
    }

    // --------------------------------------------------------
    // Interpolacion (requestAnimationFrame)
    // --------------------------------------------------------

    function animarInterpolacion(callback) {
        if (rafId !== null) cancelAnimationFrame(rafId);

        function frame(timestamp) {
            if (!interpolacion) { callback(); return; }
            if (interpolacion.iniciado === null) interpolacion.iniciado = timestamp;

            var elapsed = timestamp - interpolacion.iniciado;
            interpolacion.t = Math.min(1, elapsed / DURACION_MOVIMIENTO);

            dibujar();

            if (interpolacion.t < 1) {
                rafId = requestAnimationFrame(frame);
            } else {
                rafId = null;
                callback();
            }
        }

        rafId = requestAnimationFrame(frame);
    }

    // --------------------------------------------------------
    // Dibujo
    // --------------------------------------------------------

    var ctx = canvas.getContext('2d');

    function dibujar() {
        L = canvas.width;   // releer por si el canvas fue redimensionado
        ctx.clearRect(0, 0, L, L);
        dibujarRejilla();
        if (estadoActual) {
            dibujarCajas();
            dibujarRobot();
        }
    }

    /**
     * Dibuja la rejilla 4x4 con etiquetas, estacion de carga y zona de entrega.
     */
    function dibujarRejilla() {
        var cell = L / 4;

        // Celdas de meta (zona de entrega)
        var celdasMeta = {};
        (metas || []).forEach(function(m) { celdasMeta[m.celda] = true; });

        // Celda de estacion de carga
        var celdaCarga = estadoInicial && estadoInicial.robot ? estadoInicial.robot.celda : 'c_4_4';

        for (var fila = 1; fila <= 4; fila++) {
            for (var col = 1; col <= 4; col++) {
                var nombre = 'c_' + fila + '_' + col;
                var x = (col - 1) * cell;
                var y = (fila - 1) * cell;

                // Fondo segun tipo de celda
                if (celdasMeta[nombre]) {
                    ctx.fillStyle = COLORES.zona_entrega;
                } else if (nombre === celdaCarga) {
                    ctx.fillStyle = COLORES.estacion_carga;
                } else {
                    ctx.fillStyle = COLORES.fondo_celda;
                }
                ctx.fillRect(x, y, cell, cell);

                // Borde
                ctx.strokeStyle = COLORES.borde_celda;
                ctx.lineWidth = 1;
                ctx.strokeRect(x, y, cell, cell);

                // Etiqueta de celda
                var tamanoFuente = Math.max(8, Math.floor(cell * 0.16));
                ctx.fillStyle = COLORES.etiqueta_celda;
                ctx.font = tamanoFuente + 'px monospace';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'top';
                ctx.fillText(nombre, x + cell / 2, y + 4);

                // Indicador textual de tipo especial
                if (nombre === celdaCarga) {
                    var tamF2 = Math.max(7, Math.floor(cell * 0.14));
                    ctx.fillStyle = COLORES.texto_carga;
                    ctx.font = 'bold ' + tamF2 + 'px sans-serif';
                    ctx.textBaseline = 'bottom';
                    ctx.fillText('CARGA', x + cell / 2, y + cell - 3);
                }
                if (celdasMeta[nombre]) {
                    var tamF3 = Math.max(7, Math.floor(cell * 0.14));
                    ctx.fillStyle = COLORES.texto_celda_meta;
                    ctx.font = 'bold ' + tamF3 + 'px sans-serif';
                    ctx.textBaseline = 'bottom';
                    ctx.fillText('ENTREGA', x + cell / 2, y + cell - 3);
                }
            }
        }
    }

    /**
     * Dibuja todas las cajas en sus posiciones actuales.
     * Las cajas cargadas se dibujan ligeramente desplazadas respecto al robot.
     */
    function dibujarCajas() {
        if (!estadoActual || !estadoActual.cajas) return;
        var cell = L / 4;
        var radio = cell * 0.22;

        // Posicion visual del robot (puede estar interpolando)
        var robotPx = obtenerPosRobot();

        estadoActual.cajas.forEach(function(caja, idx) {
            var colorCaja = COLORES.cajas[idx % COLORES.cajas.length];
            var px;

            if (caja.cargada) {
                // La caja sigue al robot con un pequeno desplazamiento
                var offset = radio * 1.4;
                var angulo = (idx * Math.PI * 2 / 3) - Math.PI / 2;
                px = {
                    x: robotPx.x + offset * Math.cos(angulo),
                    y: robotPx.y + offset * Math.sin(angulo)
                };
            } else {
                var cel = parsearCelda(caja.celda);
                if (!cel) return;
                px = celdaACentro(cel.fila, cel.col, L);
            }

            // Dibujar cuadrado de caja
            var lado = radio * 1.6;
            ctx.fillStyle = colorCaja.relleno;
            ctx.strokeStyle = colorCaja.borde;
            ctx.lineWidth = 2;
            ctx.fillRect(px.x - lado / 2, px.y - lado / 2, lado, lado);
            ctx.strokeRect(px.x - lado / 2, px.y - lado / 2, lado, lado);

            // Etiqueta de la caja
            var tamF = Math.max(8, Math.floor(cell * 0.18));
            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold ' + tamF + 'px sans-serif';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(caja.id, px.x, px.y);
        });
    }

    /**
     * Dibuja el robot en su posicion actual (con interpolacion si aplica).
     */
    function dibujarRobot() {
        if (!estadoActual || !estadoActual.robot) return;
        var cell = L / 4;
        var radio = cell * 0.28;
        var px = obtenerPosRobot();

        // Sombra suave
        ctx.shadowColor = 'rgba(0,0,0,0.18)';
        ctx.shadowBlur  = 6;

        // Circulo del robot
        ctx.beginPath();
        ctx.arc(px.x, px.y, radio, 0, Math.PI * 2);
        ctx.fillStyle = COLORES.robot_relleno;
        ctx.fill();
        ctx.strokeStyle = COLORES.robot_borde;
        ctx.lineWidth = 2.5;
        ctx.stroke();

        ctx.shadowBlur = 0;

        // Etiqueta "R"
        var tamF = Math.max(10, Math.floor(cell * 0.22));
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold ' + tamF + 'px sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('R', px.x, px.y);
    }

    /**
     * Retorna la posicion en pixeles del robot, teniendo en cuenta la interpolacion activa.
     */
    function obtenerPosRobot() {
        if (interpolacion && interpolacion.t !== undefined) {
            var t = suavizar(interpolacion.t);
            return {
                x: interpolacion.desde.x + (interpolacion.hasta.x - interpolacion.desde.x) * t,
                y: interpolacion.desde.y + (interpolacion.hasta.y - interpolacion.desde.y) * t
            };
        }
        if (!estadoActual || !estadoActual.robot) return { x: 0, y: 0 };
        var cel = parsearCelda(estadoActual.robot.celda);
        if (!cel) return { x: L / 2, y: L / 2 };
        return celdaACentro(cel.fila, cel.col, L);
    }

    /**
     * Funcion de suavizado easeInOut para la interpolacion.
     */
    function suavizar(t) {
        return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
    }

    // --------------------------------------------------------
    // Utilidades internas
    // --------------------------------------------------------

    function clonarEstado(estado) {
        return JSON.parse(JSON.stringify(estado));
    }

    function notificarPaso(indice) {
        if (typeof onPasoChange === 'function') onPasoChange(indice);
    }

    // --------------------------------------------------------
    // Resize: redibujar si el canvas cambia de tamano
    // --------------------------------------------------------

    function redimensionar(nuevoL) {
        canvas.width  = nuevoL;
        canvas.height = nuevoL;
        L = nuevoL;
        dibujar();
    }

    // --------------------------------------------------------
    // API publica
    // --------------------------------------------------------

    return {
        cargarPlan:       cargarPlan,
        reiniciar:        reiniciar,
        reproducir:       reproducir,
        pausar:           pausar,
        pasoASiguiente:   pasoASiguiente,
        redimensionar:    redimensionar,
        dibujar:          dibujar,
        /** Devuelve true si hay un plan cargado con al menos una accion */
        tienePlan: function() { return plan && plan.length > 0; },
        /** Devuelve true si la reproduccion automatica esta activa */
        estaReproduciendo: function() { return reproduciendo; },
        /** Devuelve el indice del paso actual (-1 = antes del inicio) */
        getPasoActual: function() { return pasoActual; },
        /** Devuelve la cantidad de pasos del plan cargado */
        getTotalPasos: function() { return plan ? plan.length : 0; },
    };
}
