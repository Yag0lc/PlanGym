-- Esquema físico SQLite de PlanGym.
-- Para una base existente, use migrate_normalize_registros.py antes de ejecutar.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS rutinas (
    id INTEGER PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    activa BOOLEAN NOT NULL DEFAULT 0,
    id_usuario INTEGER NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
);

CREATE TABLE IF NOT EXISTS rutina_ejercicios (
    id INTEGER PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    dia_semana VARCHAR(20) NOT NULL DEFAULT 'lunes',
    id_rutina INTEGER NOT NULL,
    FOREIGN KEY (id_rutina) REFERENCES rutinas(id)
);

CREATE TABLE IF NOT EXISTS registros_ejercicios (
    id INTEGER PRIMARY KEY,
    fecha VARCHAR(10) NOT NULL,
    series INTEGER NOT NULL,
    repeticiones INTEGER NOT NULL,
    peso FLOAT NOT NULL DEFAULT 0,
    id_rutina_ejercicio INTEGER NOT NULL,
    FOREIGN KEY (id_rutina_ejercicio) REFERENCES rutina_ejercicios(id)
);

CREATE TABLE IF NOT EXISTS dias_completados (
    id INTEGER PRIMARY KEY,
    dia INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    anio INTEGER NOT NULL,
    id_usuario INTEGER NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
);

CREATE TABLE IF NOT EXISTS dias_descartados (
    id INTEGER PRIMARY KEY,
    dia INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    anio INTEGER NOT NULL,
    id_usuario INTEGER NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
);
