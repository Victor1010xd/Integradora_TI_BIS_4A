"""
fabrica.py
Construye los modelos de la aplicación, todos sobre PostgreSQL. Si no hay conexión
lanza ModeloError (la app ya no tiene modo local ni usa datos.json).
Si una tabla ya existía con otros nombres de columna (ej. "nombre(s)" en vez de
"nombres"), se detectan solos y se usan como alias.
"""
from Models.modelos import ModeloError
from Models.user_model import hashear


def datos_demo(m):
    """Datos de ejemplo para llenar las tablas vacías (usa los IDs que devuelve cada crear)."""
    gente = [
        ("Carlos", "Ramírez", "López", "habilitado", "conductor"),
        ("María", "González", "Soto", "habilitado", "conductor"),
        ("Luis", "Hernández", None, "deshabilitado", "conductor"),
        ("Ana", "Martínez", "Ruiz", "habilitado", "conductor"),
        ("Jorge", "Torres", "Vega", "habilitado", "conductor"),
        ("Patricia", "Flores", "Díaz", "habilitado", "supervisor"),
    ]
    correos = ["carlos", "maria", "luis", "ana", "jorge", "patricia"]
    ids_usuario = []
    for i, (n, a1, a2, e, rol) in enumerate(gente, start=1):
        uid = m["usuarios"].crear({"nombres": n, "apellido1": a1, "apellido2": a2, "estatus": e})
        ids_usuario.append(uid)
        m["roles"].crear({"rol": rol, "rol_descripcion": None, "id_usuario_fk": uid})
        m["contactos"].crear({"telefono": f"618555010{i}", "email": f"{correos[i - 1]}@almacen.mx",
                              "id_usuario_fk": uid})
    # Cuenta de ejemplo para entrar: patricia@almacen.mx / supervisor123 (cámbiala en uso real)
    m["cuentas"].crear({"id_usuario_fk": ids_usuario[-1], "password_hash": hashear("supervisor123")})
    autos = [("NP300", "Nissan", "DGO-101-A"), ("Kangoo", "Renault", "DGO-202-B"),
             ("Transit", "Ford", "DGO-303-C"), ("Hilux", "Toyota", "DGO-404-D"),
             ("Sprinter", "Mercedes", "DGO-505-E")]
    ids_vehiculo = []
    for (modelo, marca, mat), uid in zip(autos, ids_usuario):
        ids_vehiculo.append(m["vehiculos"].crear({
            "modelo": modelo, "marca": marca, "matricula": mat,
            "descripcion_vehiculo": "Unidad de reparto", "id_usuario_fk": uid}))
    cajones = [("Cajón A1", "06:00", "14:00", 124), ("Cajón A2", "08:00", "16:00", 98),
               ("Cajón B1", "12:00", "20:00", 0), ("Cajón B2", "14:00", "22:00", 143),
               ("Cajón C1", "18:00", "23:00", 87)]
    for (nom, ini, fin, paq), vid in zip(cajones, ids_vehiculo):
        m["cajones"].crear({"nombre": nom, "hora_apertura": ini + ":00", "hora_cierre": fin + ":00",
                            "paquetes": paq, "id_vehiculo_fk": vid})


def construir_modelos():
    try:
        from Controller.database_conn import BaseDatos
        from Models.database_postgres import construir_modelos_postgres
    except ImportError as e:
        raise ModeloError("Falta el driver de PostgreSQL. Instálalo con: pip install psycopg2-binary") from e
    db = BaseDatos()
    db.conectar()
    db.inicializar()
    modelos = construir_modelos_postgres(db)
    if not modelos["usuarios"].listar():      # tablas vacías -> se llenan con datos de ejemplo
        datos_demo(modelos)
    return modelos
