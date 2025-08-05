from . import database as db
from .excepciones import ProductoSinStock
from datetime import datetime


#En productos vendidos se envia una lista de diccionarios que contienen el id del producto y la cantidad
def registrar_venta(medio_pago, productos_vendidos):
    conn = None
    id_venta = None
    try:
        conn = db.conectar()
        cursor = conn.cursor()
        
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        total = 0.0
        
        #Insercion inicial con valor 0
        cursor.execute(
                "INSERT INTO ventas (fecha, medio_pago, total) VALUES (?, ?, ?)",
                    (fecha, medio_pago, total))
        id_venta = cursor.lastrowid
        total_venta = 0.0
        
        for item in productos_vendidos:
            producto_id = item["producto_id"]
            cantidad = item["cantidad"]
            
            #Verificar si el producto existe y hay stock
            cursor.execute("SELECT nombre, precio, cantidad, descripcion FROM productos WHERE id = ?", (producto_id,))
            prod = cursor.fetchone()
            
            if prod is None:
                raise Exception(f"Producto con ID {producto_id} no existe.")
            
            nombre, precio_unitario, stock_actual, descripcion = prod
            
            if cantidad > stock_actual:
                raise ProductoSinStock(nombre, stock_actual, cantidad)
            
            subtotal = precio_unitario * cantidad
            total_venta += subtotal
            
            if descripcion:
                producto = f"{nombre} ({descripcion})"
            else:
                producto = nombre
                
            #Insertar en detalle_venta
            cursor.execute("""
                INSERT INTO detalle_venta (venta_id, producto_id, cantidad, subtotal, descripcion_producto)
                VALUES (?, ?, ?, ?, ?)
            """, (id_venta, producto_id, cantidad, subtotal, producto))
            
            #Actualizar el stock
            nuevo_stock = stock_actual - cantidad
            cursor.execute("UPDATE productos SET cantidad = ? WHERE id = ?", (nuevo_stock, producto_id))
            
        #Actualizar el total de venta
        cursor.execute("UPDATE ventas SET total = ? WHERE id = ?", (total_venta, id_venta))  
        conn.commit()   
            
    except ProductoSinStock as e:
        if conn:
            conn.rollback()
        raise e
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            db.cerrar(conn)
    return id_venta
        
#Me retorna una lista de diccionarios de las ventas para mostrarlas en la interfaz        
def mostrar_ventas(fecha_inicio, fecha_fin = None):
    conn = db.conectar()
    cursor = conn.cursor()
    try:
        #Convertir fechas al formato de la base de datos: 'YYYY-MM-DD HH:MM'
        if fecha_fin:
            cursor.execute("""
                SELECT id, fecha, medio_pago, total FROM ventas
                WHERE fecha BETWEEN ? AND ?
                ORDER BY fecha
            """, (fecha_inicio, fecha_fin))
        else: 
            cursor.execute("""
                SELECT id, fecha, medio_pago, total FROM ventas
                WHERE fecha LIKE ?
                ORDER BY fecha
            """, (f"{fecha_inicio}%",))
        
        resultados = cursor.fetchall()
        ventas = []
        for fila in resultados: 
            id_venta, fecha, medio_pago, total = fila
            detalle_productos = obtener_detalle(id_venta)
            ventas.append({
                "id": id_venta,
                "fecha": fecha,
                "medio_pago": medio_pago,
                "detalle": detalle_productos,
                "total": total
            })
        return ventas
    except Exception as e:
        print("❌ Hubo un error: ", e)
        return []
    finally:
        db.cerrar(conn)

#definicion del  obtener detalle de productos para obtener el detalle de todos los productos de una venta
def obtener_detalle(id_venta):
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT d.descripcion_producto, d.cantidad, d.subtotal, p.precio 
                   FROM detalle_venta d JOIN productos p ON d.producto_id = p.id
                   WHERE venta_id = ?
                   """, (id_venta,))
    detalles_producto = cursor.fetchall()
    
    db.cerrar(conn)
    
    detalles = []
    for descripcion, cantidad, subtotal, precio in detalles_producto:
        detalles.append({
            "descripcion": descripcion,
            "cantidad": cantidad,
            "subtotal": subtotal,
            "precio_uni": precio
        })
    return detalles

