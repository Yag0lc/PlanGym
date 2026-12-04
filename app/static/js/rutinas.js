

class LocalStorageRepository {
    constructor(key) {
        this.key = key;
    }

    load() {
        try {
            const raw = window.localStorage.getItem(this.key);
            const value = raw ? JSON.parse(raw) : [];
            return Array.isArray(value) ? value : [];
        } catch (error) {
            console.warn('No se pudo leer el borrador local de la rutina.', error);
            return [];
        }
    }

    save(value) {
        try {
            window.localStorage.setItem(this.key, JSON.stringify(value));
            return true;
        } catch (error) {
            console.warn('No se pudo guardar el borrador local de la rutina.', error);
            return false;
        }
    }
}

const borradorRutinaStorage = new LocalStorageRepository('plangym_ejercicios_rutina');
let rutinas = [];
let rutinaEditandoId = null;
const filtrosRutinas = { texto: '', estado: 'todas', orden: 'nombre-asc', pagina: 1, porPagina: 5 };
const diasSemana = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"];
let ejerciciosParaRutina = cargarEjerciciosParaRutina();

function crearClaveEjercicio() {
    return `ejercicio-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function cargarEjerciciosParaRutina() {
    return borradorRutinaStorage.load().map(normalizarEjercicioRutina).filter(ej => ej.nombre);
}

function guardarEjerciciosParaRutina() {
    borradorRutinaStorage.save(ejerciciosParaRutina);
}

function escaparHtml(valor) {
    return String(valor ?? '').replace(/[&<>"']/g, caracter => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[caracter]);
}

function inicializarFiltrosRutina() {
    const buscar = document.getElementById('rutinas-buscar');
    const estado = document.getElementById('rutinas-estado');
    const orden = document.getElementById('rutinas-orden');
    if (!buscar || !estado || !orden) return;

    buscar.addEventListener('input', () => {
        filtrosRutinas.texto = buscar.value.trim().toLocaleLowerCase('es');
        filtrosRutinas.pagina = 1;
        renderRutinas();
    });
    estado.addEventListener('change', () => {
        filtrosRutinas.estado = estado.value;
        filtrosRutinas.pagina = 1;
        renderRutinas();
    });
    orden.addEventListener('change', () => {
        filtrosRutinas.orden = orden.value;
        renderRutinas();
    });
}

function cambiarPaginaRutinas(delta) {
    filtrosRutinas.pagina = Math.max(1, filtrosRutinas.pagina + delta);
    renderRutinas();
}

function mostrarMensajeRutinas(texto, tipo = 'info') {
    const mensaje = document.getElementById('rutinas-mensaje');
    if (!mensaje) return;
    mensaje.textContent = texto;
    mensaje.dataset.tipo = tipo;
}

function normalizarEjercicioRutina(ejercicio) {
    if (typeof ejercicio === 'string') {
        return {
            nombre: ejercicio,
            dia_semana: 'lunes',
            clave: crearClaveEjercicio()
        };
    }

    return {
        id: ejercicio.id,
        nombre: ejercicio.nombre || '',
        dia_semana: diasSemana.includes(ejercicio.dia_semana) ? ejercicio.dia_semana : 'lunes',
        clave: ejercicio.clave || crearClaveEjercicio()
    };
}

function ejercicioEstaSeleccionado(nombre) {
    return ejerciciosParaRutina.some(ej => ej.nombre === nombre);
}

function cambiarEjercicioParaRutina(nombre) {
    if (ejercicioEstaSeleccionado(nombre)) {
        ejerciciosParaRutina = ejerciciosParaRutina.filter(ej => ej.nombre !== nombre);
    } else {
        ejerciciosParaRutina.push({
            nombre,
            dia_semana: 'lunes',
            clave: crearClaveEjercicio()
        });
    }

    guardarEjerciciosParaRutina();
    renderEjerciciosSelector();

    if (typeof cargarEjercicios === 'function') {
        cargarEjercicios();
    }
}

function cambiarDiaEjercicio(clave, dia) {
    ejerciciosParaRutina = ejerciciosParaRutina.map(ej => {
        if (ej.clave === clave) {
            return {
                nombre: ej.nombre,
                dia_semana: dia
            };
        }

        return ej;
    });

    guardarEjerciciosParaRutina();
}

function quitarEjercicioParaRutina(clave) {
    ejerciciosParaRutina = ejerciciosParaRutina.filter(ej => ej.clave !== clave);
    guardarEjerciciosParaRutina();
    renderEjerciciosSelector();
    if (typeof cargarEjercicios === 'function') cargarEjercicios();
}

function agregarOtroDia(nombre) {
    ejerciciosParaRutina.push({ nombre, dia_semana: 'lunes', clave: crearClaveEjercicio() });
    guardarEjerciciosParaRutina();
    renderEjerciciosSelector();
}

async function cargarRutinas() {
    mostrarMensajeRutinas('Cargando rutinas...');
    try {
        const resp = await fetch('/rutinas/');
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        rutinas = await resp.json();
        rutinas = rutinas.map(rutina => {
            rutina.ejercicios = rutina.ejercicios.map(normalizarEjercicioRutina);
            return rutina;
        });
        mostrarMensajeRutinas('');
        renderRutinas();
        actualizarEstadisticasInicio();
    } catch (error) {
        rutinas = [];
        renderRutinas();
        mostrarMensajeRutinas('No se pudieron cargar las rutinas. Comprueba la conexión e inténtalo de nuevo.', 'error');
    }
}

async function crearRutina() {
    const nombreInput = document.getElementById('nombre-rutina');
    const nombre = nombreInput.value.trim();

    if (nombre.length < 3) {
        mostrarMensajeRutinas('El nombre de la rutina debe tener al menos 3 caracteres.', 'error');
        return;
    }

    const ejerciciosSeleccionados = [...ejerciciosParaRutina];

    if (ejerciciosSeleccionados.length === 0) {
        mostrarMensajeRutinas('Selecciona al menos un ejercicio para crear la rutina.', 'error');
        return;
    }

    try {
        const resp = await fetch('/rutinas/crear', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nombre, ejercicios: ejerciciosSeleccionados })
        });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        nombreInput.value = '';
        ejerciciosParaRutina = [];
        guardarEjerciciosParaRutina();
        renderEjerciciosSelector();
        await cargarRutinas();
        mostrarMensajeRutinas('Rutina creada.', 'success');
    } catch (error) {
        mostrarMensajeRutinas('No se pudo crear la rutina. Revisa los datos e inténtalo de nuevo.', 'error');
    }
}

async function activarRutina(id) {
    try {
        const resp = await fetch(`/rutinas/activar/${id}`, { method: 'POST' });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        await cargarRutinas();
        mostrarMensajeRutinas('Rutina activada.', 'success');
    } catch (error) {
        mostrarMensajeRutinas('No se pudo activar la rutina.', 'error');
    }
}

async function eliminarRutina(id) {
    try {
        const resp = await fetch(`/rutinas/eliminar/${id}`, { method: 'POST' });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        await cargarRutinas();
        mostrarMensajeRutinas('Rutina eliminada.', 'success');
    } catch (error) {
        mostrarMensajeRutinas('No se pudo eliminar la rutina.', 'error');
    }
}

function editarRutina(id) {
    rutinaEditandoId = id;
    renderRutinas();
}

function cancelarEdicionRutina() {
    rutinaEditandoId = null;
    renderRutinas();
}

async function guardarRutina(id) {
    const nombreInput = document.getElementById(`editar-rutina-nombre-${id}`);
    const nombre = nombreInput.value.trim();
    const ejercicios = [
        ...document.querySelectorAll(`.editar-ejercicio-${id}.selected`)
    ].map(fila => {
        return {
            nombre: fila.dataset.nombre,
            dia_semana: fila.querySelector('select').value
        };
    });

    if (nombre.length < 3 || ejercicios.length === 0) {
        mostrarMensajeRutinas('Indica un nombre de al menos 3 caracteres y selecciona un ejercicio.', 'error');
        return;
    }

    try {
        const resp = await fetch(`/rutinas/actualizar/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nombre, ejercicios })
        });
        if (!resp.ok) {
            const resultado = await resp.json().catch(() => ({}));
            throw new Error(resultado.error || `HTTP ${resp.status}`);
        }
        rutinaEditandoId = null;
        await cargarRutinas();
        mostrarMensajeRutinas('Rutina actualizada.', 'success');
    } catch (error) {
        console.error('No se pudo actualizar la rutina.', error);
        mostrarMensajeRutinas(error.message || 'No se pudo actualizar la rutina.', 'error');
    }
}

