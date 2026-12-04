"""Migrate legacy exercise logs to the normalized SQLite schema.

Run once from the PlanGym project root before starting the updated app:
    python app/database/migrate_normalize_registros.py
The migration creates a one-time .bak copy and preserves all log values.
"""

import shutil
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "plangym.db"


def migrate(database_path=DATABASE_PATH):
    if not database_path.exists():
        print(f"No se encontró la base de datos: {database_path}")
        return

    connection = sqlite3.connect(database_path)
    try:
        columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(registros_ejercicios)")
        }
        if not columns or "id_usuario" not in columns:
            print("No hace falta migrar registros_ejercicios.")
            return

        backup_path = database_path.with_suffix(database_path.suffix + ".bak")
        if not backup_path.exists():
            connection.commit()
            connection.close()
            shutil.copy2(database_path, backup_path)
            connection = sqlite3.connect(database_path)

        connection.execute("PRAGMA foreign_keys = OFF")
        connection.execute("BEGIN")
        connection.execute(
            "ALTER TABLE registros_ejercicios RENAME TO registros_ejercicios_legacy"
        )
        connection.execute(
            """CREATE TABLE registros_ejercicios (
                id INTEGER PRIMARY KEY,
                fecha VARCHAR(10) NOT NULL,
                series INTEGER NOT NULL,
                repeticiones INTEGER NOT NULL,
                peso FLOAT NOT NULL,
                id_rutina_ejercicio INTEGER NOT NULL,
                FOREIGN KEY(id_rutina_ejercicio)
                    REFERENCES rutina_ejercicios (id)
            )"""
        )
        connection.execute(
            """INSERT INTO registros_ejercicios
               (id, fecha, series, repeticiones, peso, id_rutina_ejercicio)
               SELECT id, fecha, series, repeticiones, peso, id_rutina_ejercicio
               FROM registros_ejercicios_legacy"""
        )
        connection.execute("DROP TABLE registros_ejercicios_legacy")
        connection.commit()
        connection.execute("PRAGMA foreign_keys = ON")
        violations = connection.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(f"Se encontraron claves foráneas inválidas: {violations}")
        print(f"Migración completada. Copia de seguridad: {backup_path}")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    migrate()
