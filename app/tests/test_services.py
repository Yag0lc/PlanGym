import sys
import unittest
import sqlite3
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))

from services.calendario_service import validarFecha, validarMesAnio
from services.perfil_service import actualizarNombre, actualizarPassword
from services.rutina_service import limpiarEjercicios, guardarRegistroEjercicio
from client.wger import limpiar_descripcion, get_ejercicios_locales, get_ejercicio_local_id
from database.migrate_normalize_registros import migrate
from services.usuario_service import validarEmail


class CalendarioServiceTest(unittest.TestCase):
    def test_mes_y_anio_validos(self):
        self.assertTrue(validarMesAnio(5, 2026))

    def test_mes_invalido(self):
        self.assertFalse(validarMesAnio(13, 2026))

    def test_fecha_valida(self):
        self.assertTrue(validarFecha(29, 2, 2024))

    def test_fecha_invalida(self):
        self.assertFalse(validarFecha(31, 2, 2026))


class UsuarioServiceTest(unittest.TestCase):
    def test_valida_correo_basico(self):
        self.assertTrue(validarEmail("yago@example.com"))

    def test_rechaza_correo_sin_dominio(self):
        self.assertFalse(validarEmail("yago@"))


class RutinaServiceTest(unittest.TestCase):
    def test_normalizar_ejercicios_limpia_textos_vacios(self):
        ejercicios = limpiarEjercicios([" Sentadilla ", "", "Plancha"])
        self.assertEqual(ejercicios, [
            {"nombre": "Sentadilla", "dia_semana": "lunes"},
            {"nombre": "Plancha", "dia_semana": "lunes"}
        ])

    def test_normalizar_ejercicios_rechaza_no_lista(self):
        self.assertEqual(limpiarEjercicios("Sentadilla"), [])

    def test_normalizar_ejercicios_guarda_dia_semana(self):
        ejercicios = limpiarEjercicios([
            {"nombre": "Press banca", "dia_semana": "martes"},
            {"nombre": "Remo", "dia_semana": "dia raro"}
        ])
        self.assertEqual(ejercicios, [
            {"nombre": "Press banca", "dia_semana": "martes"},
            {"nombre": "Remo", "dia_semana": "lunes"}
        ])

    def test_normalizar_ejercicios_permite_repetir_ejercicio_en_dias_distintos(self):
        ejercicios = limpiarEjercicios([
            {"nombre": "Sentadilla", "dia_semana": "lunes"},
            {"nombre": "Sentadilla", "dia_semana": "jueves"}
        ])
        self.assertEqual(len(ejercicios), 2)

    def test_registro_rechaza_valores_fuera_de_rango(self):
        self.assertIsNone(guardarRegistroEjercicio(1, 2, "2026-09-15", 0, 10, 20))

    def test_registro_rechaza_fecha_invalida(self):
        self.assertIsNone(guardarRegistroEjercicio(1, 2, "15/09/2026", 3, 10, 20))


class PerfilServiceTest(unittest.TestCase):
    def test_actualizar_nombre_rechaza_texto_corto(self):
        self.assertFalse(actualizarNombre(1, "Ya"))

    def test_actualizar_nombre_rechaza_espacios(self):
        self.assertFalse(actualizarNombre(1, "   "))

    def test_actualizar_password_rechaza_texto_corto(self):
        self.assertFalse(actualizarPassword(1, "123"))

    def test_actualizar_password_rechaza_none(self):
        self.assertFalse(actualizarPassword(1, None))


class EjerciciosServiceTest(unittest.TestCase):
    def test_limpiar_descripcion_quita_html_basico(self):
        texto = limpiar_descripcion("<p>Hola</p><ol><li>Paso 1</li></ol>")
        self.assertEqual(texto, "Hola - Paso 1")

    def test_ejercicios_locales_filtra_categoria(self):
        ejercicios = get_ejercicios_locales(11)
        self.assertEqual(len(ejercicios), 1)
        self.assertEqual(ejercicios[0]["categoria"], "Pecho")

    def test_detalle_local_devuelve_musculos(self):
        ejercicio = get_ejercicio_local_id(10001)
        self.assertIn("Pecho", ejercicio["musculos"])


class DatabaseMigrationTest(unittest.TestCase):
    def test_migracion_normaliza_registros_y_preserva_datos(self):
        database_path = Path(__file__).resolve().parent / "_migration_fixture.db"
        backup_path = database_path.with_suffix(".db.bak")
        database_path.unlink(missing_ok=True)
        backup_path.unlink(missing_ok=True)
        try:
            connection = sqlite3.connect(database_path)
            connection.executescript("""
                CREATE TABLE rutina_ejercicios (id INTEGER PRIMARY KEY);
                CREATE TABLE registros_ejercicios (
                    id INTEGER PRIMARY KEY,
                    fecha VARCHAR(10) NOT NULL,
                    series INTEGER NOT NULL,
                    repeticiones INTEGER NOT NULL,
                    peso FLOAT NOT NULL,
                    id_usuario INTEGER NOT NULL,
                    id_rutina_ejercicio INTEGER NOT NULL,
                    FOREIGN KEY(id_rutina_ejercicio) REFERENCES rutina_ejercicios(id)
                );
                INSERT INTO rutina_ejercicios (id) VALUES (7);
                INSERT INTO registros_ejercicios VALUES (1, '2026-11-24', 3, 10, 42.5, 2, 7);
            """)
            connection.close()

            migrate(database_path)

            connection = sqlite3.connect(database_path)
            columns = {row[1] for row in connection.execute(
                "PRAGMA table_info(registros_ejercicios)"
            )}
            row = connection.execute(
                "SELECT id, fecha, series, repeticiones, peso, id_rutina_ejercicio "
                "FROM registros_ejercicios"
            ).fetchone()
            connection.close()

            self.assertNotIn("id_usuario", columns)
            self.assertEqual(row, (1, "2026-11-24", 3, 10, 42.5, 7))
            self.assertTrue(backup_path.exists())
        finally:
            database_path.unlink(missing_ok=True)
            backup_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
