import sqlite3
from datetime import datetime
from config import DB_NAME, CATALOGOS

def conectar():
    return sqlite3.connect(DB_NAME)

def crear_tablas():
    conn = conectar()
    # Catálogos
    for cat in CATALOGOS.values():
        campos_sql = ", ".join(f'{c} TEXT' for c in cat["campos"])
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS {cat["db"]}(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                {campos_sql},
                activo INTEGER DEFAULT 1
            )
        """)
    # Dispositivos
    conn.execute("""
        CREATE TABLE IF NOT EXISTS Dispositivos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Empresa_id   INTEGER,
            Puesto_id    INTEGER,
            Plaza_id     INTEGER,
            Unidad_id    INTEGER,
            Ubicacion_id INTEGER,
            Hostname     TEXT,
            Usuario      TEXT,
            FechaRegistro TEXT,
            FOREIGN KEY(Empresa_id)   REFERENCES Empresas(id),
            FOREIGN KEY(Puesto_id)    REFERENCES Puestos(id),
            FOREIGN KEY(Plaza_id)     REFERENCES Plaza(id),
            FOREIGN KEY(Unidad_id)    REFERENCES Unidades(id),
            FOREIGN KEY(Ubicacion_id) REFERENCES Ubicaciones(id)
        )
    """)
    # Entregas
    conn.execute("""
        CREATE TABLE IF NOT EXISTS EntregasArticulos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_entrega TEXT,
            articulo TEXT,
            persona TEXT,
            comentario TEXT
        )
    """)
    # Bitácora
    conn.execute("""
        CREATE TABLE IF NOT EXISTS Bitacora(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            accion TEXT,
            tabla_afectada TEXT,
            valor_afectado TEXT,
            fecha_hora TEXT,
            usuario TEXT,
            comentario TEXT,
            visto INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

def registrar_bitacora(accion, tabla, valor, usuario, comentario=""):
    conn = conectar()
    conn.execute("""
        INSERT INTO Bitacora(accion, tabla_afectada, valor_afectado, fecha_hora, usuario, comentario, visto)
        VALUES(?,?,?,?,?,?,0)
    """, (accion, tabla, valor, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), usuario, comentario))
    conn.commit()
    conn.close()
