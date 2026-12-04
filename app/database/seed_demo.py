"""Create a small demo account and workout using a password from the environment."""

import os
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))

from main import app
from database.db import db
from models.usuario_db import Usuario
from models.rutina_db import Rutina
from models.ejercicio_db import RutinaEjercicio
from werkzeug.security import generate_password_hash


def seed_demo():
    password = os.environ.get("PLANGYM_DEMO_PASSWORD")
    if not password or len(password) < 8:
        raise SystemExit("Define PLANGYM_DEMO_PASSWORD con al menos 8 caracteres.")

    with app.app_context():
        usuario = Usuario.query.filter_by(email="demo@plangym.local").first()
        if usuario is None:
            usuario = Usuario(
                nombre="Usuario demostración",
                email="demo@plangym.local",
                password=generate_password_hash(password),
            )
            db.session.add(usuario)
            db.session.flush()

        rutina = Rutina.query.filter_by(
            nombre="Rutina de demostración", id_usuario=usuario.id
        ).first()
        if rutina is None:
            rutina = Rutina(
                nombre="Rutina de demostración", activa=True, id_usuario=usuario.id
            )
            db.session.add(rutina)
            db.session.flush()
            db.session.add_all([
                RutinaEjercicio(nombre="Sentadilla", dia_semana="lunes", id_rutina=rutina.id),
                RutinaEjercicio(nombre="Press banca", dia_semana="lunes", id_rutina=rutina.id),
            ])
            db.session.commit()
        else:
            db.session.rollback()
        print("Datos de demostración listos para demo@plangym.local.")


if __name__ == "__main__":
    seed_demo()
