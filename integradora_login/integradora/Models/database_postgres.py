"""
database_postgres.py  (MODEL real, PostgreSQL)
Contrato del Model (ver modelos.py):
    listar() / obtener(id) / crear(datos) / actualizar(id, datos) / eliminar(id)
y lanza ModeloError ante cualquier problema (FK inexistente, fallo de conexión, etc.).
Las FK las valida la propia base de datos.
"""
import re
import unicodedata
from datetime import time

from psycopg2 import sql

from Controller.config import ALIAS_COLUMNAS
from Models.esquema import ESQUEMAS, ESQUEMA_CUENTAS
from Models.modelos import ModeloError


class ModeloPostgres:
    def __init__(self, db, entidad, alias=None):
        self.db = db
        self.tabla = entidad.clave
        self.pk = entidad.pk
        self.columnas = [c.nombre for c in entidad.campos]
        self.alias = alias or {}
        self.hermanos = [self]      # todos los modelos; un borrado puede arrastrar filas de otras tablas

    # ---------------------------------------------------------- utilidades
    def _col(self, nombre):
        return sql.Identifier(self.alias.get(nombre, nombre))

    def _tabla(self):
        return sql.Identifier(self.db.esquema, self.tabla)

    def _seleccion(self):
        return sql.SQL(", ").join(
            sql.SQL("{} AS {}").format(self._col(c), sql.Identifier(c))
            for c in [self.pk] + self.columnas)

    def _fila(self, fila):
        """Tupla de la BD -> dict con los nombres de campo del programa."""
        registro = {}
        for nombre, valor in zip([self.pk] + self.columnas, fila):
            if isinstance(valor, time):
                valor = valor.strftime("%H:%M:%S")
            elif nombre == "telefono" and valor is not None:
                valor = str(valor)
            registro[nombre] = valor
        return registro

    # ------------------------------------------------------------ contrato
    def listar(self):
        consulta = sql.SQL("SELECT {} FROM {} ORDER BY {}").format(
            self._seleccion(), self._tabla(), self._col(self.pk))
        filas, _ = self.db.ejecutar(consulta, retornar="todos")
        return [self._fila(f) for f in filas]

    def obtener(self, id_):
        consulta = sql.SQL("SELECT {} FROM {} WHERE {} = %s").format(
            self._seleccion(), self._tabla(), self._col(self.pk))
        fila, _ = self.db.ejecutar(consulta, (id_,), retornar="uno")
        return self._fila(fila) if fila else None

    def crear(self, datos):
        columnas = [c for c in self.columnas if c in datos]
        consulta = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING {}").format(
            self._tabla(),
            sql.SQL(", ").join(self._col(c) for c in columnas),
            sql.SQL(", ").join(sql.Placeholder() * len(columnas)),
            self._col(self.pk))
        fila, _ = self.db.ejecutar(consulta, [datos[c] for c in columnas], retornar="uno")
        return fila[0]

    def actualizar(self, id_, datos):
        columnas = [c for c in self.columnas if c in datos]
        if not columnas:
            return
        consulta = sql.SQL("UPDATE {} SET {} WHERE {} = %s").format(
            self._tabla(),
            sql.SQL(", ").join(sql.SQL("{} = %s").format(self._col(c)) for c in columnas),
            self._col(self.pk))
        _, afectadas = self.db.ejecutar(consulta, [datos[c] for c in columnas] + [id_])
        if afectadas == 0:
            raise ModeloError(f"No existe el registro {id_}.")

    def eliminar(self, id_):
        consulta = sql.SQL("DELETE FROM {} WHERE {} = %s").format(self._tabla(), self._col(self.pk))
        _, afectadas = self.db.ejecutar(consulta, (id_,))
        if afectadas == 0:
            raise ModeloError(f"No existe el registro {id_}.")
        for modelo in self.hermanos:      # el borrado en cascada pudo vaciar otras tablas
            modelo.reiniciar_contador()

    def reiniciar_contador(self):
        """Deja el contador de ID en (ID más alto que queda) + 1; con la tabla vacía vuelve a 1."""
        pk = self.alias.get(self.pk, self.pk)
        tabla = _q(self.db.esquema) + "." + _q(self.tabla)
        consulta = sql.SQL("SELECT setval(pg_get_serial_sequence(%s, %s), COALESCE(MAX({}), 0) + 1, false) "
                           "FROM {}").format(sql.Identifier(pk), self._tabla())
        try:
            self.db.ejecutar(consulta, (tabla, pk))
        except ModeloError:
            pass        # el registro ya se borró; que un contador no se reinicie no debe verse como error


def _normal(nombre):
    """'Nombre(s)' -> 'nombres'; 'apellido_1' -> 'apellido1' (sin acentos, mayúsculas ni símbolos)."""
    sin_acentos = unicodedata.normalize("NFD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", sin_acentos.lower())


