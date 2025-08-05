import tkinter as tk
from tkinter import simpledialog, messagebox
from cryptography.fernet import Fernet
import os
import sys
from ui.ui_productos import VentanaProductos
from ui.ui_categorias import VentanaCategorias
from ui.ui_ventas import VentanaVentas


# --- Constantes de estilo ---
FUENTE_TITULO = ("Arial", 16, "bold")
FUENTE_BOTON = ("Arial", 12)
COLOR_FONDO = "#f0f0f0"
COLOR_BOTON = "#ffffff"
COLOR_BOTON_HOVER = "#d0e0ff"

def recurso_relativo(ruta):
    base = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else \
           os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    return os.path.join(base, ruta)

def crear_label_seccion(parent, texto):
    return tk.Label(parent, text=texto, font=FUENTE_TITULO, bg=COLOR_FONDO, fg="#333")

def crear_boton_menu(parent, texto, comando):
    return tk.Button(parent, text=texto, width=30, font=FUENTE_BOTON, bg=COLOR_BOTON,
                     activebackground=COLOR_BOTON_HOVER, relief="groove", bd=2, command=comando)

def mostrar_menu():
    menu = tk.Toplevel()
    menu.title("Menú de Opciones") 
    menu.state("zoomed")
    
    frame = tk.Frame(menu, bg=COLOR_FONDO, padx=20, pady=20)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    # Sección Productos
    gestor_productos = VentanaProductos(menu)
    crear_label_seccion(frame, "📦 Gestión de Productos").pack(pady=(10, 5))
    for texto, cmd in [
        ("Agregar Producto", gestor_productos.ventana_agregar),
        ("Modificar Producto", gestor_productos.ventana_modificar),
        ("Eliminar Producto", gestor_productos.ventana_eliminar),
        ("Ver productos con stock bajo", gestor_productos.ventana_exportar)
    ]:
        crear_boton_menu(frame, texto, cmd).pack(pady=5)

    # Sección Categorías
    gestor_categorias = VentanaCategorias(menu)
    crear_label_seccion(frame, "🗂️ Gestión de Categorías").pack(pady=(20, 5))
    crear_boton_menu(frame, "Agregar Categoría", gestor_categorias.agregar_ventana).pack(pady=5)
    crear_boton_menu(frame, "Modificar Categoría", gestor_categorias.modificar_ventana).pack(pady=5)

    # Sección Ventas
    gestor_ventas = VentanaVentas(menu)
    crear_label_seccion(frame, "🧾 Gestión de Ventas").pack(pady=(20, 5))
    crear_boton_menu(frame, "Ver ventas realizadas", gestor_ventas.ventana_registro).pack(pady=5)

    # Botón cerrar
    tk.Button(frame, text="Cerrar", width=30, font=(FUENTE_BOTON[0], FUENTE_BOTON[1], "bold"),
              fg="white", bg="#c0392b", activebackground="#e74c3c",
              relief="raised", borderwidth=3, command=menu.destroy).pack(pady=(30, 10))

def leer_contraseña():
    """Devuelve la contraseña desencriptada desde el archivo"""
    ruta_clave = recurso_relativo(os.path.join("env", "clave.key"))
    ruta_envx = recurso_relativo(os.path.join("env", "datos_encriptados.envx"))

    with open(ruta_clave, "rb") as f:
        key = f.read()
    fernet = Fernet(key)

    with open(ruta_envx, "rb") as f:
        contenido_cifrado = f.read()
    contenido = fernet.decrypt(contenido_cifrado).decode()

    for linea in contenido.splitlines():
        if "PASSWORD=" in linea:
            return linea.split("=", 1)[1]
    return None

def verificar_contraseña():
    try:
        CONTRASEÑA = leer_contraseña()
        clave = simpledialog.askstring("Acceder", "Ingresá la contraseña:", show="*")
        if clave == CONTRASEÑA:
            mostrar_menu()
        else:
            messagebox.showerror("Error", "Contraseña incorrecta.")
    except Exception as e:
        messagebox.showerror("Error", f"Error al acceder a los datos: {e}")

def registro_venta():
    menu = tk.Toplevel()
    menu.title("Registro de venta")
    menu.state("zoomed")
    VentanaVentas(menu).ventana_registro_venta()

def main():
    root = tk.Tk()
    root.title("Sistema de Gestión de Stock")
    root.state("zoomed")

    frame = tk.Frame(root, bg="#ffffff", bd=2, relief="ridge", padx=30, pady=30)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Bienvenido al\nSistema de Gestión de Stock",
             font=("Arial", 20, "bold"), fg="#2c3e50", bg="#ffffff").pack(pady=(10, 20))

    def crear_boton_inicio(texto, comando, color):
        return tk.Button(frame, text=texto, font=("Arial", 12, "bold"), width=25,
                         bg=color, fg="white", activebackground="#2980b9",
                         relief="raised", bd=2, command=comando)

    crear_boton_inicio("🔐 Acceder", verificar_contraseña, "#27ae60").pack(pady=5)
    crear_boton_inicio("🛒 Registrar una venta", registro_venta, "#2980b9").pack(pady=5)
    crear_boton_inicio("❌ Salir", root.quit, "#c0392b").pack(pady=(15, 5))
    
    root.mainloop()
