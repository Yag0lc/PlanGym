// ===== CALENDARIO =====

const nombresMeses = [
    "Enero", "Febrero", "Marzo", "Abril",
    "Mayo", "Junio", "Julio", "Agosto",
    "Septiembre", "Octubre", "Noviembre", "Diciembre"
];

const nombresDias = [
    "domingo", "lunes", "martes", "miercoles", "jueves", "viernes", "sabado"
];

let diasCompletados = [];
let estadosDias = {};
let diaSeleccionado = null;
let ejerciciosPorIdPromise = null;

const hoy = new Date();
let mesActual = hoy.getMonth() + 1;
let anoActual = hoy.getFullYear();

function mostrarFechaActual() {
    const fecha = new Date();
    const diaSemana = nombresDias[fecha.getDay()];
    const dia = fecha.getDate();
    const mes = nombresMeses[fecha.getMonth()].toLowerCase();
    const ano = fecha.getFullYear();

    document.getElementById('fecha-actual').textContent =
        `${diaSemana}, ${dia} de ${mes} de ${ano}`;
}

async function cargarDiasCompletados() {
    const [respDias, respEstados] = await Promise.all([
        fetch(`/calendario/?mes=${mesActual}&anio=${anoActual}`),
        fetch(`/calendario/estado?mes=${mesActual}&anio=${anoActual}`)
    ]);
    diasCompletados = respDias.ok ? await respDias.json() : [];
    estadosDias = respEstados.ok ? await respEstados.json() : {};

    generarCalendario();
    await actualizarRacha();
}

async function marcarDiaCompletado() {
    if (!diaSeleccionado) return;

    const endpoint = estadosDias[diaSeleccionado] === 'completado'
        ? '/calendario/desmarcar'
        : '/calendario/marcar';

    await fetch(endpoint, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            dia: diaSeleccionado,
            mes: mesActual,
            anio: anoActual
        })
    });

    await cargarDiasCompletados();
}

async function cambiarMes(direccion) {
    mesActual += direccion;

    if (mesActual > 12) {
        mesActual = 1;
        anoActual++;
    }

    if (mesActual < 1) {
        mesActual = 12;
        anoActual--;
    }

    diaSeleccionado = null;
    mostrarDetalleVacio();

    await cargarDiasCompletados();
}

async function obtenerDiasCompletadosMes(mes, ano) {
    const resp = await fetch(`/calendario/?mes=${mes}&anio=${ano}`);

    if (!resp.ok) {
        return [];
    }

    return await resp.json();
}

async function actualizarRacha() {
    const rachaElemento = document.getElementById('racha-dias');
    if (!rachaElemento) return;

    let fecha = new Date();
    let racha = 0;
    const cacheMeses = {};

    for (let i = 0; i < 365; i++) {
        const mes = fecha.getMonth() + 1;
        const ano = fecha.getFullYear();
        const clave = `${mes}-${ano}`;

        if (!cacheMeses[clave]) {
            cacheMeses[clave] = await obtenerDiasCompletadosMes(mes, ano);
        }

        const dia = fecha.getDate();
        const completado = cacheMeses[clave].includes(dia);

        if (!completado && racha === 0 && i === 0) {
            fecha.setDate(fecha.getDate() - 1);
            continue;
        }

        if (!completado) {
            break;
        }

        racha++;
        fecha.setDate(fecha.getDate() - 1);
    }

    rachaElemento.textContent = racha;
}

function generarCalendario() {
    const grid = document.getElementById('calendar-grid');

    grid.innerHTML = '';

    document.getElementById('mes-anio').textContent =
        `${nombresMeses[mesActual - 1]} ${anoActual}`;

    const diasSemana = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do"];

    diasSemana.forEach(d => {
        const header = document.createElement('div');
        header.classList.add('day-header');
        header.textContent = d;
        grid.appendChild(header);
    });

    const primerDia = new Date(anoActual, mesActual - 1, 1).getDay();
    const offset = primerDia === 0 ? 6 : primerDia - 1;
    const diasEnMes = new Date(anoActual, mesActual, 0).getDate();

    for (let i = 0; i < offset; i++) {
        const empty = document.createElement('div');
        grid.appendChild(empty);
    }

    for (let i = 1; i <= diasEnMes; i++) {
        const day = document.createElement('div');

        day.classList.add('day');

        if (diasCompletados.includes(i)) {
            day.classList.add('completed');
        }

        if (estadosDias[i] === 'pendiente') {
            day.classList.add('pending');
        }

        if (i === diaSeleccionado) {
            day.classList.add('active');
        }

        day.textContent = i;
        day.onclick = () => seleccionarDia(i);

        grid.appendChild(day);
    }
}

