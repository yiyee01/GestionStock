import tkinter as tk
from tkinter import messagebox, simpledialog
import tkinter.ttk as ttk
from modulos.categorias import agregar_categoria, modificar_categoria, listar_categorias, obtener_id_por_nombre
from ui.utilidades import crear_ventana_centrada

class VentanaCategorias:
    def __init__(self, root):
        self.root = root
        self.lista = tk.Listbox(root, width=50)
    
    def agregar_ventana(self):
        nombre = tk.simpledialog.askstring("Agregar Categoría", "Ingrese el nombre de la nueva categoría:")
        if nombre:
            if len(nombre.strip()) == 0:
                messagebox.showwarning("Advertencia", "El nombre de la categoría no puede estar vacío.")
                return
            if len(nombre) > 50:
                messagebox.showwarning("Advertencia", "El nombre de la categoría no puede exceder los 50 caracteres.")
                return
            if len(nombre) < 3:
                messagebox.showwarning("Advertencia", "El nombre de la categoría debe tener al menos 3 caracteres.")
                return
            
            nombre_limpio = nombre.strip()
            if nombre_limpio.lower() in [cat[0].lower() for cat in listar_categorias()]:
                messagebox.showerror("Error", "Ya existe una categoría con ese nombre.")
                return
            try:
                agregar_categoria(nombre_limpio)
                messagebox.showinfo("Éxito", "Categoría agregada correctamente.")
                self.actualizar_lista()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo agregar la categoría: {e}")
    
    def modificar_ventana(self):
        ventana = crear_ventana_centrada(self.root, "Modificar Categoría", 400, 300)
        
        tk.Label(ventana, text="Seleccione la categoría a modificar:", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        
        lista = tk.Listbox(ventana, width=50)
        lista.pack(pady=10)
        
        categorias = listar_categorias()
        for cat in categorias:
            lista.insert(tk.END, cat[0])
        
        def confirmar_modificacion():
            seleccion = lista.curselection()
            
            if not seleccion:
                messagebox.showwarning("Advertencia", "Seleccione una categoría para modificar.")
                return
            
            nombre_actual = lista.get(seleccion[0])
            nuevo_nombre = simpledialog.askstring("Modificar", f"Nuevo nombre para '{nombre_actual}':", parent=ventana)
            
            if nuevo_nombre is None:
                return
            
            nuevo_nombre = nuevo_nombre.strip()
            if not nuevo_nombre:
                messagebox.showwarning("Advertencia", "El nombre no puede estar vacío.")
                return
            
            if nuevo_nombre == nombre_actual:
                messagebox.showinfo("Sin cambios", "El nombre es igual al actual.")
                return
            
            if len(nuevo_nombre) > 50:
                messagebox.showerror("Error", "El nombre no puede tener más de 50 caracteres.")
                return
            
            nombres_existentes = [cat[0].lower() for cat in listar_categorias()]
            if nuevo_nombre.lower() in nombres_existentes:
                messagebox.showerror("Error", "Ya existe una categoría con ese nombre.")
                return
            
            try:
                id_categoria = obtener_id_por_nombre(nombre_actual)
                modificar_categoria(id_categoria, nuevo_nombre)
                messagebox.showinfo("Éxito", "Categoría modificada correctamente.")
                ventana.destroy()
                self.actualizar_lista()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo modificar la categoría: {e}")
                
        tk.Button(ventana, text="Modificar", command=confirmar_modificacion).pack(pady=5)         
    
    def actualizar_lista(self):
        self.lista.delete(0, tk.END)
        for cat in listar_categorias():
            self.lista.insert(tk.END, cat[0])
