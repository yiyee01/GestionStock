from . import database as db
#Libreria para exportar como pdf
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from tkinter import Tk, filedialog
from datetime import datetime

#Funciones para producto
#Con los datos ingresados por el usuario se crea un nuevo producto 
def agregar_producto(nombre, descripcion, precio, cantidad, categoria):
    conn = db.conectar()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM categorias WHERE nombre = ?", (categoria,))
    resultado = cursor.fetchone()
    
    if resultado == None:
        print(f"❌ La categoría '{categoria}' no existe.")
        db.cerrar(conn)
        return
    activo = 1  
    id_categoria = resultado[0]
    cursor.execute("""
                   INSERT INTO productos (nombre, descripcion, precio, cantidad, categoria_id, activo) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                   (nombre, descripcion, precio, cantidad, id_categoria, activo))
    conn.commit()
    db.cerrar(conn)
    print("Producto agregado!")

#Se manda el id de un producto a eliminar
def desactivar_producto(id_producto):
    conn = db.conectar()
    cursor = conn.cursor()
    
    cursor.execute("UPDATE productos SET activo = 0 WHERE id = ?", (id_producto,))
    conn.commit()
    db.cerrar(conn)
    print("Producto eliminado!")

#Se manda el id del producto y un diccionario que contiene los datos a modificar
#el diccionario datos contiene los campos nombre, descripcion, precio, cantidad
def modificar_producto(id_producto, datos):
    conn = db.conectar()
    cursor = conn.cursor()
    campos = []
    valores = []
    if "nombre" in datos:
        campos.append("nombre = ?")
        valores.append(datos["nombre"])
        
    if "descripcion" in datos:
        campos.append("descripcion = ?")
        valores.append(datos["descripcion"])

    if "precio" in datos:
        campos.append("precio = ?")
        valores.append(datos["precio"])

    if "cantidad" in datos:
        campos.append("cantidad = ?")
        valores.append(datos["cantidad"])
    
    if "categoria" in datos:
        cursor.execute("""
                       SELECT id
                       FROM categorias
                       WHERE nombre = ?
                       """, (datos["categoria"],))
        id_cat = cursor.fetchone()
        if id_cat is None:
            db.cerrar(conn)
            raise ValueError(f"La categoría '{datos['categoria']}' no existe.")
        campos.append("categoria_id = ?")
        valores.append(id_cat[0])
        
    if not campos:
        db.cerrar(conn)
        raise ValueError("No se proporcionaron campos para modificar.")
    
    query = f"UPDATE productos SET {', '.join(campos)} WHERE id = ?"
    valores.append(id_producto)
    cursor.execute(query, valores)
    conn.commit()
    db.cerrar(conn)
    
def obtener_producto(id_prod):
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT p.nombre, p.descripcion, p.precio, p.cantidad, c.nombre
                   FROM productos p JOIN categorias c ON p.categoria_id = c.id
                   WHERE p.id = ? AND p.activo = 1
                   """, (id_prod,))
    resultado = cursor.fetchone()
    db.cerrar(conn)
    return resultado
    
def listar_productos_activos():
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.nombre, p.descripcion, p.cantidad, p.precio
        FROM productos p
        WHERE p.activo = 1
        ORDER BY p.nombre
    """)
    resultado = cursor.fetchall()
    db.cerrar(conn)
    return resultado

def listar_productos_por_categoria(nombre_categoria):
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.nombre, p.descripcion, p.cantidad, p.precio
        FROM productos p
        JOIN categorias c ON p.categoria_id = c.id
        WHERE p.activo = 1 AND c.nombre = ?
        ORDER BY p.nombre
    """, (nombre_categoria,))
    resultado = cursor.fetchall()
    db.cerrar(conn)
    return resultado

#Funcion que devuelve los productos con stock bajo
def stock_bajo():
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT p.nombre, p.descripcion, p.cantidad
                   FROM productos p
                   WHERE p.cantidad <= 10 AND p.activo = 1
                   ORDER BY p.cantidad ASC
                   """)
    productos = cursor.fetchall()
    db.cerrar(conn)
    return productos

#funcion para exportar como pdf una lista con los productos con stock bajo
def generar_pdf(archivo_salida = "stock_bajo.pdf"):
    productos = stock_bajo()
    fecha_str = datetime.now().strftime("%Y-%m-%d_%H-%M")
    nombre_defecto = f"stock_bajo_{fecha_str}.pdf"
    
    #crear ventana
    root = Tk()
    root.withdraw()
    
    # Diálogo para guardar archivo
    archivo_salida = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        initialfile=nombre_defecto,
        filetypes=[("PDF files", "*.pdf")],
        title="Guardar listado de productos con bajo stock"
    )
    if not archivo_salida:
        print("❌ Generación de PDF cancelada.")
        return
    
    doc = SimpleDocTemplate(archivo_salida, pagesize=A4)
    elementos = []
    estilos = getSampleStyleSheet()
    
    elementos.append(Paragraph("Productos con Bajo Stock", estilos["Title"]))
    elementos.append(Spacer(1, 12))

    if not productos:
        elementos.append(Paragraph("No hay productos con stock bajo.", estilos["Normal"]))
    else: 
        data = [["Nombre", "Descripción", "Cantidad"]]
        for p in productos:
            nombre, desc, cant = p
            data.append([nombre, desc, str(cant)])
        
        tabla = Table(data, colWidths=[100, 140, 60])
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.red),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (3, 1), (4, -1), "CENTER"),
        ]))
        elementos.append(tabla)
    doc.build(elementos)
    print(f"PDF generado con exito: {archivo_salida}")
