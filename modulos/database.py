import sqlite3
import os
import sys

def recurso_relativo(ruta):
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)  # ubicación del .exe
    else:
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    return os.path.join(base, ruta)

DB_PATH = recurso_relativo(os.path.join("db", "stock.db"))

def conectar():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"No se encontró la base de datos en: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    return conn

def cerrar(conn):
    conn.close()
    