from flask import Blueprint, request, session, jsonify
from services.rutina_service import (
    crearRutina,
    obtenerRutinas,
    actualizarRutina,
    activarRutina,
    eliminarRutina,
    guardarRegistroEjercicio,
    obtenerRegistrosEjercicio,
)

rutinas_bp = Blueprint('rutinas_bp', __name__, url_prefix='/rutinas')


def textoDesdeJson(datos, clave):
    valor = datos.get(clave, '')
    return valor.strip() if isinstance(valor, str) else ''


def rutinaAJson(rutina):
    return {
        'id': rutina.id,
        'nombre': rutina.nombre,
        'activa': rutina.activa,
        'ejercicios': [
            {
                'id': e.id,
                'nombre': e.nombre,
                'dia_semana': e.dia_semana
            }
            for e in rutina.ejercicios
        ]
    }


@rutinas_bp.route('/', methods=['GET'])
def listar():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    rutinas = obtenerRutinas(session['usuario_id'])
    resultado = []
    for r in rutinas:
        resultado.append(rutinaAJson(r))
    return jsonify(resultado)


@rutinas_bp.route('/crear', methods=['POST'])
def crear():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({'error': 'El cuerpo debe ser un objeto JSON.'}), 400
    nombre = textoDesdeJson(datos, 'nombre')
    ejercicios = datos.get('ejercicios', [])

    rutina = crearRutina(nombre, session['usuario_id'], ejercicios)

    if rutina is None:
        return jsonify({'error': 'Datos inválidos'}), 400

    return jsonify(rutinaAJson(rutina)), 201


@rutinas_bp.route('/actualizar/<int:id_rutina>', methods=['PUT'])
def actualizar(id_rutina):
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({'error': 'El cuerpo debe ser un objeto JSON.'}), 400
    nombre = textoDesdeJson(datos, 'nombre')
    ejercicios = datos.get('ejercicios', [])

    try:
        rutina = actualizarRutina(id_rutina, session['usuario_id'], nombre, ejercicios)
    except ValueError as error:
        return jsonify({'error': str(error)}), 409

    if rutina is None:
        return jsonify({'error': 'Rutina no encontrada o datos invalidos'}), 400

    return jsonify(rutinaAJson(rutina))


@rutinas_bp.route('/activar/<int:id_rutina>', methods=['POST'])
def activar(id_rutina):
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    resultado = activarRutina(id_rutina, session['usuario_id'])
    if resultado:
        return jsonify({'ok': True})
    return jsonify({'error': 'Rutina no encontrada'}), 404


@rutinas_bp.route('/eliminar/<int:id_rutina>', methods=['POST'])
def eliminar(id_rutina):
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    resultado = eliminarRutina(id_rutina, session['usuario_id'])
    if resultado:
        return jsonify({'ok': True})
    return jsonify({'error': 'Rutina no encontrada'}), 404


@rutinas_bp.route('/registros', methods=['GET'])
def listar_registros():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    fecha = request.args.get('fecha')
    registros = obtenerRegistrosEjercicio(session['usuario_id'], fecha)
    if registros is None:
        return jsonify({'error': 'Fecha invalida'}), 400
    return jsonify({str(id_ejercicio): {
        'series': registro.series,
        'repeticiones': registro.repeticiones,
        'peso': registro.peso
    } for id_ejercicio, registro in registros.items()})


@rutinas_bp.route('/registros', methods=['POST'])
def guardar_registro():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({'error': 'El cuerpo debe ser un objeto JSON.'}), 400
    registro = guardarRegistroEjercicio(
        session['usuario_id'], datos.get('id_ejercicio'), datos.get('fecha'),
        datos.get('series'), datos.get('repeticiones'), datos.get('peso')
    )
    if registro is None:
        return jsonify({'error': 'Datos invalidos'}), 400
    return jsonify({'ok': True})
