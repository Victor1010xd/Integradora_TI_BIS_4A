"""
config.py
Datos de conexión a PostgreSQL (la misma base que ves en pgAdmin).
Puedes editarlos aquí o definir variables de entorno (PGHOST, PGPORT, PGDATABASE,
PGUSER, PGPASSWORD, PGSCHEMA) para no dejar la contraseña escrita en el código.
"""
import os

DB_CONFIG = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": int(os.getenv("PGPORT", "5432")),
    "dbname": os.getenv("PGDATABASE", "ml"),
    "user": os.getenv("PGUSER", "postgres"),
    "password": os.getenv("PGPASSWORD", "12345"),
}

# Esquema donde viven las 5 tablas (se crea solo dentro de la base si no existe).
# Si prefieres el esquema por defecto de PostgreSQL, pon "public".
ESQUEMA_BD = os.getenv("PGSCHEMA", "ml-distribucion")

# Solo si algún nombre de columna en tu BD es distinto al del programa:
#   {"tabla": {"nombre_en_programa": "nombre_real_en_la_BD"}}
# Ej. {"usuarios": {"nombres": "nombre(s)"}, "roles": {"rol": "rol(conductor,supervisor)"}}
ALIAS_COLUMNAS = {}

# Código que se pide al registrarse como SUPERVISOR (los conductores no lo necesitan).
# Cámbialo (o usa la variable de entorno YARD_CODIGO) y compártelo solo con quien deba ser supervisor.
CODIGO_SUPERVISOR = os.getenv("YARD_CODIGO", "YARD2026")
