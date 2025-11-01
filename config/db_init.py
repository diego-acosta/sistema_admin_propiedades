"""Inicialización de la base de datos SQLite y seed inicial.

Permite ejecutarse como módulo: `python -m config.db_init`.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime

from config.settings import DB_PATH
from servicios.auth_service import hash_password


def _create_tables(conn: sqlite3.Connection) -> None:
    """Crea tablas si no existen e índices razonables."""
    cur = conn.cursor()

    # Tabla de usuarios
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password_hash TEXT NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )
        """
    )
    cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username ON users(username)")

    # Tabla de clientes
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            dni TEXT,
            cuit TEXT,
            telefono TEXT,
            mail TEXT,
            direccion TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )
        """
    )
    # Índices para búsqueda por DNI/CUIT si están presentes
    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_clientes_dni ON clientes(dni)"
    )
    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_clientes_cuit ON clientes(cuit)"
    )
    # Tablas de propiedades
    # Loteos
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS loteos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            ubicacion TEXT NOT NULL,
            estado TEXT NOT NULL,
            agua INTEGER NOT NULL,
            luz INTEGER NOT NULL,
            gas INTEGER NOT NULL,
            cloacas INTEGER NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS viviendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomenclatura TEXT NOT NULL UNIQUE,
            direccion TEXT NOT NULL,
            superficie REAL NOT NULL,
            estado TEXT NOT NULL,
            ambientes INTEGER NOT NULL,
            banos INTEGER NOT NULL,
            cochera INTEGER NOT NULL,
            antiguedad INTEGER NOT NULL,
            estadoFisico TEXT NOT NULL,
            tipoOperacion TEXT NOT NULL DEFAULT 'venta'
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS locales_comerciales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomenclatura TEXT NOT NULL UNIQUE,
            direccion TEXT NOT NULL,
            superficie REAL NOT NULL,
            estado TEXT NOT NULL,
            superficieCubierta REAL NOT NULL,
            rubro TEXT NOT NULL,
            tipoOperacion TEXT NOT NULL DEFAULT 'venta'
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS terrenos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomenclatura TEXT NOT NULL UNIQUE,
            direccion TEXT NOT NULL,
            superficie REAL NOT NULL,
            estado TEXT NOT NULL,
            numeroLote INTEGER NOT NULL,
            manzana TEXT NOT NULL,
            orientacion TEXT NOT NULL,
            precioBase REAL NOT NULL,
            loteo_id INTEGER,
            FOREIGN KEY(loteo_id) REFERENCES loteos(id)
        )
        """
    )
    conn.commit()


def _migrate_prop_tables(conn: sqlite3.Connection) -> None:
    """Asegura columna tipoOperacion en viviendas y locales."""
    cur = conn.cursor()
    # Viviendas
    cur.execute("PRAGMA table_info(viviendas)")
    cols_v = {row[1] for row in cur.fetchall()}
    if "tipoOperacion" not in cols_v:
        cur.execute("ALTER TABLE viviendas ADD COLUMN tipoOperacion TEXT NOT NULL DEFAULT 'venta'")
    # Locales
    cur.execute("PRAGMA table_info(locales_comerciales)")
    cols_l = {row[1] for row in cur.fetchall()}
    if "tipoOperacion" not in cols_l:
        cur.execute("ALTER TABLE locales_comerciales ADD COLUMN tipoOperacion TEXT NOT NULL DEFAULT 'venta'")
    conn.commit()


def _migrate_users_table(conn: sqlite3.Connection) -> None:
    """Asegura columnas extendidas (full_name, email, role) en users."""
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(users)")
    cols = {row[1] for row in cur.fetchall()}  # name in second position
    if "full_name" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN full_name TEXT")
    if "email" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN email TEXT")
    if "role" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")
    conn.commit()


def _migrate_terrenos_loteo(conn: sqlite3.Connection) -> None:
    """Asegura columna loteo_id en terrenos."""
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(terrenos)")
    cols = {row[1] for row in cur.fetchall()}
    if "loteo_id" not in cols:
        cur.execute("ALTER TABLE terrenos ADD COLUMN loteo_id INTEGER")
    conn.commit()


def _migrate_loteos_nombre(conn: sqlite3.Connection) -> None:
    """Asegura columna nombre en loteos."""
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(loteos)")
    cols = {row[1] for row in cur.fetchall()}
    if "nombre" not in cols:
        cur.execute("ALTER TABLE loteos ADD COLUMN nombre TEXT")
    conn.commit()

def _seed_admin(conn: sqlite3.Connection) -> None:
    """Inserta usuario admin si no existe."""
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", ("admin",))
    row = cur.fetchone()
    if row is None:
        now = datetime.utcnow().isoformat()
        pwd_hash = hash_password("admin123")
        cur.execute(
            (
                "INSERT INTO users (username, password_hash, is_active, created_at, full_name, email, role) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)"
            ),
            ("admin", pwd_hash, 1, now, "Administrador", "admin@example.com", "admin"),
        )
        conn.commit()


def init_db() -> None:
    """Inicializa la DB, crea tablas e inserta datos seed."""
    conn = sqlite3.connect(DB_PATH)
    try:
        _create_tables(conn)
        _migrate_users_table(conn)
        _migrate_prop_tables(conn)
        _migrate_terrenos_loteo(conn)
        _migrate_loteos_nombre(conn)
        _seed_admin(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