def _buscar_columna(esperada, reales, ocupadas=()):
    """Busca en las columnas reales de la tabla la que corresponde a la del programa."""
    if esperada in reales:
        return esperada
    n = _normal(esperada)
    for criterio in (lambda r: _normal(r) == n,
                     lambda r: _normal(r).rstrip("s") == n.rstrip("s"),
                     lambda r: _normal(r).startswith(n)):
        encontradas = [r for r in reales if r not in ocupadas and criterio(r)]
        if len(encontradas) == 1:
            return encontradas[0]
    return None


def detectar_alias(db):
    """Compara las columnas que usa el programa con las que existen en la BD.
    Devuelve {tabla: {columna_programa: columna_real}} (solo las que difieren) o lanza
    ModeloError diciendo exactamente qué falta y qué columnas tiene la tabla."""
    filas, _ = db.ejecutar(
        "SELECT table_name, column_name FROM information_schema.columns WHERE table_schema = %s",
        (db.esquema,), retornar="todos")
    reales = {}
    for tabla, columna in filas:
        reales.setdefault(tabla, []).append(columna)
    alias = {}
    for clave, entidad in ESQUEMAS.items():
        propias = dict(ALIAS_COLUMNAS.get(clave, {}))        # lo escrito a mano en config.py manda
        todas = [entidad.pk] + [c.nombre for c in entidad.campos]
        propias_nombres = set(todas) - {esperada for esperada in todas if esperada not in reales.get(clave, [])}
        for esperada in todas:
            if esperada in propias:
                continue
            real = _buscar_columna(esperada, reales.get(clave, []), propias_nombres)
            if real is None:
                raise ModeloError(
                    f'La tabla "{db.esquema}".{clave} no tiene la columna «{esperada}» y no se encontró '
                    f'una equivalente. Columnas actuales: {", ".join(reales.get(clave, []))}. '
                    "Renómbrala en pgAdmin o indícala en ALIAS_COLUMNAS (Controller/config.py).")
            if real != esperada:
                propias[esperada] = real
        alias[clave] = propias
    return alias


def _q(nombre):
    """Entrecomilla un identificador de SQL."""
    return '"' + nombre.replace('"', '""') + '"'


def asegurar_autoincremento(db, alias):
    """Si una tabla ya existía con la llave primaria sin autonumeración (el INSERT falla con
    'valor nulo en la columna id_...'), le crea una secuencia y la deja continuando después
    del ID más alto. No toca los datos existentes."""
    filas, _ = db.ejecutar(
        "SELECT table_name, column_name, column_default, is_identity FROM information_schema.columns "
        "WHERE table_schema = %s", (db.esquema,), retornar="todos")
    info = {(t, c): (d, i) for t, c, d, i in filas}
    for clave, entidad in ESQUEMAS.items():
        pk = alias.get(clave, {}).get(entidad.pk, entidad.pk)
        defecto, identidad = info.get((clave, pk), (None, "NO"))
        if defecto is not None or identidad == "YES":
            continue
        tabla = f"{_q(db.esquema)}.{_q(clave)}"
        secuencia = f"{_q(db.esquema)}.{_q(clave + '_' + pk + '_seq')}"
        db.ejecutar(f"CREATE SEQUENCE IF NOT EXISTS {secuencia} OWNED BY {tabla}.{_q(pk)}")
        db.ejecutar(f"ALTER TABLE {tabla} ALTER COLUMN {_q(pk)} SET DEFAULT nextval('{secuencia}')")
        db.ejecutar(f"SELECT setval('{secuencia}', COALESCE((SELECT MAX({_q(pk)}) FROM {tabla}), 0) + 1, false)")


def asegurar_telefono_texto(db, alias):
    """Si contactos.telefono es numérico (integer no alcanza para 10 dígitos: 'fuera de rango'),
    la convierte a texto. Los teléfonos ya guardados se conservan."""
    col = alias.get("contactos", {}).get("telefono", "telefono")
    fila, _ = db.ejecutar(
        "SELECT data_type FROM information_schema.columns "
        "WHERE table_schema = %s AND table_name = 'contactos' AND column_name = %s",
        (db.esquema, col), retornar="uno")
    if fila and fila[0] in ("smallint", "integer", "bigint", "numeric", "real", "double precision"):
        tabla = f"{_q(db.esquema)}.{_q('contactos')}"
        db.ejecutar(f"ALTER TABLE {tabla} ALTER COLUMN {_q(col)} TYPE VARCHAR(20) USING {_q(col)}::text")


def construir_modelos_postgres(db):
    alias = detectar_alias(db)
    asegurar_autoincremento(db, alias)
    asegurar_telefono_texto(db, alias)
    modelos = {clave: ModeloPostgres(db, entidad, alias.get(clave))
               for clave, entidad in ESQUEMAS.items()}
    modelos["cuentas"] = ModeloPostgres(db, ESQUEMA_CUENTAS)
    todos = list(modelos.values())
    for modelo in todos:
        modelo.hermanos = todos
    return modelos
