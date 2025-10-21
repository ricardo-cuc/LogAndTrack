from db import conectar

def generar_hostname(cod_empresa, cod_ubi, id_unidad, id_puesto):
    """
    Formato: Empresa.codigo + Ubicacion.codigo + Unidades.identificacion + Puestos.identificacion + correlativo(3)
    """
    conn = conectar()
    res = conn.execute("""
        SELECT COUNT(*)
          FROM Dispositivos D
          LEFT JOIN Empresas  E ON D.Empresa_id=E.id
          LEFT JOIN Ubicaciones U ON D.Ubicacion_id=U.id
          LEFT JOIN Unidades  N ON D.Unidad_id=N.id
          LEFT JOIN Puestos   P ON D.Puesto_id=P.id
         WHERE E.codigo=? AND U.codigo=? AND N.identificacion=? AND P.identificacion=?
    """, (cod_empresa, cod_ubi, id_unidad, id_puesto)).fetchone()
    conn.close()
    correlativo = (res[0] + 1) if res else 1
    return f"{cod_empresa}{cod_ubi}{id_unidad}{id_puesto}{correlativo:03d}"
