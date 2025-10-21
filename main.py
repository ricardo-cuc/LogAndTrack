import tkinter as tk
from tkinter import ttk

from db import crear_tablas
from catalogos import admin_catalogo
import dispositivos
import entregas
import bitacora_ui

def main():
    crear_tablas()

    root = tk.Tk()
    root.title("Host It Lucalza (Inventario / Entregas)")
    root.geometry("1280x800")

    # Submenú superior
    frame_submenu = tk.Frame(root, bg="#f7f7f7")
    frame_submenu.pack(fill="x")

    # Tabs
    notebook = ttk.Notebook(root)
    frame_dispo      = tk.Frame(notebook)
    frame_entregas   = tk.Frame(notebook)
    frame_empresas   = tk.Frame(notebook)
    frame_puestos    = tk.Frame(notebook)
    frame_plaza      = tk.Frame(notebook)
    frame_unidades   = tk.Frame(notebook)
    frame_ubicaciones= tk.Frame(notebook)

    notebook.add(frame_dispo, text="Dispositivos")
    notebook.add(frame_entregas, text="Artículos/Entregas")
    notebook.add(frame_empresas, text="Empresas")
    notebook.add(frame_puestos, text="Puestos")
    notebook.add(frame_plaza, text="Plaza")
    notebook.add(frame_unidades, text="Unidades")
    notebook.add(frame_ubicaciones, text="Ubicaciones")
    notebook.pack(expand=1, fill="both")

    # Construir contenido de cada pestaña
    dispositivos.build(frame_dispo)
    entregas.build(frame_entregas)
    admin_catalogo("Empresas",   frame_empresas)
    admin_catalogo("Puestos",    frame_puestos)
    admin_catalogo("Plaza",      frame_plaza)
    admin_catalogo("Unidades",   frame_unidades)
    admin_catalogo("Ubicaciones",frame_ubicaciones)

    # Cambio de submenú según tab
    def on_tab_changed(event):
        sel = event.widget.index("current")
        if sel == 0:
            dispositivos.render_submenu(frame_submenu)
            # agregar botón bitácora también aquí si quieres
            tk.Button(frame_submenu, text="Bitácora", command=lambda: bitacora_ui.mostrar(root)).pack(side="left", padx=6)
        elif sel == 1:
            entregas.render_submenu(frame_submenu)
            tk.Button(frame_submenu, text="Bitácora", command=lambda: bitacora_ui.mostrar(root)).pack(side="left", padx=6)
        else:
            for w in frame_submenu.winfo_children(): w.destroy()
            tk.Label(frame_submenu, text="Administrar catálogos", font=("Arial", 11, "bold")).pack(side="left", padx=10)
            tk.Button(frame_submenu, text="Bitácora", command=lambda: bitacora_ui.mostrar(root)).pack(side="left", padx=6)

    notebook.bind("<<NotebookTabChanged>>", on_tab_changed)
    # submenú inicial
    dispositivos.render_submenu(frame_submenu)
    tk.Button(frame_submenu, text="Bitácora", command=lambda: bitacora_ui.mostrar(root)).pack(side="left", padx=6)

    root.mainloop()

if __name__ == "__main__":
    main()