function renderEditorRutina(rutina) {
    const opciones = [...rutina.ejercicios];
    ejerciciosParaRutina.forEach(ejercicio => {
        if (!opciones.some(ej => ej.nombre === ejercicio.nombre)) opciones.push(ejercicio);
    });

    const chips = opciones.map(ej => {
        const selected = rutina.ejercicios.includes(ej) ? 'selected' : '';
        const dia = ej.dia_semana;
        const opcionesDias = diasSemana.map(diaSemana => {
            const marcado = diaSemana === dia ? 'selected' : '';
            return `<option value="${diaSemana}" ${marcado}>${diaSemana}</option>`;
        }).join('');

        return `
            <div class="ejercicio-dia-row editar-ejercicio-${rutina.id} ${selected}" data-nombre="${escaparHtml(ej.nombre)}">
                <button class="secondary" onclick="this.parentElement.classList.toggle('selected')">${escaparHtml(ej.nombre)}</button>
                <select class="day-select">${opcionesDias}</select>
            </div>
        `;
    }).join('');

    return `
        <div class="rutina-editor">
            <input type="text" id="editar-rutina-nombre-${rutina.id}" value="${escaparHtml(rutina.nombre)}">
            <div class="chips">${chips}</div>
            <div class="actions">
                <button onclick="guardarRutina(${rutina.id})">Guardar</button>
                <button class="secondary" onclick="cancelarEdicionRutina()">Cancelar</button>
            </div>
        </div>
    `;
}

