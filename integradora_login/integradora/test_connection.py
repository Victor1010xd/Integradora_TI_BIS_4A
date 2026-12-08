"""
test_connection.py
Prueba la conexión a PostgreSQL paso a paso y muestra las tablas con su número de filas.
Si solo falta la base de datos o las tablas, las crea.
    python test_connection.py
"""
import socket
import sys

from Controller.config import DB_CONFIG, ESQUEMA_BD
from Controller.database_conn import BaseDatos
from Models.esquema import ESQUEMAS
from Models.modelos import ModeloError


def main():
    host, port, base = DB_CONFIG["host"], DB_CONFIG["port"], DB_CONFIG["dbname"]

    # 1) ¿El servicio responde en el puerto?
    try:
        socket.create_connection((host, port), timeout=3).close()
        print(f"[OK] PostgreSQL responde en {host}:{port}.")
    except OSError:
        print(f"[X] Nada responde en {host}:{port}. Inicia el servicio de PostgreSQL "
              "(Servicios de Windows -> postgresql-x64-XX) o revisa el puerto en Controller/config.py.")
        return 1

    db = BaseDatos()
    try:
        # 2) Usuario, contraseña y base (si la base no existe, se crea)
        db.conectar()
        if db.base_creada:
            print(f"[OK] La base '{base}' no existía y se creó.")
        print(f"[OK] Conectado como '{DB_CONFIG['user']}' a la base '{base}'.")

        # 3) Esquema y tablas (solo crea lo que falte)
        db.inicializar()
        print(f"[OK] Esquema \"{ESQUEMA_BD}\" listo.")
        from psycopg2 import sql
        for clave in list(ESQUEMAS) + ["cuentas"]:
            fila, _ = db.ejecutar(sql.SQL("SELECT COUNT(*) FROM {}").format(
                sql.Identifier(ESQUEMA_BD, clave)), retornar="uno")
            print(f"     {clave:<10} {fila[0]} filas")
        print("Todo listo. Ya puedes correr main.py.")
    except ModeloError as e:
        print("[X]", e)
        return 1
    finally:
        db.cerrar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
