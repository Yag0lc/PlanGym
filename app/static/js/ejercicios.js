

let categoriaActual = null;

async function cargarCategorias() {
    const cont = document.getElementById('filtros-categorias');

    if (!cont || cont.children.length > 1) return;

    try {
        const resp = await fetch('/ejercicios/categorias');
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);

        const cats = await resp.json();
        if (!Array.isArray(cats)) throw new Error('Respuesta de categorías inválida');

        cats.forEach(cat => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'filtro-btn';
            btn.textContent = cat.nombre;
            btn.onclick = () => filtrarEjercicios(cat.id, btn);
            cont.appendChild(btn);
        });
    } catch (error) {
        console.error('No se pudieron cargar las categorías de ejercicios.', error);
    }
}

async function filtrarEjercicios(categoriaId, btn) {
    categoriaActual = categoriaId;

    document
        .querySelectorAll('.filtro-btn')
        .forEach(b => b.classList.remove('active'));

    btn.classList.add('active');

    await cargarEjercicios();
}

async function cargarEjercicios() {
    const grid = document.getElementById('ejercicios-grid');
    if (!grid) return;

    const loading = document.createElement('p');
    loading.className = 'loading-text';
    loading.textContent = 'Cargando ejercicios...';
    grid.replaceChildren(loading);

    const url = categoriaActual
        ? `/ejercicios/?categoria=${categoriaActual}`
        : '/ejercicios/';

    try {
        const resp = await fetch(url);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);

        const lista = await resp.json();
        if (!Array.isArray(lista)) throw new Error('Respuesta de ejercicios inválida');
        grid.replaceChildren();

        if (lista.length === 0) {
            const empty = document.createElement('p');
            empty.className = 'loading-text';
            empty.textContent = 'No hay ejercicios en esta categoría.';
            grid.appendChild(empty);
            return;
        }

        lista.forEach(ej => {
            const nombre = String(ej.nombre || 'Ejercicio sin nombre');
            const descripcion = String(ej.descripcion || 'Sin descripción disponible.');
            const seleccionado = typeof window.ejercicioEstaSeleccionado === 'function'
                && window.ejercicioEstaSeleccionado(nombre);

            const card = document.createElement('article');
            card.className = seleccionado ? 'ej-card selected' : 'ej-card';

            const badge = document.createElement('span');
            badge.className = 'ej-badge';
            badge.textContent = String(ej.categoria || 'General');

            const title = document.createElement('h4');
            title.textContent = nombre;

            const description = document.createElement('p');
            description.textContent = descripcion.slice(0, 120);

            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'select-exercise-btn';
            button.textContent = seleccionado ? 'Quitar de rutina' : 'Añadir a rutina';
            button.addEventListener('click', event => {
                event.stopPropagation();
                if (typeof window.cambiarEjercicioParaRutina === 'function') {
                    window.cambiarEjercicioParaRutina(nombre);
                }
            });

            card.append(badge, title, description, button);
            card.addEventListener('click', () => abrirDetalle(ej.id));
            grid.appendChild(card);
        });
    } catch (error) {
        console.error('No se pudieron cargar los ejercicios.', error);
        const message = document.createElement('p');
        message.className = 'loading-text';
        message.textContent = 'No se pudieron cargar los ejercicios. Comprueba tu conexión e inténtalo de nuevo.';
        grid.replaceChildren(message);
    }
}

async function abrirDetalle(id) {
    const overlay = document.getElementById('modal-overlay');
    const content = document.getElementById('modal-content');

    overlay.classList.add('open');

    content.innerHTML = `
        <button class="modal-close" onclick="cerrarModal()">x</button>
        <p class="loading-text">Cargando...</p>
    `;

    try {
        const resp = await fetch(`/ejercicios/${id}`);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const ej = await resp.json();
        const seleccionado = typeof window.ejercicioEstaSeleccionado === 'function'
            && window.ejercicioEstaSeleccionado(ej.nombre);

        content.innerHTML = `
        <button class="modal-close" onclick="cerrarModal()">x</button>

        ${ej.imagen_url ? `<img src="${ej.imagen_url}" alt="${ej.nombre}">` : ''}

        <h2>${ej.nombre}</h2>

        <p class="modal-cat">${ej.categoria}</p>

        <p class="modal-desc">
            ${ej.descripcion || 'Sin descripcion disponible.'}
        </p>

        ${
            ej.musculos && ej.musculos.length
                ? `
                <div class="modal-musculos">
                    ${ej.musculos.map(m => `<span class="ej-badge">${m}</span>`).join('')}
                </div>
            `
                : ''
        }

        <button onclick='cambiarEjercicioParaRutina(${JSON.stringify(ej.nombre)}); cerrarModal();'>
            ${seleccionado ? 'Quitar de rutina' : 'Anadir a rutina'}
        </button>
        `;
    } catch (error) {
        console.error('No se pudo cargar el detalle del ejercicio.', error);
        content.innerHTML = '<button class="modal-close" onclick="cerrarModal()">x</button><p class="loading-text">No se pudo cargar el detalle del ejercicio.</p>';
    }
}

function cerrarModal(e) {
    const overlay = document.getElementById('modal-overlay');

    if (!e || e.target === overlay) {
        overlay.classList.remove('open');
    }
}
