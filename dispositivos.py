import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime

from db import conectar, registrar_bitacora
from hostname import generar_hostname

# Widgets módulo
tree_dispo = None
entry_buscar = None

def _recompute_hostname_from_combos(cb_emp, cb_ubi, cb_uni, cb_pto, ent_host):
    conn = conectar()
    ce = conn.execute("SELECT codigo FROM Empresas   WHERE nombre=?",      (cb_emp.get(),)).fetchone()
    cu = conn.execute("SELECT codigo FROM Ubicaciones WHERE departamento=?", (cb_ubi.get(),)).fetchone()
    iu = conn.execute("SELECT identificacion FROM Unidades WHERE descripcion=?", (cb_uni.get(),)).fetchone()
    ip = conn.execute("SELECT identificacion FROM Puestos  WHERE nombre=?", (cb_pto.get(),)).fetchone()
    conn.close()
    ent_host.config(state="normal"); ent_host.delete(0, tk.END)
    if all([ce, cu, iu, ip]):
        ent_host.insert(0, generar_hostname(ce[0], cu[0], iu[0], ip[0]))
    ent_host.config(state="readonly")

def registrar_dispositivo():
    win = tk.Toplevel()
    win.title("Registrar dispositivo")
    win.grab_set()

    conn = conectar()
    empresas    = [x[0] for x in conn.execute("SELECT nombre       FROM Empresas    WHERE activo=1")]
    puestos     = [x[0] for x in conn.execute("SELECT nombre       FROM Puestos     WHERE activo=1")]
    plazas      = [x[0] for x in conn.execute("SELECT nombre       FROM Plaza       WHERE activo=1")]
    unidades    = [x[0] for x in conn.execute("SELECT descripcion  FROM Unidades    WHERE activo=1")]
    ubicaciones = [x[0] for x in conn.execute("SELECT departamento FROM Ubicaciones WHERE activo=1")]
    conn.close()

    tk.Label(win, text="Empresa").grid(row=0, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Puesto").grid(row=1, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Plaza").grid(row=2, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Unidad").grid(row=3, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Ubicación").grid(row=4, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Hostname").grid(row=5, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Usuario").grid(row=6, column=0, sticky="e", padx=6, pady=4)

    cb_emp = ttk.Combobox(win, values=empresas,    width=34, state="readonly")
    cb_pto = ttk.Combobox(win, values=puestos,     width=34, state="readonly")
    cb_pla = ttk.Combobox(win, values=plazas,      width=34, state="readonly")
    cb_uni = ttk.Combobox(win, values=unidades,    width=34, state="readonly")
    cb_ubi = ttk.Combobox(win, values=ubicaciones, width=34, state="readonly")

    cb_emp.grid(row=0, column=1, padx=6, pady=4)
    cb_pto.grid(row=1, column=1, padx=6, pady=4)
    cb_pla.grid(row=2, column=1, padx=6, pady=4)
    cb_uni.grid(row=3, column=1, padx=6, pady=4)
    cb_ubi.grid(row=4, column=1, padx=6, pady=4)

    ent_host = tk.Entry(win, width=36, state="readonly"); ent_host.grid(row=5, column=1, padx=6, pady=4)
    ent_user = tk.Entry(win, width=36);                  ent_user.grid(row=6, column=1, padx=6, pady=4)

    # recomputar hostname en cambios
    for cb in (cb_emp, cb_pto, cb_pla, cb_uni, cb_ubi):
        cb.bind("<<ComboboxSelected>>", lambda *_: _recompute_hostname_from_combos(cb_emp, cb_ubi, cb_uni, cb_pto, ent_host))

    def guardar():
        conn = conectar()
        eid  = conn.execute("SELECT id FROM Empresas   WHERE nombre=?", (cb_emp.get(),)).fetchone()
        pid  = conn.execute("SELECT id FROM Puestos    WHERE nombre=?", (cb_pto.get(),)).fetchone()
        plid = conn.execute("SELECT id FROM Plaza      WHERE nombre=?", (cb_pla.get(),)).fetchone()
        uid  = conn.execute("SELECT id FROM Unidades   WHERE descripcion=?", (cb_uni.get(),)).fetchone()
        ubid = conn.execute("SELECT id FROM Ubicaciones WHERE departamento=?", (cb_ubi.get(),)).fetchone()
        hostname = ent_host.get().strip()
        usuario  = ent_user.get().strip()
        if not all([eid, pid, plid, uid, ubid, hostname, usuario]):
            messagebox.showerror("Error", "Completa todos los campos.")
            conn.close(); return
        conn.execute("""
            INSERT INTO Dispositivos(Empresa_id,Puesto_id,Plaza_id,Unidad_id,Ubicacion_id,Hostname,Usuario,FechaRegistro)
            VALUES(?,?,?,?,?,?,?,?)
        """, (eid[0], pid[0], plid[0], uid[0], ubid[0], hostname, usuario, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit(); conn.close()
        registrar_bitacora("Agregado", "Dispositivos", hostname, usuario, "Dispositivo registrado")
        win.destroy(); actualizar_tabla()

    tk.Button(win, text="Guardar", command=guardar).grid(row=7, column=0, columnspan=2, pady=10)

def actualizar_tabla(filtro=""):
    global tree_dispo
    for r in tree_dispo.get_children():
        tree_dispo.delete(r)
    conn = conectar()
    base = """
    SELECT D.id, E.nombre, P.nombre, L.nombre, U.descripcion, B.departamento,
           D.Hostname, D.Usuario, D.FechaRegistro
      FROM Dispositivos D
      LEFT JOIN Empresas    E ON D.Empresa_id   =E.id
      LEFT JOIN Puestos     P ON D.Puesto_id    =P.id
      LEFT JOIN Plaza       L ON D.Plaza_id     =L.id
      LEFT JOIN Unidades    U ON D.Unidad_id    =U.id
      LEFT JOIN Ubicaciones B ON D.Ubicacion_id =B.id
    """
    rows = conn.execute(base + (" WHERE D.Hostname LIKE ? OR D.Usuario LIKE ?" if filtro else ""),
                        (f"%{filtro}%", f"%{filtro}%")) if filtro else conn.execute(base)
    for row in rows.fetchall():
        tree_dispo.insert("", "end", values=row)
    conn.close()

def buscar():
    actualizar_tabla(entry_buscar.get().strip())

def editar_dispositivo():
    sel = tree_dispo.selection()
    if not sel:
        messagebox.showwarning("Selecciona", "Selecciona un dispositivo para editar.")
        return
    item = tree_dispo.item(sel[0])['values']
    disp_id = item[0]
    emp_act, pto_act, pla_act, uni_act, ubi_act = item[1], item[2], item[3], item[4], item[5]
    host_act, usr_act = item[6], item[7]

    win = tk.Toplevel()
    win.title("Editar dispositivo")
    win.grab_set()

    def ensure(values, current):
        return [current] + [v for v in values if v != current] if current and current not in values else list(values)

    conn = conectar()
    empresas    = ensure([x[0] for x in conn.execute("SELECT nombre FROM Empresas WHERE activo=1")], emp_act)
    puestos     = ensure([x[0] for x in conn.execute("SELECT nombre FROM Puestos  WHERE activo=1")], pto_act)
    plazas      = ensure([x[0] for x in conn.execute("SELECT nombre FROM Plaza    WHERE activo=1")], pla_act)
    unidades    = ensure([x[0] for x in conn.execute("SELECT descripcion FROM Unidades WHERE activo=1")], uni_act)
    ubicaciones = ensure([x[0] for x in conn.execute("SELECT departamento FROM Ubicaciones WHERE activo=1")], ubi_act)
    conn.close()

    tk.Label(win, text="Empresa").grid(row=0, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Puesto").grid(row=1, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Plaza").grid(row=2, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Unidad").grid(row=3, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Ubicación").grid(row=4, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Hostname").grid(row=5, column=0, sticky="e", padx=6, pady=4)
    tk.Label(win, text="Usuario").grid(row=6, column=0, sticky="e", padx=6, pady=4)

    cb_emp = ttk.Combobox(win, values=empresas,    width=34, state="readonly"); cb_emp.set(emp_act)
    cb_pto = ttk.Combobox(win, values=puestos,     width=34, state="readonly"); cb_pto.set(pto_act)
    cb_pla = ttk.Combobox(win, values=plazas,      width=34, state="readonly"); cb_pla.set(pla_act)
    cb_uni = ttk.Combobox(win, values=unidades,    width=34, state="readonly"); cb_uni.set(uni_act)
    cb_ubi = ttk.Combobox(win, values=ubicaciones, width=34, state="readonly"); cb_ubi.set(ubi_act)

    cb_emp.grid(row=0, column=1, padx=6, pady=4)
    cb_pto.grid(row=1, column=1, padx=6, pady=4)
    cb_pla.grid(row=2, column=1, padx=6, pady=4)
    cb_uni.grid(row=3, column=1, padx=6, pady=4)
    cb_ubi.grid(row=4, column=1, padx=6, pady=4)

    ent_host = tk.Entry(win, width=36, state="readonly"); ent_host.grid(row=5, column=1, padx=6, pady=4)
    ent_host.config(state="normal"); ent_host.delete(0, tk.END); ent_host.insert(0, host_act); ent_host.config(state="readonly")

    ent_user = tk.Entry(win, width=36); ent_user.grid(row=6, column=1, padx=6, pady=4); ent_user.insert(0, usr_act)

    for cb in (cb_emp, cb_pto, cb_pla, cb_uni, cb_ubi):
        cb.bind("<<ComboboxSelected>>", lambda *_: _recompute_hostname_from_combos(cb_emp, cb_ubi, cb_uni, cb_pto, ent_host))

    def guardar():
        conn = conectar()
        eid  = conn.execute("SELECT id FROM Empresas    WHERE nombre=?", (cb_emp.get(),)).fetchone()
        pid  = conn.execute("SELECT id FROM Puestos     WHERE nombre=?", (cb_pto.get(),)).fetchone()
        plid = conn.execute("SELECT id FROM Plaza       WHERE nombre=?", (cb_pla.get(),)).fetchone()
        uid  = conn.execute("SELECT id FROM Unidades    WHERE descripcion=?", (cb_uni.get(),)).fetchone()
        ubid = conn.execute("SELECT id FROM Ubicaciones WHERE departamento=?", (cb_ubi.get(),)).fetchone()
        hostname = ent_host.get().strip()
        usuario  = ent_user.get().strip()
        if not all([eid, pid, plid, uid, ubid, hostname, usuario]):
            messagebox.showerror("Error", "Completa todos los campos.")
            conn.close(); return
        conn.execute("""
            UPDATE Dispositivos
               SET Empresa_id=?, Puesto_id=?, Plaza_id=?, Unidad_id=?, Ubicacion_id=?, Hostname=?, Usuario=?
             WHERE id=?
        """, (eid[0], pid[0], plid[0], uid[0], ubid[0], hostname, usuario, disp_id))
        conn.commit(); conn.close()
        registrar_bitacora("Editado", "Dispositivos", hostname, usuario, "Dispositivo editado")
        win.destroy(); actualizar_tabla()

    tk.Button(win, text="Guardar", command=guardar).grid(row=7, column=0, columnspan=2, pady=10)

def eliminar_dispositivo():
    sel = tree_dispo.selection()
    if not sel:
        messagebox.showwarning("Selecciona", "Selecciona un dispositivo para eliminar."); return
    vals = tree_dispo.item(sel[0])['values']
    if not messagebox.askyesno("Eliminar", "¿Seguro que deseas eliminar este registro?"):
        return
    conn = conectar()
    conn.execute("DELETE FROM Dispositivos WHERE id=?", (vals[0],))
    conn.commit(); conn.close()
    registrar_bitacora("Eliminado", "Dispositivos", vals[6] if len(vals)>6 else "", vals[7] if len(vals)>7 else "", "Equipo eliminado")
    actualizar_tabla()

def carga_masiva():
    archivo = filedialog.askopenfilename(filetypes=[("Excel files","*.xlsx")])
    if not archivo:
        return
    try:
        df = pd.read_excel(archivo)
        requeridas = ['Empresa','Puesto','Plaza','Unidad','Ubicacion','Hostname','Usuario','FechaRegistro']
        if not all(c in df.columns for c in requeridas):
            messagebox.showerror("Error", f"Faltan columnas requeridas: {requeridas}")
            return
        conn = conectar()
        for _, r in df.iterrows():
            try:
                eid  = conn.execute("SELECT id FROM Empresas    WHERE nombre=?", (r['Empresa'],)).fetchone()
                pid  = conn.execute("SELECT id FROM Puestos     WHERE nombre=?", (r['Puesto'],)).fetchone()
                plid = conn.execute("SELECT id FROM Plaza       WHERE nombre=?", (r['Plaza'],)).fetchone()
                uid  = conn.execute("SELECT id FROM Unidades    WHERE descripcion=?", (r['Unidad'],)).fetchone()
                ubid = conn.execute("SELECT id FROM Ubicaciones WHERE departamento=?", (r['Ubicacion'],)).fetchone()
                if not all([eid,pid,plid,uid,ubid]):  # ignora filas mal referenciadas
                    continue
                conn.execute("""
                    INSERT INTO Dispositivos(Empresa_id,Puesto_id,Plaza_id,Unidad_id,Ubicacion_id,Hostname,Usuario,FechaRegistro)
                    VALUES(?,?,?,?,?,?,?,?)
                """, (eid[0], pid[0], plid[0], uid[0], ubid[0], r['Hostname'], r['Usuario'], r['FechaRegistro']))
                registrar_bitacora("Agregado","Dispositivos",r['Hostname'],r['Usuario'],"Carga masiva")
            except Exception:
                pass
        conn.commit(); conn.close()
        actualizar_tabla(); messagebox.showinfo("Carga masiva","Carga masiva finalizada.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def exportar():
    archivo = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files","*.xlsx")])
    if not archivo:
        return
    conn = conectar()
    df = pd.read_sql_query("""
        SELECT E.nombre AS Empresa, P.nombre AS Puesto, L.nombre AS Plaza, U.descripcion AS Unidad,
               B.departamento AS Ubicacion, D.Hostname, D.Usuario, D.FechaRegistro
          FROM Dispositivos D
          LEFT JOIN Empresas E ON D.Empresa_id=E.id
          LEFT JOIN Puestos  P ON D.Puesto_id =P.id
          LEFT JOIN Plaza    L ON D.Plaza_id  =L.id
          LEFT JOIN Unidades U ON D.Unidad_id =U.id
          LEFT JOIN Ubicaciones B ON D.Ubicacion_id=B.id
    """, conn)
    conn.close()
    df.to_excel(archivo, index=False)
    messagebox.showinfo("Exportar", "Archivo exportado correctamente.")

def render_submenu(frame_submenu):
    global entry_buscar
    for w in frame_submenu.winfo_children(): w.destroy()
    tk.Button(frame_submenu, text="Agregar", command=registrar_dispositivo).pack(side="left", padx=6)
    tk.Button(frame_submenu, text="Buscar", command=buscar).pack(side="left", padx=6)
    tk.Button(frame_submenu, text="Editar", command=editar_dispositivo).pack(side="left", padx=6)
    tk.Button(frame_submenu, text="Eliminar", command=eliminar_dispositivo).pack(side="left", padx=6)
    tk.Button(frame_submenu, text="Carga Masiva", command=carga_masiva).pack(side="left", padx=6)
    tk.Button(frame_submenu, text="Exportar", command=exportar).pack(side="left", padx=6)
    tk.Label(frame_submenu, text="Buscar:", padx=8).pack(side="left")
    entry_buscar = tk.Entry(frame_submenu, width=22); entry_buscar.pack(side="left")
    tk.Button(frame_submenu, text="Ir", command=buscar).pack(side="left", padx=6)

def build(frame_dispo):
    global tree_dispo
    cols = ["ID","Empresa","Puesto","Plaza","Unidad","Ubicacion","Hostname","Usuario","FechaRegistro"]
    tree_dispo = ttk.Treeview(frame_dispo, columns=cols, show="headings", height=24)
    for c in cols:
        tree_dispo.heading(c, text=c); tree_dispo.column(c, width=140)
    tree_dispo.pack(expand=True, fill="both", padx=6, pady=6)
    actualizar_tabla()
