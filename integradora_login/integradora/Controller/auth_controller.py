"""
auth_controller.py  (CONTROLLER de acceso)
Valida lo que escribe la persona y decide si puede entrar o registrarse.
No dibuja nada (eso es de Views/login_view.py).
"""
import hmac

from Models import esquema
from Models.modelos import ModeloError
from Models.user_model import UserModel, hashear, verificar, HASH_FALSO

CLAVE_MINIMA = 8


class ErrorAcceso(Exception):
    """Mensaje listo para mostrarse en la pantalla de acceso."""


class AuthController:
    def __init__(self, modelos, codigo_supervisor):
        self.modelo = UserModel(modelos)
        self.codigo_supervisor = codigo_supervisor

    # ------------------------------------------------------------ entrar
    def iniciar_sesion(self, email, password):
        """Devuelve {"id_usuario", "nombre", "email", "rol"} o lanza ErrorAcceso."""
        if not email.strip() or not password:
            raise ErrorAcceso("Escribe tu correo y tu contraseña.")
        try:
            uid = self._verificar_clave(email, password)
            if uid is None:
                raise ErrorAcceso("Correo o contraseña incorrectos.")
            usuario = self.modelo.usuario(uid)
            if not usuario or usuario.get("estatus") == "deshabilitado":
                raise ErrorAcceso("Tu cuenta está deshabilitada. Habla con un supervisor.")
            rol = self.modelo.rol_de(uid)
        except ModeloError as e:
            raise ErrorAcceso(f"No fue posible consultar la base de datos: {e}")
        nombre = " ".join(p for p in (usuario["nombres"], usuario["apellido1"]) if p)
        return {"id_usuario": uid, "nombre": nombre, "email": email.strip().lower(), "rol": rol}

    def _verificar_clave(self, email, password):
        for uid in self.modelo.ids_por_correo(email):
            almacenado = self.modelo.hash_de(uid)
            if almacenado and verificar(password, almacenado):
                return uid
        verificar(password, HASH_FALSO)
        return None

    # ---------------------------------------------------------- registro
    def registrar(self, nombres, apellido1, apellido2, email, telefono, rol, password, confirmar, codigo=""):
        """Registra usuario + rol + contacto + cuenta. Devuelve el correo normalizado."""
        if not all(x.strip() for x in (nombres, apellido1, email, telefono)) or not password:
            raise ErrorAcceso("Completa todos los campos obligatorios.")
        try:
            datos = {
                "nombres": esquema.texto(100)(nombres),
                "apellido1": esquema.texto(100)(apellido1),
                "apellido2": esquema.texto(100)(apellido2) or None,
                "email": esquema.correo(email),
                "telefono": esquema.telefono(telefono),
            }
            rol = esquema.rol(rol)
        except ValueError as e:
            raise ErrorAcceso(str(e).capitalize() + ".")
        if rol == "supervisor" and not hmac.compare_digest(
                codigo.strip().encode(), self.codigo_supervisor.encode()):
            raise ErrorAcceso("El código de supervisor no es correcto.")
        if len(password) < CLAVE_MINIMA:
            raise ErrorAcceso(f"La contraseña debe tener al menos {CLAVE_MINIMA} caracteres.")
        if password != confirmar:
            raise ErrorAcceso("Las contraseñas no coinciden.")
        try:
            if self.modelo.ids_por_correo(datos["email"]):
                raise ErrorAcceso("Ya existe una cuenta con ese correo.")
            self.modelo.crear_cuenta(datos, rol, hashear(password))
        except ModeloError as e:
            raise ErrorAcceso(f"No fue posible registrar la cuenta: {e}")
        return datos["email"]
