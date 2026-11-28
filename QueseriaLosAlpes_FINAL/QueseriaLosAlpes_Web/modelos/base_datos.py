import sqlite3
from contextlib import contextmanager

ESQUEMA = """
CREATE TABLE IF NOT EXISTS productos (
    id      INTEGER PRIMARY KEY,
    nombre  TEXT    NOT NULL UNIQUE,
    precio  REAL    NOT NULL CHECK (precio > 0),
    stock   REAL    NOT NULL CHECK (stock >= 0)
);

CREATE TABLE IF NOT EXISTS pedidos (
    numero      INTEGER PRIMARY KEY AUTOINCREMENT,  -- nunca se reutiliza
    fecha       TEXT    NOT NULL,
    cliente     TEXT    NOT NULL,
    canal       TEXT    NOT NULL,
    producto_id INTEGER NOT NULL REFERENCES productos(id),
    cantidad    REAL    NOT NULL CHECK (cantidad > 0),
    precio      REAL    NOT NULL,
    total       REAL    NOT NULL,
    estado      TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS historial (        -- auditoría: quién hizo qué y cuándo
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha   TEXT NOT NULL,
    usuario TEXT NOT NULL DEFAULT 'sistema',
    accion  TEXT NOT NULL,
    detalle TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS usuarios (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario    TEXT NOT NULL UNIQUE,
    clave_hash TEXT NOT NULL,                  -- nunca se guarda la contraseña real
    creado     TEXT NOT NULL
);
"""


class ErrorBaseDatos(Exception):
    """Problema al leer o escribir en la base de datos."""


@contextmanager
def abrir(ruta):
    try:
        conexion = sqlite3.connect(ruta)
    except sqlite3.Error as error:
        raise ErrorBaseDatos(f"No se pudo abrir la base de datos: {error}") from None
    conexion.row_factory = sqlite3.Row          # filas accesibles por nombre de columna
    conexion.execute("PRAGMA foreign_keys = ON")
    try:
        yield conexion
        conexion.commit()
    except sqlite3.Error as error:
        conexion.rollback()
        raise ErrorBaseDatos(f"Error en la base de datos: {error}") from None
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def crear_tablas(ruta, productos_iniciales):
    """Crea las tablas si no existen y carga el catálogo la primera vez."""
    with abrir(ruta) as con:
        con.executescript(ESQUEMA)
        # Si la base viene de la versión anterior , se agrega sin borrar nada
        columnas = [fila["name"] for fila in con.execute("PRAGMA table_info(historial)")]
        if "usuario" not in columnas:
            con.execute("ALTER TABLE historial ADD COLUMN usuario TEXT NOT NULL DEFAULT 'sistema'")
        for p in productos_iniciales:
            con.execute("INSERT OR IGNORE INTO productos (id, nombre, precio, stock) "
                        "VALUES (?, ?, ?, ?)", (p["id"], p["nombre"], p["precio"], p["stock"]))
