import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from db import conectar, registrar_bitacora

tree_entregas = None
entry_buscar = None

def registrar_entrega():
    win = tk.Toplevel()
    win.title("Registrar Entrega de Artículo")
    win.grab_set()

    tk.Label(win, text="Artículo").grid(row=0, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Persona").grid(row=1, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Comentario").grid(row=2, column=0, sticky="e", padx=6, pady=4)
    e_art = tk.Entry(win, width=36); e_art.grid(row=0, column=1, padx=6, pady=4)
    e_per = tk.Entry(win, width=36); e_per.grid(row=1, column=1, padx=6, pady=4)
    e_com = tk.Entry(win, width=36); e_com.grid(row=2, column=1, padx=6, pady=4)

    def guardar():
        art, per, com = e_art.get().strip(), e_per.get().strip(), e_com.get().strip()
        if not art or not per:
            messagebox.showwarning("Campos requeridos","Artículo y Persona son obligatorios."); return
        conn = conectar()
        conn.execute("INSERT INTO EntregasArticulos(fecha_entrega,articulo,persona,comentario) VALUES(?,?,?,?)",
                     (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), art, per, com))
        conn.commit(); conn.close()
        registrar_bitacora("Entrega","EntregasArticulos", art, per, com)
        win.destroy(); actualizar_tabla()

    tk.Button(win, text="Guardar", command=guardar).grid(row=3, column=0, columnspan=2, pady=10)

def actualizar_tabla(filtro=""):
    global tree_entregas
    for r in tree_entregas.get_children():
        tree_entregas.delete(r)
    conn = conectar()
    base = "SELECT fecha_entrega, articulo, persona, comentario FROM EntregasArticulos"
    rows = conn.execute(base + (" WHERE articulo LIKE ? OR persona LIKE ?" if filtro else ""),
                        (f"%{filtro}%", f"%{filtro}%")) if filtro else conn.execute(base)
    for row in rows.fetchall():
        tree_entregas.insert("", "end", values=row)
    conn.close()

def buscar():
    actualizar_tabla(entry_buscar.get().strip())

def render_submenu(frame_submenu):
    global entry_buscar
    for w in frame_submenu.winfo_children(): w.destroy()
    tk.Button(frame_submenu, text="Registrar Entrega", command=registrar_entrega).pack(side="left", padx=6)
    tk.Label(frame_submenu, text="Buscar:", padx=8).pack(side="left")
    entry_buscar = tk.Entry(frame_submenu, width=22); entry_buscar.pack(side="left")
    tk.Button(frame_submenu, text="Ir", command=buscar).pack(side="left", padx=6)

def build(frame_entregas_):
    global tree_entregas
    cols = ["FechaEntrega","Artículo","Persona","Comentario"]
    tree_entregas = ttk.Treeview(frame_entregas_, columns=cols, show="headings", height=24)
    for c in cols:
        tree_entregas.heading(c, text=c); tree_entregas.column(c, width=180)
    tree_entregas.pack(expand=True, fill="both", padx=6, pady=6)
    actualizar_tabla()
