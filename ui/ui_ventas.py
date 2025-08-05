import tkinter as tk
from tkinter import messagebox, Toplevel, Text, Scrollbar, END, RIGHT, Y, LEFT, BOTH, Frame
from datetime import datetime
from tkcalendar import DateEntry
from modulos.ventas import mostrar_ventas, registrar_venta
from modulos.productos import listar_productos_por_categoria
from modulos.categorias import listar_categorias
from ui.utilidades import crear_ventana_centrada, formatear_precio, modificar_ventana_existente
class VentanaVentas:
    def __init__(self, master):
        self.master = master
    
    #Metodo que permite registrar una venta
    #Los metodos de pago son Mercado Pago o Efectivo ningun otro mas
    #El metodo de ventas.py recibe el metodo de pago y una lista de diccionarios con el id del producto y la cantidad
    def ventana_registro_venta(self):
        ventana = modificar_ventana_existente(self.master, "Registrar Venta", ancho=800, alto=600)
        
        contenedor_principal = tk.Frame(ventana)
        contenedor_principal.pack(expand=True, pady=10)
        
        #metodo de pago
        tk.Label(contenedor_principal, text="Método de pago:",
         font=("Arial", 12, "bold")).pack(pady=(10, 2))
        metodo_pago = tk.StringVar(value="--Seleccione--")
        opciones = ["Mercado Pago", "Efectivo"]
        tk.OptionMenu(contenedor_principal, metodo_pago, *opciones).pack(pady=(0, 10))
        
        # Filtro por categoría
        filtro_frame = tk.Frame(contenedor_principal)
        filtro_frame.pack(pady=5)
        
        tk.Label(filtro_frame, text="Filtrar por categoría:").pack(side=tk.LEFT, padx=5)
        categoria_var = tk.StringVar()
        categorias = ["Todas"] + [c[0] for c in listar_categorias()]
        categoria_var.set("Todas")
        tk.OptionMenu(filtro_frame, categoria_var, *categorias).pack(side=tk.LEFT)
        
        # Lista de productos
        contenedor_scroll = tk.Frame(ventana)
        contenedor_scroll.pack(pady=10, fill="both", expand=True)

        canvas = tk.Canvas(contenedor_scroll)
        scrollbar = tk.Scrollbar(contenedor_scroll, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        frame_productos = tk.Frame(canvas)
        canvas_window = canvas.create_window((0, 0), window=frame_productos, anchor="n", tags="frame")

        for col in range(6):
            frame_productos.columnconfigure(col, weight=1)
            
        def ajustar_scroll(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def actualizar_ancho_canvas(event):
            canvas.itemconfig("frame", width=event.width)
            
        frame_productos.bind("<Configure>", ajustar_scroll)
        canvas.bind("<Configure>", actualizar_ancho_canvas)
        productos_disponibles = []
        
        def cargar_productos():
            for widget in frame_productos.winfo_children():
                widget.destroy()
            productos_disponibles.clear()
            
            seleccionados = []
            if categoria_var.get() == "Todas":
                for cat in categorias[1:]:
                    seleccionados += listar_productos_por_categoria(cat)
            else:
                seleccionados = listar_productos_por_categoria(categoria_var.get())

            if not seleccionados:
                tk.Label(frame_productos, text="No hay productos disponibles en esta categoría.").grid(row=0, column=0, columnspan=3, pady=10)
                return

            # --- Encabezado ---           
            tk.Label(frame_productos, text="Producto", font=("Arial", 10, "bold")).grid(row=0, column=1, padx=5, sticky="ew")
            tk.Label(frame_productos, text="Cantidad vendida", font=("Arial", 10, "bold")).grid(row=0, column=3, padx=10, sticky="ew")
            tk.Label(frame_productos, text="Marcar como vendido", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=5, sticky="ew")
            
            #Fila por producto
            for i, prod in enumerate(seleccionados, start=1):
                seleccionado = tk.BooleanVar()
                entry_cant = tk.Entry(frame_productos, width=10, state='disabled')
                
                def crear_callback(var, entry):
                    return lambda: entry.config(state='normal') if var.get() else (entry.delete(0, 'end'), entry.config(state='disabled'))

                tk.Checkbutton(frame_productos, variable=seleccionado, command=crear_callback(seleccionado, entry_cant)).grid(row=i, column=2, padx=5, sticky="ew")
                
                info = f"{prod[1]} - {prod[2]} - {formatear_precio(prod[4])} - Stock: {prod[3]}"
                tk.Label(frame_productos, text=info, anchor="center", justify="center").grid(row=i, column=1, padx=5, sticky="ew")
                
                entry_cant.grid(row=i, column=3, padx=10, sticky="ew")
                
                productos_disponibles.append((prod, seleccionado, entry_cant))

        cargar_productos()
        
        def actualizar_categoria(*args):
            cargar_productos()

        categoria_var.trace_add("write", lambda *_: actualizar_categoria())
        
        #Funcion de confirmacion de venta
        def mostrar_confirmacion(datos_venta):
            ventana_conf = crear_ventana_centrada(ventana, "Confirmar Venta", ancho=600, alto=500)
            
            texto = tk.Text(ventana_conf, width=60, height=20)
            texto.pack(padx=10, pady=10)
            
            total_venta = 0
            texto.insert(tk.END, f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            texto.insert(tk.END, "Detalle de productos:\n")
            for item in datos_venta:
                descripcion = item['descripcion'] if 'descripcion' in item else 'Producto'
                cantidad = item['cantidad']
                precio_uni = item['precio_uni'] if 'precio_uni' in item else 0
                subtotal = cantidad * precio_uni
                total_venta += subtotal
                texto.insert(tk.END, f" - {descripcion}\n")
                texto.insert(tk.END, f"   Cantidad: {cantidad}\n")
                texto.insert(tk.END, f"   Subtotal: {formatear_precio(subtotal)} (1x{formatear_precio(precio_uni)})\n")
                texto.insert(tk.END, "-----------------------------\n")
            texto.insert(tk.END, f"Total a pagar: {formatear_precio(total_venta)}\n")
            texto.config(state=tk.DISABLED)
            
            def confirmar():
                try:
                    productos = [{'producto_id': d['producto_id'], 'cantidad': d['cantidad']} for d in datos_venta]
                    
                    if not productos:
                        messagebox.showwarning("Advertencia", "No hay productos seleccionados para la venta.")
                        return
                    
                    medio = metodo_pago.get().strip()
                    if not medio or medio not in opciones:
                        messagebox.showwarning("Advertencia", "Debe seleccionar un método de pago valido.")
                        return
                    
                    id_venta = registrar_venta(medio, productos)
                    
                    if id_venta is None:
                        messagebox.showerror("Error", "No se pudo registrar la venta.")
                        return
                    #Aca se genera el recibo de pago
                    #generar_recibo(id_venta)
                    messagebox.showinfo("Éxito", "Venta registrada correctamente.")
                    ventana_conf.destroy()
                    ventana.destroy()
                except ProductoSinStock as e:
                    messagebox.showerror("Error", f"No hay suficiente stock para completar la venta:\n{e}")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo registrar la venta:\n{e}")
            
            def cancelar():
                ventana_conf.destroy()
            
            botones = tk.Frame(ventana_conf)
            botones.pack(pady=10)
            tk.Button(botones, text="Confirmar", command=confirmar).pack(side=tk.LEFT, padx=5)
            tk.Button(botones, text="Cancelar", command=cancelar).pack(side=tk.LEFT, padx=5)
        
        btn_registrar = tk.Button(ventana, text="Registrar venta",
                          font=("Arial", 12, "bold"),
                          bg="#27ae60", fg="white", activebackground="#2ecc71",
                          relief="raised", bd=3)
        btn_registrar.pack(pady=10)
        
        # Función de registrar
        def registrar():
            if metodo_pago.get() not in opciones:
                messagebox.showerror("Error", "Seleccione un método de pago válido.")
                return
            
            datos = []
            errores = []
            
            for prod, seleccionado, entrada in productos_disponibles:
                if seleccionado.get():
                    try:
                        cantidad = int(entrada.get())
                        if cantidad <= 0:
                            errores.append(f"La cantidad para '{prod[1]}' debe ser mayor que cero.")
                        elif cantidad > prod[3]:
                            errores.append(f"No hay suficiente stock de '{prod[1]}'. Disponible: {prod[3]}, ingresado: {cantidad}.")
                        else:
                            datos.append({
                                "producto_id": prod[0], 
                                "cantidad": cantidad,
                                "descripcion": prod[1],
                                "precio_uni": prod[4]
                            })
                    except ValueError:
                        errores.append(f"La cantidad ingresada para '{prod[1]}' no es válida.")

            if errores:
                messagebox.showerror("Errores en los datos", "\n".join(errores))
                return
            
            if not datos:
                messagebox.showwarning("Advertencia", "Debe ingresar al menos un producto con cantidad válida.")
                return
            
            # Desactiva botón para evitar doble clic
            btn_registrar.config(state=tk.DISABLED)
            mostrar_confirmacion(datos)
            btn_registrar.config(state=tk.NORMAL)

        btn_registrar.config(command=registrar)
        
    #Metodo que permite mostrar el registro de ventas realizadas
    def ventana_registro(self):
        ventana = crear_ventana_centrada(self.master, "Registro de Ventas", ancho=800, alto=600)
        
        hoy = datetime.now().date()
        
        # Calendario de fecha inicio
        tk.Label(ventana, text="Fecha de inicio:").pack()
        calendario_inicio = DateEntry(ventana, date_pattern="yyyy-mm-dd", maxdate=hoy)
        calendario_inicio.pack()
        
        # Calendario de fecha fin
        tk.Label(ventana, text="Fecha de fin:").pack()
        calendario_fin = DateEntry(ventana, date_pattern="yyyy-mm-dd", maxdate=hoy)
        calendario_fin.pack()
        
        # Caja de resultados
        frame_resultado = Frame(ventana)
        frame_resultado.pack(fill=BOTH, expand=True, pady=10)

        caja_resultado = Text(frame_resultado, width=80, height=25)
        scrollbar = Scrollbar(frame_resultado, command=caja_resultado.yview)
        caja_resultado.configure(yscrollcommand=scrollbar.set)
        
        caja_resultado.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        def mostrar_resultado_formateado(lista_ventas):
            caja_resultado.delete("1.0", END)  # Limpiar
            total_mp = 0
            total_efectivo = 0
            
            if not lista_ventas:
                caja_resultado.insert(END, "No hay ventas registradas en el período seleccionado.\n")
                return

            for venta in lista_ventas:
                try:
                    caja_resultado.insert(END, f"Venta {venta['fecha']}\n")
                    caja_resultado.insert(END, "Detalle de productos:\n")
                    for p in venta['detalle']:
                        subtotal = formatear_precio(p['subtotal'])
                        precio_uni = formatear_precio(p['precio_uni'])
                        caja_resultado.insert(END, f"  Descripción: {p['descripcion']}\n")
                        caja_resultado.insert(END, f"  Cantidad: {p['cantidad']}\n")
                        caja_resultado.insert(END, f"  Subtotal: {subtotal} (1x{precio_uni})\n")
                        caja_resultado.insert(END, "  -------------------------------------------\n")

                    caja_resultado.insert(END, f"Medio de pago: {venta['medio_pago']}\n")
                    caja_resultado.insert(END, f"Total de la venta: {formatear_precio(venta['total'])}\n")
                    caja_resultado.insert(END, "================================================================================\n")

                    if venta['medio_pago'] == "Mercado Pago":
                        total_mp += venta['total']
                    else:
                        total_efectivo += venta['total']
                except Exception as e:
                    caja_resultado.insert(END, f"Hubo un error al procesar la venta de {venta['fecha']}: {e}\n")
                    continue
            caja_resultado.insert(END, f"\n---------------Resumen---------------\n")        
            caja_resultado.insert(END, f"Total Mercado Pago: {formatear_precio(total_mp)}\n")
            caja_resultado.insert(END, f"Total Efectivo: {formatear_precio(total_efectivo)}\n")
            caja_resultado.insert(END, f"Total General: {formatear_precio(total_efectivo+total_mp)}\n")
        
        def ver_rango():
            try:
                inicio = calendario_inicio.get_date()
                fin = calendario_fin.get_date()

                if not inicio or not fin:
                    messagebox.showerror("Error", "Debe seleccionar ambas fechas.")
                    return
                
                if inicio > fin:
                    messagebox.showerror("Error", "La fecha de inicio no puede ser mayor que la de fin.")
                    return

                fecha_inicio = inicio.strftime("%Y-%m-%d")
                fecha_fin = fin.strftime("%Y-%m-%d")
                lista = mostrar_ventas(fecha_inicio, fecha_fin)
                mostrar_resultado_formateado(lista)
            except Exception as e:
                messagebox.showerror("Error Inesperado", f"Hubo un error al mostrar las ventas: {e}")
            
        def ver_hoy():
            try:
                fecha = hoy.strftime("%Y-%m-%d")
                lista = mostrar_ventas(fecha)
                mostrar_resultado_formateado(lista)
            except Exception as e:
                messagebox.showerror("Error Inesperado", f"Hubo un error al mostrar las ventas de hoy: {e}")

        # Botones
        tk.Button(ventana, text="Ver ventas en rango", command=ver_rango).pack(pady=5)
        tk.Button(ventana, text="Ver ventas de hoy", command=ver_hoy).pack(pady=5)
        