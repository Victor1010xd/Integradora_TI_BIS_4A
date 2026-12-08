"""
user_model.py  (MODEL de acceso)
Cifrado de contraseñas y consultas de cuentas sobre los modelos de la app
(usuarios, contactos, roles, cuentas). La contraseña se guarda con PBKDF2-SHA256 y sal
aleatoria; nunca en texto plano.
"""
import hashlib
import hmac
import os

from Models.modelos import ModeloError

ITERACIONES = 200_000


def hashear(password):
    sal = os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), sal, ITERACIONES)
    return f"pbkdf2_sha256${ITERACIONES}${sal.hex()}${h.hex()}"


def verificar(password, almacenado):
    try:
        _, iteraciones, sal, esperado = almacenado.split("$")
        h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(sal), int(iteraciones))
        return hmac.compare_digest(h.hex(), esperado)
    except (ValueError, AttributeError):
        return False


HASH_FALSO = hashear("relleno")      # "correo inexistente" tarda lo mismo que "contraseña incorrecta"


class UserModel:
    def __init__(self, modelos):
        self.m = modelos

    def ids_por_correo(self, email):
        email = email.strip().lower()
        return [c["id_usuario_fk"] for c in self.m["contactos"].listar()
                if (c.get("email") or "").lower() == email]

    def hash_de(self, id_usuario):
        for c in self.m["cuentas"].listar():
            if c["id_usuario_fk"] == id_usuario:
                return c["password_hash"]
        return None

    def usuario(self, id_usuario):
        return self.m["usuarios"].obtener(id_usuario)

    def rol_de(self, id_usuario):
        """'supervisor' si tiene ese rol; si no, el primero que tenga (o 'conductor')."""
        roles = [r["rol"] for r in self.m["roles"].listar() if r["id_usuario_fk"] == id_usuario]
        return "supervisor" if "supervisor" in roles else (roles[0] if roles else "conductor")

    def crear_cuenta(self, datos, rol, password_hash):
        """Crea usuario + rol + contacto + cuenta. Si algo falla, deshace lo ya creado."""
        creados = []
        try:
            uid = self.m["usuarios"].crear({
                "nombres": datos["nombres"], "apellido1": datos["apellido1"],
                "apellido2": datos["apellido2"], "estatus": "habilitado"})
            creados.append(("usuarios", uid))
            # El contador de ID se reinicia al borrar, así que un ID puede reutilizarse:
            # cualquier cuenta vieja con ese ID no debe heredarla el usuario nuevo.
            for vieja in self.m["cuentas"].listar():
                if vieja["id_usuario_fk"] == uid:
                    self.m["cuentas"].eliminar(vieja["id_cuenta"])
            for tabla, fila in (
                ("roles", {"rol": rol, "rol_descripcion": None, "id_usuario_fk": uid}),
                ("contactos", {"telefono": datos["telefono"], "email": datos["email"], "id_usuario_fk": uid}),
                ("cuentas", {"id_usuario_fk": uid, "password_hash": password_hash}),
            ):
                creados.append((tabla, self.m[tabla].crear(fila)))
            return uid
        except ModeloError:
            for tabla, id_ in reversed(creados):
                try:
                    self.m[tabla].eliminar(id_)
                except ModeloError:
                    pass
            raise
