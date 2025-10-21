import tkinter as tk
from tkinter import ttk
from db import conectar

def mostrar(root=None):
    win = tk.Toplevel(root) if root else tk.Toplevel()
    win.title("Bitácora de Cambios")
    cols = ["Fecha/Hora","Acción","Tabla","Valor","Usuario","Comentario"]
    tree = ttk.Treeview(win, columns=cols, show="headings", height=22)
    for c in cols:
        tree.heading(c, text=c); tree.column(c, width=170)
    tree.pack(expand=True, fill="both", padx=8, pady=8)
    conn = conectar()
    rows = conn.execute("""
        SELECT fecha_hora, accion, tabla_afectada, valor_afectado, usuario, comentario
          FROM Bitacora ORDER BY fecha_hora DESC
    """).fetchall()
    conn.close()
    for r in rows:
        tree.insert("", "end", values=r)