function renderRutinas() {
    const cont = document.getElementById('rutinas-container');
    cont.innerHTML = '';

    let visibles = rutinas.filter(rutina => {
        const coincideTexto = !filtrosRutinas.texto ||
            `${rutina.nombre} ${rutina.ejercicios.map(ej => ej.nombre).join(' ')}`
                .toLocaleLowerCase('es').includes(filtrosRutinas.texto);
        const coincideEstado = filtrosRutinas.estado === 'todas' ||
            (filtrosRutinas.estado === 'activas' && rutina.activa) ||
            (filtrosRutinas.estado === 'inactivas' && !rutina.activa);
        return coincideTexto && coincideEstado;
    });

    visibles.sort((a, b) => a.nombre.localeCompare(b.nombre, 'es', { sensitivity: 'base' }));
    if (filtrosRutinas.orden === 'nombre-desc') visibles.reverse();
    if (filtrosRutinas.orden === 'activa') visibles.sort((a, b) => Number(b.activa) - Number(a.activa));

    const totalPaginas = Math.max(1, Math.ceil(visibles.length / filtrosRutinas.porPagina));
    filtrosRutinas.pagina = Math.min(filtrosRutinas.pagina, totalPaginas);
    const inicio = (filtrosRutinas.pagina - 1) * filtrosRutinas.porPagina;
    const paginaRutinas = visibles.slice(inicio, inicio + filtrosRutinas.porPagina);
    const resumen = document.getElementById('rutinas-pagina');
    const anterior = document.getElementById('rutinas-anterior');
    const siguiente = document.getElementById('rutinas-siguiente');
    if (resumen) resumen.textContent = `${visibles.length ? inicio + 1 : 0}-${Math.min(inicio + filtrosRutinas.porPagina, visibles.length)} de ${visibles.length} · Página ${filtrosRutinas.pagina}/${totalPaginas}`;
    if (anterior) anterior.disabled = filtrosRutinas.pagina <= 1;
    if (siguiente) siguiente.disabled = filtrosRutinas.pagina >= totalPaginas;

    if (paginaRutinas.length === 0) {
        cont.innerHTML = '<p class="empty-state">No hay rutinas que coincidan con esos filtros.</p>';
        return;
    }

    paginaRutinas.forEach(rutina => {
        const div = document.createElement('div');
        const ejerciciosTexto = textoRutinaPorDias(rutina.ejercicios);

        div.classList.add('rutina-card');

        if (rutina.activa) {
            div.classList.add('active-rutina');
        }

        if (rutinaEditandoId === rutina.id) {
            div.innerHTML = renderEditorRutina(rutina);
        } else {
            div.innerHTML = `
            <div>
                <h4>
                    ${escaparHtml(rutina.nombre)}
                    ${rutina.activa ? '<span>ACTIVA</span>' : ''}
                </h4>

                ${ejerciciosTexto}
            </div>

            <div class="actions">
                ${
                    !rutina.activa
                        ? `<button onclick="activarRutina(${rutina.id})">Activar</button>`
                        : ''
                }

                <button class="secondary" onclick="editarRutina(${rutina.id})">
                    Editar
                </button>

                <button class="danger" onclick="eliminarRutina(${rutina.id})">
                    Eliminar
                </button>
            </div>
        `;
        }

        cont.appendChild(div);
    });
}

