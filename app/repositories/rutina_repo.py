from database.db import db
from models.rutina_db import Rutina
from models.ejercicio_db import RutinaEjercicio, RegistroEjercicio


def crearRutina(nombre, id_usuario, ejercicios):
    # Desactivar todas las rutinas del usuario antes de crear una nueva
    rutinas = Rutina.query.filter_by(id_usuario=id_usuario).all()
    for r in rutinas:
        r.activa = False

    rutina_nueva = Rutina(nombre=nombre, id_usuario=id_usuario, activa=False)
    db.session.add(rutina_nueva)
    db.session.flush()  # Para obtener el id antes del commit

    for ejercicio_datos in ejercicios:
        ejercicio = RutinaEjercicio(
            nombre=ejercicio_datos["nombre"],
            dia_semana=ejercicio_datos["dia_semana"],
            id_rutina=rutina_nueva.id
        )
        db.session.add(ejercicio)

    db.session.commit()
    return rutina_nueva


def obtenerRutinasPorUsuario(id_usuario):
    return Rutina.query.filter_by(id_usuario=id_usuario).all()


def obtenerRutinaPorId(id_rutina):
    return Rutina.query.filter_by(id=id_rutina).first()


def actualizarRutina(id_rutina, id_usuario, nombre, ejercicios):
    rutina = Rutina.query.filter_by(id=id_rutina, id_usuario=id_usuario).first()
    if not rutina:
        return None

    existentes = RutinaEjercicio.query.filter_by(id_rutina=rutina.id).order_by(
        RutinaEjercicio.id
    ).all()
    pendientes = list(existentes)
    actualizar = []
    crear = []

    # Conserva los IDs de los ejercicios que continúan en la rutina. Los
    # registros de entrenamiento apuntan a esos IDs mediante una clave foránea.
    for datos in ejercicios:
        existente = next(
            (ej for ej in pendientes if ej.nombre == datos["nombre"]), None
        )
        if existente:
            pendientes.remove(existente)
            actualizar.append((existente, datos["dia_semana"]))
        else:
            crear.append(datos)

    con_historial = [
        ej for ej in pendientes
        if RegistroEjercicio.query.filter_by(id_rutina_ejercicio=ej.id).first()
    ]
    if con_historial:
        nombres = ", ".join(ej.nombre for ej in con_historial)
        raise ValueError(
            f"No se pueden quitar {nombres}: tienen entrenamientos guardados."
        )

    rutina.nombre = nombre
    for ejercicio, dia_semana in actualizar:
        ejercicio.dia_semana = dia_semana
    for ejercicio in pendientes:
        db.session.delete(ejercicio)
    for datos in crear:
        db.session.add(RutinaEjercicio(
            nombre=datos["nombre"],
            dia_semana=datos["dia_semana"],
            id_rutina=rutina.id
        ))

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return rutina


def activarRutina(id_rutina, id_usuario):
    rutina_objetivo = Rutina.query.filter_by(id=id_rutina, id_usuario=id_usuario).first()
    if not rutina_objetivo:
        return False

    rutinas = Rutina.query.filter_by(id_usuario=id_usuario).all()
    for r in rutinas:
        r.activa = r.id == id_rutina
    db.session.commit()
    return True


def eliminarRutina(id_rutina, id_usuario):
    rutina = Rutina.query.filter_by(id=id_rutina, id_usuario=id_usuario).first()
    if rutina:
        db.session.delete(rutina)
        db.session.commit()
        return True
    return False


def guardarRegistro(id_usuario, id_rutina_ejercicio, fecha, series, repeticiones, peso):
    ejercicio = RutinaEjercicio.query.join(Rutina).filter(
        RutinaEjercicio.id == id_rutina_ejercicio,
        Rutina.id_usuario == id_usuario
    ).first()
    if not ejercicio:
        return None

    registro = RegistroEjercicio.query.filter_by(
        id_rutina_ejercicio=id_rutina_ejercicio,
        fecha=fecha
    ).first()
    if not registro:
        registro = RegistroEjercicio(
            id_rutina_ejercicio=id_rutina_ejercicio,
            fecha=fecha,
            series=series,
            repeticiones=repeticiones,
            peso=peso
        )
        db.session.add(registro)
    else:
        registro.series = series
        registro.repeticiones = repeticiones
        registro.peso = peso

    db.session.commit()
    return registro


def obtenerRegistrosPorFecha(id_usuario, fecha):
    registros = RegistroEjercicio.query.join(RutinaEjercicio).join(Rutina).filter(
        Rutina.id_usuario == id_usuario,
        RegistroEjercicio.fecha == fecha
    ).all()
    return {registro.id_rutina_ejercicio: registro for registro in registros}
