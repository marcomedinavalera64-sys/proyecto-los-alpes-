"""Configuración general del proyecto: rutas de archivos y datos fijos del negocio.

Son constantes globales (sesión 2.3): cualquier módulo puede leerlas,
pero ninguna función las modifica.
"""
import os

# Rutas (sesión 5.2: rutas absolutas construidas a partir de la carpeta del proyecto)
CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_DATOS = os.path.join(CARPETA_BASE, "datos")

ARCHIVO_BASE_DATOS = "queseria.db"          # SQLite (sesión 5.4)
ARCHIVO_REPORTE_CSV = "reporte_pedidos.csv"  # exportación CSV (sesión 5.3)
ARCHIVO_RESPALDO_JSON = "respaldo.json"      # exportación JSON (sesión 5.3)
ARCHIVO_REPORTE_TXT = "reporte_pedidos.txt"  # archivo de texto (sesión 5.2)
ARCHIVO_RESPALDO_BIN = "respaldo.bin"        # archivo binario (sesión 5.1)
ARCHIVO_REPORTE_PDF = "reporte_pedidos.pdf"  # documento PDF

# Datos fijos del negocio
CANALES = ["Presencial", "WhatsApp", "Teléfono"]
ESTADO_PENDIENTE = "Pendiente"
ESTADO_ENTREGADO = "Entregado"

PRODUCTOS_INICIALES = [
    {"id": 1, "nombre": "Queso fresco", "precio": 18.00, "stock": 20.0},
    {"id": 2, "nombre": "Queso mantecoso", "precio": 22.00, "stock": 15.0},
    {"id": 3, "nombre": "Queso suizo", "precio": 28.00, "stock": 12.0},
    {"id": 4, "nombre": "Mantequilla", "precio": 25.00, "stock": 25.0},
]

# Límites de validación
NOMBRE_MINIMO = 3
NOMBRE_MAXIMO = 60
CANTIDAD_MAXIMA_KG = 1000
DECIMALES_MAXIMOS = 3