function textoRutinaPorDias(ejercicios) {
    let hayMas = false;
    const diasConEjercicios = diasSemana.map(dia => {
        const ejerciciosDia = ejercicios
            .filter(ej => ej.dia_semana === dia)
            .map(ej => ej.nombre);

        if (ejerciciosDia.length === 0) return '';

        if (ejerciciosDia.length > 3) {
            hayMas = true;
        }

        return `<p class="rutina-dia"><strong>${dia}:</strong> ${ejerciciosDia.slice(0, 3).map(escaparHtml).join(', ')}${ejerciciosDia.length > 3 ? '...' : ''}</p>`;
    }).filter(linea => linea);

    if (diasConEjercicios.length > 3) {
        hayMas = true;
    }

    const lineasVisibles = diasConEjercicios.slice(0, 3);
    if (hayMas) {
        lineasVisibles.push('<p class="rutina-dia">...</p>');
    }

    return `<div class="rutina-dias">${lineasVisibles.join('')}</div>`;
}

function obtenerDiaHoy() {
    const indice = new Date().getDay();
    const dias = ["domingo", "lunes", "martes", "miercoles", "jueves", "viernes", "sabado"];
    return dias[indice];
}

async function actualizarEstadisticasInicio() {
    const activa = rutinas.find(r => r.activa);

    document.getElementById('rutina-activa-nombre').textContent =
        activa ? activa.nombre : 'Ninguna';

    const totalRutinas = document.getElementById('total-rutinas');
    if (totalRutinas) {
        totalRutinas.textContent = rutinas.length;
    }

    const entrenoHoy = document.getElementById('entreno-hoy');
    const entrenoHoyLista = document.getElementById('entreno-hoy-lista');
    if (entrenoHoy) {
        if (!activa) {
            entrenoHoy.textContent = 'Sin rutina';
            if (entrenoHoyLista) {
                entrenoHoyLista.innerHTML = '<p class="loading-text">No tienes una rutina activa.</p>';
            }
        } else {
            const diaHoy = obtenerDiaHoy();
            const ejerciciosHoy = activa.ejercicios
                .filter(ej => ej.dia_semana === diaHoy);

            entrenoHoy.textContent = ejerciciosHoy.length > 0 ? `${ejerciciosHoy.length} ejercicios` : 'Descanso';

            if (entrenoHoyLista) {
                if (ejerciciosHoy.length === 0) {
                    entrenoHoyLista.innerHTML = '<p class="loading-text">Hoy toca descanso.</p>';
                } else {
                    const fechaHoy = obtenerFechaLocal();
                    const registros = await cargarRegistrosHoy(fechaHoy);
                    entrenoHoyLista.innerHTML = ejerciciosHoy.map((ejercicio, index) => {
                        const registro = registros[ejercicio.id] || { series: '', repeticiones: '', peso: '' };
                        return `
                            <div class="entreno-hoy-item" data-ejercicio-id="${ejercicio.id}">
                                <span>${index + 1}</span>
                                <div class="entreno-hoy-content">
                                    <p>${ejercicio.nombre}</p>
                                    <div class="registro-inputs">
                                        <label>Series<input type="number" min="1" max="50" value="${registro.series}"></label>
                                        <label>Repeticiones<input type="number" min="1" max="500" value="${registro.repeticiones}"></label>
                                        <label>Peso (kg)<input type="number" min="0" max="1000" step="0.5" value="${registro.peso}"></label>
                                    </div>
                                    <button class="guardar-registro-btn" onclick="guardarRegistroHoy(${ejercicio.id}, this)">Guardar</button>
                                </div>
                            </div>
                        `;
                    }).join('');
                }
            }
        }
    }

    const resp = await fetch(`/calendario/?mes=${mesActual}&anio=${anoActual}`);
    const dias = await resp.json();

    document.getElementById('total-dias').textContent = dias.length;
}

