from flask import Blueprint, session, jsonify, request
from services.calendario_service import obtenerDias, marcarDia, desmarcarDia, obtenerEstados

calendario_bp = Blueprint('calendario_bp', __name__, url_prefix='/calendario')


@calendario_bp.route('/', methods=['GET'])
def listar():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    mes = request.args.get('mes', type=int)
    anio = request.args.get('anio', type=int)
    dias = obtenerDias(session['usuario_id'], mes, anio)
    if dias is None:
        return jsonify({'error': 'Fecha invalida'}), 400
    return jsonify(dias)


@calendario_bp.route('/estado', methods=['GET'])
def listar_estados():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    mes = request.args.get('mes', type=int)
    anio = request.args.get('anio', type=int)
    estados = obtenerEstados(session['usuario_id'], mes, anio)
    if estados is None:
        return jsonify({'error': 'Fecha invalida'}), 400
    return jsonify(estados)


@calendario_bp.route('/marcar', methods=['POST'])
def marcar():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({'error': 'El cuerpo debe ser un objeto JSON.'}), 400
    dia = datos.get('dia')
    mes = datos.get('mes')
    anio = datos.get('anio')
    resultado = marcarDia(session['usuario_id'], dia, mes, anio)
    if resultado is None:
        return jsonify({'error': 'Fecha invalida'}), 400
    return jsonify({'ok': True})


@calendario_bp.route('/desmarcar', methods=['POST'])
def desmarcar():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autenticado'}), 401

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({'error': 'El cuerpo debe ser un objeto JSON.'}), 400
    dia = datos.get('dia')
    mes = datos.get('mes')
    anio = datos.get('anio')
    resultado = desmarcarDia(session['usuario_id'], dia, mes, anio)
    if resultado is None:
        return jsonify({'error': 'Fecha invalida'}), 400
    return jsonify({'ok': True})
