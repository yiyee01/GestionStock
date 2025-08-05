from . import database as db
#Funciones para las categorias
def listar_categorias():
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM categorias ORDER BY nombre")
    resultados = cursor.fetchall()
    db.cerrar(conn)
    return resultados

def agregar_categoria(nombre):
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO categorias (nombre) VALUES (?)", (nombre,))
    conn.commit()
    db.cerrar(conn)

def modificar_categoria(id_categoria, nuevo_nombre):
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("UPDATE categorias SET nombre = ? WHERE id = ?", (nuevo_nombre, id_categoria))
    conn.commit()
    db.cerrar(conn)

def obtener_id_por_nombre(nombre):
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categorias WHERE nombre = ?", (nombre,))
    resultado = cursor.fetchone()
    db.cerrar(conn)
    if resultado:
        return resultado[0]
    else:
        raise ValueError(f"La categoría '{nombre}' no existe.")