async function cargarRegistrosHoy(fecha) {
    const resp = await fetch(`/rutinas/registros?fecha=${fecha}`);
    return resp.ok ? await resp.json() : {};
}

async function guardarRegistroHoy(idEjercicio, boton) {
    const tarjeta = boton.closest('.entreno-hoy-item');
    const valores = tarjeta.querySelectorAll('input');
    const [series, repeticiones, peso] = [...valores].map(input => input.value);
    const fecha = obtenerFechaLocal();

    if (!series || !repeticiones || peso === '') {
        boton.textContent = 'Completa los datos';
        return;
    }

    boton.disabled = true;
    const resp = await fetch('/rutinas/registros', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            id_ejercicio: idEjercicio,
            fecha,
            series,
            repeticiones,
            peso
        })
    });
    boton.disabled = false;
    boton.textContent = resp.ok ? 'Guardado' : 'No se pudo guardar';
}

function obtenerFechaLocal() {
    const fecha = new Date();
    const mes = String(fecha.getMonth() + 1).padStart(2, '0');
    const dia = String(fecha.getDate()).padStart(2, '0');
    return `${fecha.getFullYear()}-${mes}-${dia}`;
}

async function completarEntrenamientoHoy() {
    const fecha = new Date();
    const resp = await fetch('/calendario/marcar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            dia: fecha.getDate(), mes: fecha.getMonth() + 1, anio: fecha.getFullYear()
        })
    });
    const boton = document.getElementById('completar-entrenamiento-btn');
    boton.textContent = resp.ok ? 'Entrenamiento completado' : 'No se pudo completar';
    if (resp.ok && typeof cargarDiasCompletados === 'function') await cargarDiasCompletados();
}

function renderEjerciciosSelector() {
    const cont = document.getElementById('ejercicios-selector');

    cont.innerHTML = '';

    if (ejerciciosParaRutina.length === 0) {
        cont.innerHTML = '<p class="loading-text">Selecciona ejercicios desde el catalogo.</p>';
        return;
    }

    ejerciciosParaRutina.forEach(ej => {
        const fila = document.createElement('div');
        const opcionesDias = diasSemana.map(dia => {
            const marcado = dia === ej.dia_semana ? 'selected' : '';
            return `<option value="${dia}" ${marcado}>${dia}</option>`;
        }).join('');

        fila.classList.add('ejercicio-dia-row', 'selected');
        fila.innerHTML = `
            <button class="secondary">${ej.nombre}</button>
            <select class="day-select">${opcionesDias}</select>
            <button class="secondary add-day-btn">Otro día</button>
        `;

        fila.querySelector('button').onclick = () => {
            quitarEjercicioParaRutina(ej.clave);
        };
        fila.querySelector('select').onchange = evento => {
            cambiarDiaEjercicio(ej.clave, evento.target.value);
        };
        fila.querySelector('.add-day-btn').onclick = () => agregarOtroDia(ej.nombre);

        cont.appendChild(fila);
    });
}

renderEjerciciosSelector();
cargarRutinas();
document.addEventListener('DOMContentLoaded', inicializarFiltrosRutina);
