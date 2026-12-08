"""
database_conn.py
Conexión a PostgreSQL con psycopg2. Una sola conexión que se reabre sola si se cae.
Cualquier error de la BD se convierte en ModeloError (así Controller y View no
conocen psycopg2).
"""
import os

try:
    import psycopg2
    from psycopg2 import sql
except ImportError:          # se avisa al conectar, no al importar
    psycopg2 = sql = None

from Controller.config import DB_CONFIG, ESQUEMA_BD
from Models.modelos import ModeloError

RUTA_SQL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "Models", "schema_postgres.sql")


def mensaje_error(e):
    """Texto corto y legible de un error de psycopg2."""
    diag = getattr(e, "diag", None)
    texto = (getattr(diag, "message_primary", None) or str(e)).strip().splitlines()[0]
    detalle = getattr(diag, "message_detail", None)
    return f"{texto} ({detalle})" if detalle else texto


class BaseDatos:
    def __init__(self, config=None, esquema=ESQUEMA_BD):
        self.config = config or DB_CONFIG
        self.esquema = esquema
        self.conn = None
        self.base_creada = False

    # ----------------------------------------------------------- conexión
    def _abrir(self, dbname, **extra):
        """Abre una conexión. Si Windows devuelve un mensaje ilegible (UnicodeDecodeError),
        reintenta con LATIN1 para poder leer el motivo real del error."""
        cfg = {**self.config, "dbname": dbname, **extra}
        try:
            return psycopg2.connect(connect_timeout=5, **cfg)
        except UnicodeDecodeError:
            return psycopg2.connect(connect_timeout=5, client_encoding="LATIN1", **cfg)

    @staticmethod
    def _base_no_existe(e):
        texto = str(e).lower()
        return "does not exist" in texto or "no existe" in texto

    def _crear_base(self):
        nombre = self.config["dbname"]
        admin = self._abrir("postgres")          # la base 'postgres' siempre existe
        try:
            admin.autocommit = True
            with admin.cursor() as cur:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nombre)))
        finally:
            admin.close()
        self.base_creada = True

    def conectar(self):
        if psycopg2 is None:
            raise ModeloError("Falta el driver de PostgreSQL. Instálalo con: pip install psycopg2-binary")
        try:
            try:
                self.conn = self._abrir(self.config["dbname"])
            except psycopg2.Error as e:
                if not self._base_no_existe(e):
                    raise
                self._crear_base()               # la base no existía: se crea y se reintenta
                self.conn = self._abrir(self.config["dbname"])
        except psycopg2.Error as e:
            raise ModeloError("No se pudo conectar a PostgreSQL: " + mensaje_error(e))
        except UnicodeDecodeError:
            raise ModeloError(
                "No se pudo conectar a PostgreSQL (mensaje ilegible). Causas comunes: contraseña o "
                "usuario incorrectos en Controller/config.py, el servicio de PostgreSQL no está "
                f"iniciado o el puerto no es {self.config['port']}.")
        return self.conn

    def cerrar(self):
        if self.conn is not None and not self.conn.closed:
            self.conn.close()

    # ---------------------------------------------------------- consultas
    def ejecutar(self, consulta, params=None, retornar=None):
        """retornar: None | "uno" | "todos". Devuelve (filas, filas_afectadas)."""
        if self.conn is None or self.conn.closed:
            self.conectar()
        try:
            with self.conn.cursor() as cur:
                cur.execute(consulta, params)
                filas = None
                if retornar == "todos":
                    filas = cur.fetchall()
                elif retornar == "uno":
                    filas = cur.fetchone()
                afectadas = cur.rowcount
            self.conn.commit()
            return filas, afectadas
        except psycopg2.Error as e:
            self.conn.rollback()
            raise ModeloError(mensaje_error(e))

    def inicializar(self):
        """Crea lo que falte (esquema, tablas, columnas estatus y paquetes). No borra nada."""
        with open(RUTA_SQL, encoding="utf-8") as f:
            self.ejecutar(f.read())
