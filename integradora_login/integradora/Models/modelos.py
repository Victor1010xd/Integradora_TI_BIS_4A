"""
modelos.py
Excepción común de la capa Model. El Model real (database_postgres.py) cumple este contrato
y lanza ModeloError ante cualquier problema (FK inexistente, fallo de conexión, etc.):

    listar()                -> list[dict]     (cada dict con las columnas de la tabla, incluida la PK)
    obtener(id)             -> dict | None
    crear(datos: dict)      -> id nuevo
    actualizar(id, datos)   -> None
    eliminar(id)            -> None
"""


class ModeloError(Exception):
    """Error de la capa Model (FK inexistente, duplicado, fallo de conexión, etc.)."""
