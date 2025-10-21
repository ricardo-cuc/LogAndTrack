# Configuración compartida

DB_NAME = "hostit_lucalza.db"

CATALOGOS = {
    "Empresas":   {"db": "Empresas",   "campos": ["nombre", "pais", "codigo"],                     "display": "nombre"},
    "Puestos":    {"db": "Puestos",    "campos": ["nombre", "codigo", "identificacion", "estado"], "display": "nombre"},
    "Plaza":      {"db": "Plaza",      "campos": ["nombre", "codigo", "identificacion"],           "display": "nombre"},
    "Unidades":   {"db": "Unidades",   "campos": ["descripcion", "codigo", "identificacion"],      "display": "descripcion"},
    "Ubicaciones":{"db": "Ubicaciones","campos": ["departamento", "codigo", "codpost"],            "display": "departamento"},
}
