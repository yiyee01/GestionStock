import tkinter as tk
from tkinter import messagebox
import tkinter.ttk as ttk

import modulos.productos as productos
import modulos.categorias as categorias
from ui.utilidades import crear_ventana_centrada, formatear_precio, normalizar_precio

class VentanaProductos:
    def __init__(self, root):
        self.root = root
    
    def ventana_exportar(self):
        ventana = crear_ventana_centrada(self.root, "Productos con stock bajo")

        contenedor = tk.Frame(ventana)
        contenedor.pack(expand=True, fill="both")

        # Título
        tk.Label(contenedor, text="Productos con stock bajo", font=("Arial", 14)).pack(pady=10, anchor="center")

        # Lista
        lista = tk.Listbox(contenedor, width=60, height=10)
        lista.pack(pady=10, anchor="center")

        self.actualizar_lista_stock_bajo(lista)

        # Botones
        boton_pdf = tk.Button(contenedor, text="Exportar como PDF", command=productos.generar_pdf)
        boton_pdf.pack(pady=5, anchor="center")

        boton_cerrar = tk.Button(contenedor, text="Cerrar", command=ventana.destroy)
        boton_cerrar.pack(pady=5, anchor="center")
    
    def actualizar_lista_stock_bajo(self, lista_widget):
        lista_widget.delete(0, tk.END)
        try:
            productos_bajo_stock = productos.stock_bajo()
            if not productos_bajo_stock:
                lista_widget.insert(tk.END, "No hay productos con stock bajo.")
            else:
                for nombre, descripcion, cantidad in productos_bajo_stock:
                    lista_widget.insert(tk.END, f"{nombre} - {descripcion} - Stock: {cantidad}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo obtener la lista: {e}")
        
    def ventana_agregar(self):       
        ventana = crear_ventana_centrada(self.root, "Agregar Producto", 600, 500)
        ventana.grab_set()
        frame = tk.Frame(ventana, padx=20, pady=20)
        frame.pack(expand=True)
        
        tk.Label(frame, text="Complete estos campos para agregar el nuevo producto",
            font=("Arial", 14, "italic")).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        tk.Label(frame, text="Nombre", font=("Arial", 12)).grid(row=1, column=0, sticky="e", pady=8)
        tk.Label(frame, text="Descripción", font=("Arial", 12)).grid(row=2, column=0, sticky="e", pady=8)
        tk.Label(frame, text="Precio", font=("Arial", 12)).grid(row=3, column=0, sticky="e", pady=8)
        tk.Label(frame, text="Cantidad", font=("Arial", 12)).grid(row=5, column=0, sticky="e", pady=8)
        tk.Label(frame, text="Categoría", font=("Arial", 12)).grid(row=6, column=0, sticky="e", pady=8)

        nombre = tk.Entry(frame, font=("Arial", 12))
        descripcion = tk.Entry(frame, font=("Arial", 12))
        precio = tk.Entry(frame, font=("Arial", 12))
        cantidad = tk.Entry(frame, font=("Arial", 12))
        
        # Mensaje de aclaración
        tk.Label(frame, text="Ingresar únicamente el número sin puntos ni comas",
                font=("Arial", 10), fg="gray").grid(row=4, column=1, sticky="e", pady=(0, 12))
        
        lista_categorias = [c[0] for c in categorias.listar_categorias()]
        categoria = ttk.Combobox(frame, values=lista_categorias, state="readonly")

        nombre.grid(row=1, column=1, pady=8)
        descripcion.grid(row=2, column=1, pady=8)
        precio.grid(row=3, column=1, pady=8)
        cantidad.grid(row=5, column=1, pady=8)
        categoria.grid(row=6, column=1, pady=8)

        def guardar():
            nomb = nombre.get().strip()
            desc = descripcion.get().strip()
            pr = precio.get().strip()
            cant = cantidad.get().strip()
            cat = categoria.get().strip()
            
            if not nomb or not desc or not pr or not cant or not cat:
                messagebox.showwarning("Campos obligatorios", "Todos los campos son obligatorios.")
                return
            
            if len(nomb) > 100 or len(desc) > 300:
                messagebox.showwarning("Datos inválidos", "Nombre o descripción demasiado largos.")
                return
            
            if cat not in lista_categorias:
                messagebox.showerror("Error", "Categoría no válida.")
                return
            
            if len(nomb) < 3 or len(desc) < 5:
                messagebox.showwarning("Datos inválidos", "El nombre debe tener al menos 3 caracteres y la descripción al menos 5.")
                return
            
            try: 
                precio_valor = normalizar_precio(pr)
                cantidad_valor = int(cant)
                if precio_valor <= 0 or cantidad_valor < 0:
                    messagebox.showerror("Error", "Precio y Cantidad deben ser valores positivos.")
                    return
                # Agregar el producto
                productos.agregar_producto(
                    nomb,
                    desc,
                    precio_valor,
                    cantidad_valor,
                    cat
                )
                messagebox.showinfo("Éxito", "Producto agregado correctamente.")
                ventana.destroy()
            except ValueError:
                messagebox.showerror("Error", "Precio y Cantidad deben ser numeros.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo agregar el producto:\n{e}")

        tk.Button(frame, text="Guardar", font=("Arial", 12, "bold"), bg="#4CAF50", fg="white",
              activebackground="#45a049", width=20, command=guardar).grid(row=7, column=0, columnspan=2, pady=20)
    
    def ventana_eliminar(self):
        ventana = crear_ventana_centrada(self.root, "Eliminar Producto")

        #Filtro por categoria
        tk.Label(ventana, text="Filtrar por categoría:").pack()
        categoria_var = tk.StringVar()
        categoria_var.set("Todas")
        
        categorias_disponibles = ["Todas"] + [cat[0] for cat in categorias.listar_categorias()]
        dropdown = tk.OptionMenu(ventana, categoria_var, *categorias_disponibles, command=lambda _: actualizar_lista())
        dropdown.pack()
        
        tk.Label(ventana, text="Seleccione el/los producto/s a eliminar:", font=("Arial", 10, "bold")).pack(pady=(10, 0))        
        
        # Listbox con scroll
        frame_lista = tk.Frame(ventana)
        frame_lista.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(frame_lista)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        lista = tk.Listbox(frame_lista, selectmode=tk.MULTIPLE, yscrollcommand=scrollbar.set, width=60)
        lista.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=lista.yview)
        
        # Diccionario auxiliar para mapear índice a ID producto
        productos_index = {}

        def actualizar_lista():
            lista.delete(0, tk.END)
            productos_index.clear()

            seleccionada = categoria_var.get()
            if seleccionada == "Todas":
                todos = productos.listar_productos_activos()
            else:
                todos = productos.listar_productos_por_categoria(seleccionada)

            for i, p in enumerate(todos):
                pid, nombre, desc, cant, precio = p
                lista.insert(tk.END, f"[ID {pid}] {nombre} - {desc} (Stock: {cant})")
                productos_index[i] = pid
        
        def eliminar():
            seleccionados = lista.curselection()
            if not seleccionados:
                messagebox.showwarning("Advertencia", "Seleccioná al menos un producto.")
                return
            for i in seleccionados:
                productos.desactivar_producto(productos_index[i])
            messagebox.showinfo("Éxito", "Productos eliminados correctamente.")
            actualizar_lista()

        tk.Button(ventana, text="Eliminar seleccionados", command=eliminar).pack(pady=10)
        
        actualizar_lista()
    
    def ventana_modificar(self):
        ventana = crear_ventana_centrada(self.root, "Modificar Producto")
        
        #filtro de la categoria
        tk.Label(ventana, text="Filtrar por categoría:").pack()
        categoria_var = tk.StringVar(value="Todas")
        
        categorias_disponibles = ["Todas"] + [cat[0] for cat in categorias.listar_categorias()]
        dropdown = tk.OptionMenu(ventana, categoria_var, *categorias_disponibles, command=lambda _: actualizar_lista())
        dropdown.pack()
        
        tk.Label(ventana, text="Seleccione el producto a modificar:", font=("Arial", 10, "bold")).pack(pady=(10, 0))        
        
        # Listbox con scroll (selección única)
        frame_lista = tk.Frame(ventana)
        frame_lista.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(frame_lista)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        lista = tk.Listbox(frame_lista, selectmode=tk.SINGLE, yscrollcommand=scrollbar.set, width=60)
        lista.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=lista.yview)
        
        productos_index = {}
        
        def actualizar_lista():
            lista.delete(0, tk.END)
            productos_index.clear()

            seleccionada = categoria_var.get()
            if seleccionada == "Todas":
                todos = productos.listar_productos_activos()
            else:
                todos = productos.listar_productos_por_categoria(seleccionada)

            for i, p in enumerate(todos):
                pid, nombre, desc, cant, precio = p
                lista.insert(tk.END, f"[ID {pid}] {nombre} - {desc} (Stock: {cant})")
                productos_index[i] = pid
        
        def abrir_editor():
            seleccion = lista.curselection()
            if not seleccion:
                messagebox.showwarning("Advertencia", "Seleccioná un producto para modificar.")
                return
            pid = productos_index[seleccion[0]]
            self.ventana_editar_producto(pid)
        
        tk.Button(ventana, text="Modificar seleccionado", command=abrir_editor).pack(pady=10)
        actualizar_lista()
    
    def ventana_editar_producto(self, id_producto):
        datos_actuales = productos.obtener_producto(id_producto)
        if not datos_actuales:
            messagebox.showerror("Error", "Producto no encontrado.")
            return
        
        nombre_actual, descripcion_actual, precio_actual, cantidad_actual, categoria_actual = datos_actuales
        
        ventana = crear_ventana_centrada(self.root, f"Editar Producto ID {id_producto}")

        # Nuevo contenedor para centrar el formulario
        contenedor = tk.Frame(ventana, padx=20, pady=20)
        contenedor.pack(expand=True)
        tk.Label(contenedor, text="Ingrese los datos que quiera modificar", font=("Helvetica", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 15))
        
        # Nombre
        tk.Label(contenedor, text="Nuevo nombre").grid(row=1, column=0, padx=10, pady=2)
        e_nombre = tk.Entry(contenedor, width=40)
        e_nombre.grid(row=1, column=1, padx=10, pady=2)
        e_nombre.insert(0, nombre_actual)

        # Descripción
        tk.Label(contenedor, text="Nueva descripción").grid(row=3, column=0, padx=10, pady=2)
        e_descripcion = tk.Entry(contenedor, width=40)
        e_descripcion.grid(row=3, column=1, padx=10, pady=2)
        e_descripcion.insert(0, descripcion_actual)

        # Precio
        tk.Label(contenedor, text="Nuevo precio").grid(row=5, column=0, padx=10, pady=2)
        e_precio = tk.Entry(contenedor, width=20)
        tk.Label(contenedor, text="(Escribir únicamente el número sin comas ni puntos)", font=("Helvetica", 9), fg="gray").grid(row=6, column=1, sticky='w', padx=10)
        e_precio.grid(row=5, column=1, padx=10, pady=2)
        e_precio.insert(0, formatear_precio(precio_actual))

        # Cantidad
        tk.Label(contenedor, text="Nueva cantidad").grid(row=7, column=0, padx=10, pady=2)
        e_cantidad = tk.Entry(contenedor, width=20)
        e_cantidad.grid(row=7, column=1, padx=10, pady=2)
        e_cantidad.insert(0, str(cantidad_actual))

        # Categoría
        tk.Label(contenedor, text="Nueva categoría").grid(row=9, column=0, padx=10, pady=2)

        categorias_disponibles = [cat[0] for cat in categorias.listar_categorias()]
        categoria_var = tk.StringVar()
        categoria_var.set(categoria_actual)
        dropdown = tk.OptionMenu(contenedor, categoria_var, *categorias_disponibles)
        dropdown.grid(row=9, column=1, padx=10, pady=2)
        
        def guardar_cambios():
            datos = {}
            errores = []
            
            nombre = e_nombre.get().strip()
            descripcion = e_descripcion.get().strip()
            precio = e_precio.get().strip()
            cantidad = e_cantidad.get().strip()
            categoria = categoria_var.get().strip()
            
            if nombre:
                if len(nombre) < 3 or len(nombre) > 100:
                    errores.append("El nombre debe tener como minimo 3 caracteres y un máximo de 100.")
                else:
                    datos["nombre"] = nombre
            if descripcion:
                if len(descripcion) < 5 or len(descripcion) > 300:
                    errores.append("La descripción debe tener como mínimo 5 caracteres y un máximo de 300.")
                else:
                    datos["descripcion"] = descripcion
            if precio:
                try:
                    precio_float = normalizar_precio(precio)
                    if precio_float < 0:
                        errores.append("El precio no puede ser negativo.")
                    else:
                        datos["precio"] = round(precio_float, 2)
                except ValueError:
                    errores.append("El precio debe ser un número válido.")
            if cantidad:
                try:
                    cantidad_int = int(cantidad)
                    if cantidad_int < 0:
                        errores.append("La cantidad no puede ser negativa.")
                    else:
                        datos["cantidad"] = cantidad_int
                except ValueError:
                    errores.append("La cantidad debe ser un número entero.")
            # Verificar categoría
            nueva_cat = categoria_var.get()
            if nueva_cat != categoria_actual:
                datos["categoria"] = nueva_cat
            
            if errores:
                messagebox.showerror("Se encontraron estos errores:", "\n".join(errores))
                return
            if not datos:
                messagebox.showinfo("Nada para modificar", "No ingresaste ningún dato.")
                return
            
            # Modificar el producto
            try:
                productos.modificar_producto(id_producto, datos)
                messagebox.showinfo("Éxito", "Producto modificado correctamente.")
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo modificar:\n{e}")
                
        tk.Button(contenedor, text="Guardar cambios", command=guardar_cambios).grid(row=10, column=0, columnspan=2, pady=20)