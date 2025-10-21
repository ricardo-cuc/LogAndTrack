import tkinter as tk
from tkinter import messagebox, ttk
from config import CATALOGOS
from db import conectar, registrar_bitacora

def admin_catalogo(nombre_catalogo, frame):
    cat = CATALOGOS[nombre_catalogo]
    tabla = cat["db"]; campos = cat["campos"]

    for w in frame.winfo_children():
        w.destroy()

    def valores():
        conn = conectar()
        cols = ", ".join(["id"] + campos)
        out = conn.execute(f"SELECT {cols} FROM {tabla} WHERE activo=1 ORDER BY {campos[0]} ASC").fetchall()
        conn.close(); return out

    def cargar_tabla():
        for r in tree.get_children(): tree.delete(r)
        for fila in valores(): tree.insert("", "end", values=fila)

    def agregar():
        win = tk.Toplevel(); win.title(f"Agregar {nombre_catalogo}"); win.grab_set()
        entradas = {}
        for i, c in enumerate(campos):
            tk.Label(win, text=c.capitalize()).grid(row=i, column=0, padx=6, pady=4, sticky="e")
            e = tk.Entry(win, width=32); e.grid(row=i, column=1, padx=6, pady=4); entradas[c] = e
        def guardar():
            vals = [entradas[c].get().strip() for c in campos]
            if not all(vals):
                messagebox.showerror("Error","Completa todos los campos."); return
            conn = conectar()
            conn.execute(f"INSERT INTO {tabla} ({', '.join(campos)}) VALUES ({', '.join('?'*len(campos))})", vals)
            conn.commit(); conn.close()
            registrar_bitacora("Agregado", tabla, vals[0], "", "Registro agregado en catálogo")
            win.destroy(); cargar_tabla()
        tk.Button(win, text="Guardar", command=guardar).grid(row=len(campos), column=0, columnspan=2, pady=8)

    def editar():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Selecciona", f"Selecciona un {nombre_catalogo.lower()} para editar."); return
        datos = tree.item(sel[0])['values']
        win = tk.Toplevel(); win.title(f"Editar {nombre_catalogo}"); win.grab_set()
        entradas = {}
        for i, c in enumerate(campos):
            tk.Label(win, text=c.capitalize()).grid(row=i, column=0, padx=6, pady=4, sticky="e")
            e = tk.Entry(win, width=32); e.insert(0, datos[i+1]); e.grid(row=i, column=1, padx=6, pady=4); entradas[c]=e
        def guardar():
            vals = [entradas[c].get().strip() for c in campos]
            if not all(vals):
                messagebox.showerror("Error","Completa todos los campos."); return
            conn = conectar()
            conn.execute(f"UPDATE {tabla} SET {', '.join(f'{c}=?' for c in campos)} WHERE id=?",
                         (*vals, datos[0]))
            conn.commit(); conn.close()
            registrar_bitacora("Editado", tabla, vals[0], "", "Registro editado en catálogo")
            win.destroy(); cargar_tabla()
        tk.Button(win, text="Guardar", command=guardar).grid(row=len(campos), column=0, columnspan=2, pady=8)

    def eliminar():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Selecciona", f"Selecciona un {nombre_catalogo.lower()} para eliminar."); return
        datos = tree.item(sel[0])['values']
        if not messagebox.askyesno("Eliminar", "¿Seguro que deseas eliminar este registro?"):
            return
        conn = conectar()
        conn.execute(f"UPDATE {tabla} SET activo=0 WHERE id=?", (datos[0],))
        conn.commit(); conn.close()
        registrar_bitacora("Eliminado", tabla, datos[1], "", "Registro eliminado en catálogo")
        cargar_tabla()

    cols = ["id"] + campos
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=18)
    for c in cols:
        tree.heading(c, text=c.capitalize()); tree.column(c, width=120)
    tree.grid(row=0, column=0, columnspan=4, pady=8, sticky="nsew")
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=vsb.set); vsb.grid(row=0, column=4, sticky="ns")

    tk.Button(frame, text="Agregar",   command=agregar).grid(row=1, column=0, padx=5, pady=5)
    tk.Button(frame, text="Editar",    command=editar).grid(row=1, column=1, padx=5, pady=5)
    tk.Button(frame, text="Eliminar",  command=eliminar).grid(row=1, column=2, padx=5, pady=5)
    tk.Button(frame, text="Actualizar",command=cargar_tabla).grid(row=1, column=3, padx=5, pady=5)

    cargar_tabla()