async function seleccionarDia(dia) {
    diaSeleccionado = dia;
    generarCalendario();
    await cargarDetalleDia(dia);
}

function fechaSeleccionada(dia) {
    const mes = String(mesActual).padStart(2, '0');
    const diaTexto = String(dia).padStart(2, '0');
    return `${anoActual}-${mes}-${diaTexto}`;
}

async function cargarEjerciciosPorId() {
    if (!ejerciciosPorIdPromise) {
        ejerciciosPorIdPromise = fetch('/rutinas/')
            .then(resp => {
                if (!resp.ok) throw new Error('No se pudieron cargar las rutinas.');
                return resp.json();
            })
            .then(rutinas => {
                const porId = {};
                rutinas.forEach(rutina => {
                    rutina.ejercicios.forEach(ejercicio => {
                        porId[String(ejercicio.id)] = ejercicio.nombre;
                    });
                });
                return porId;
            })
            .catch(error => {
                ejerciciosPorIdPromise = null;
                throw error;
            });
    }
    return ejerciciosPorIdPromise;
}

async function cargarDetalleDia(dia) {
    const panel = document.getElementById('calendar-day-detail');
    if (!panel) return;

    const mesPeticion = mesActual;
    const anoPeticion = anoActual;
    const fecha = fechaSeleccionada(dia);
    const fechaBonita = new Date(anoActual, mesActual - 1, dia)
        .toLocaleDateString('es-ES', { day: 'numeric', month: 'long', year: 'numeric' });
    panel.replaceChildren();

    const titulo = document.createElement('h4');
    titulo.textContent = `Entrenamiento del ${fechaBonita}`;
    const estado = document.createElement('p');
    estado.textContent = 'Cargando registros...';
    panel.append(titulo, estado);

    try {
        const [registrosResp, ejerciciosPorId] = await Promise.all([
            fetch(`/rutinas/registros?fecha=${fecha}`),
            cargarEjerciciosPorId()
        ]);
        if (diaSeleccionado !== dia || mesActual !== mesPeticion || anoActual !== anoPeticion) return;
        if (!registrosResp.ok) throw new Error('No se pudieron cargar los registros.');
        const registros = await registrosResp.json();
        const ids = Object.keys(registros);

        panel.replaceChildren(titulo);
        if (ids.length === 0) {
            const vacio = document.createElement('p');
            vacio.textContent = 'No hay ejercicios guardados para este día.';
            panel.appendChild(vacio);
            return;
        }

        const lista = document.createElement('div');
        lista.className = 'calendar-record-list';
        ids.forEach(id => {
            const registro = registros[id];
            const item = document.createElement('article');
            item.className = 'calendar-record-item';

            const nombre = document.createElement('h5');
            nombre.textContent = ejerciciosPorId[id] || 'Ejercicio';
            const valores = document.createElement('p');
            valores.textContent = `${registro.series} series · ${registro.repeticiones} repeticiones · ${registro.peso} kg`;
            item.append(nombre, valores);
            lista.appendChild(item);
        });
        panel.appendChild(lista);
    } catch (error) {
        if (diaSeleccionado !== dia || mesActual !== mesPeticion || anoActual !== anoPeticion) return;
        console.error('No se pudo cargar el detalle del día.', error);
        const mensaje = document.createElement('p');
        mensaje.textContent = 'No se pudo cargar el entrenamiento de este día.';
        panel.replaceChildren(titulo, mensaje);
    }
}

function mostrarDetalleVacio() {
    const panel = document.getElementById('calendar-day-detail');
    if (!panel) return;
    const titulo = document.createElement('h4');
    titulo.textContent = 'Detalle del entrenamiento';
    const mensaje = document.createElement('p');
    mensaje.textContent = 'Selecciona un día para consultar lo que entrenaste.';
    panel.replaceChildren(titulo, mensaje);
}

mostrarFechaActual();
cargarDiasCompletados();
