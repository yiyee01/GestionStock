import tkinter as tk
from tkinter import ttk
import re

def crear_ventana_centrada(root, titulo, ancho=600, alto=500):
    ventana = tk.Toplevel(root)
    ventana.title(titulo)
    centrar_ventana(ventana, ancho, alto)
    ventana.grab_set()
    return ventana

def centrar_ventana(ventana, ancho=500, alto=400):
    ventana.update_idletasks()  # Asegura que se obtenga el tamaño correcto
    pantalla_ancho = ventana.winfo_screenwidth()
    pantalla_alto = ventana.winfo_screenheight()
    x = (pantalla_ancho - ancho) // 2
    y = (pantalla_alto - alto) // 2
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

def modificar_ventana_existente(ventana, titulo, ancho=600, alto=500):
    ventana.title(titulo)
    centrar_ventana(ventana, ancho, alto)
    ventana.grab_set()
    return ventana

def formatear_precio(valor):
    partes = f"{valor:,.2f}".split(".")
    return f"${partes[0].replace(',', '.')},{partes[1]}"

def normalizar_precio(precio_str):
    precio_str = precio_str.strip()
    precio_str = re.sub(r"[^0-9,\.]", "", precio_str)  # elimina letras y símbolos excepto , y .
    precio_str = precio_str.replace(".", "").replace(",", ".")  # miles y decimal
    return float(precio_str)
