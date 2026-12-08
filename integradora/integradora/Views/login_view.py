"""
login_view.py  (VIEW de acceso)
Pantalla de inicio de sesión y de registro (usuario + rol) con el mismo tema oscuro de la app.
Solo dibuja y recoge datos; las reglas las decide Controller/auth_controller.py.
"""
import math
import tkinter as tk
from tkinter import ttk

from Controller.auth_controller import ErrorAcceso
from Models.esquema import ROLES_VALIDOS
from Views.estilo import (FONDO, PANEL, PANEL2, BORDE, TEXTO, MUTED, ACENTO, VERDE, ROJO,
                          FUENTE, Boton, entrada, Franja)


class PantallaAcceso(tk.Frame):
    """Se coloca encima de toda la ventana hasta que alguien inicia sesión."""

    def __init__(self, master, auth, al_entrar):
        super().__init__(master, bg=FONDO)
        self.auth, self.al_entrar = auth, al_entrar

        centro = tk.Frame(self, bg=FONDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")
        logo = tk.Canvas(centro, width=64, height=64, bg=FONDO, highlightthickness=0)
        logo.pack()
        pts = [(32 + 29 * math.cos(math.radians(60 * i - 90)), 32 + 29 * math.sin(math.radians(60 * i - 90)))
               for i in range(6)]
        logo.create_polygon(pts, fill=PANEL2, outline=ACENTO, width=2)
        logo.create_text(32, 32, text="YC", fill=ACENTO, font=(FUENTE, 15, "bold"))
        tk.Label(centro, text="YARD CONSOLE", font=(FUENTE, 20, "bold"), bg=FONDO, fg=TEXTO).pack(pady=(8, 0))
        tk.Label(centro, text="Control de almacén y repartidores", font=(FUENTE, 10),
                 bg=FONDO, fg=MUTED).pack()

        tarjeta = tk.Frame(centro, bg=PANEL, highlightbackground=BORDE, highlightthickness=1)
        tarjeta.pack(pady=(22, 0))
        Franja(tarjeta).pack(fill="x")
        self.cuerpo = tk.Frame(tarjeta, bg=PANEL, padx=38, pady=28)
        self.cuerpo.pack()
        self.mostrar_login()

    # ------------------------------------------------------------ utilidades
    def _limpiar(self):
        for w in self.cuerpo.winfo_children():
            w.destroy()

    def _campo(self, padre, etiqueta, variable, oculto=False, ancho=34, **grid):
        """Etiqueta + caja de texto en un mismo bloque. Devuelve (bloque, entrada)."""
        bloque = tk.Frame(padre, bg=PANEL)
        tk.Label(bloque, text=etiqueta, font=(FUENTE, 8, "bold"), bg=PANEL, fg=MUTED).pack(anchor="w")
        caja = entrada(bloque, variable, ancho)
        if oculto:
            caja.config(show="•")
        caja.pack(fill="x", ipady=4, pady=(3, 0))
        return bloque, caja

    def _mensaje(self, padre, texto="", color=ROJO, ancho=300):
        self.lbl_msg = tk.Label(padre, text=texto, font=(FUENTE, 9), bg=PANEL, fg=color,
                                wraplength=ancho, justify="left")
        return self.lbl_msg

    def _aviso(self, texto, color=ROJO):
        self.lbl_msg.config(text=texto, fg=color)

    def _enlace(self, padre, texto, comando):
        e = tk.Label(padre, text=texto, font=(FUENTE, 9, "underline"), bg=PANEL, fg=ACENTO, cursor="hand2")
        e.bind("<Button-1>", lambda _e: comando())
        return e

    # ---------------------------------------------------------- iniciar sesión
    def mostrar_login(self, correo="", aviso="", color=VERDE):
        self._limpiar()
        c = self.cuerpo
        self.v_correo, self.v_clave = tk.StringVar(value=correo), tk.StringVar()
        tk.Label(c, text="Iniciar sesión", font=(FUENTE, 16, "bold"), bg=PANEL, fg=TEXTO).pack(anchor="w")
        tk.Label(c, text="Entra con tu correo registrado", font=(FUENTE, 9), bg=PANEL, fg=MUTED
                 ).pack(anchor="w", pady=(0, 16))
        b1, e1 = self._campo(c, "CORREO ELECTRÓNICO", self.v_correo)
        b1.pack(fill="x", pady=(0, 12))
        b2, e2 = self._campo(c, "CONTRASEÑA", self.v_clave, oculto=True)
        b2.pack(fill="x")
        self._mensaje(c, aviso, color).pack(anchor="w", pady=(10, 4))
        Boton(c, "Entrar", self._entrar).pack(fill="x", pady=(4, 12))
        fila = tk.Frame(c, bg=PANEL)
        fila.pack()
        tk.Label(fila, text="¿Aún no tienes cuenta? ", font=(FUENTE, 9), bg=PANEL, fg=MUTED).pack(side="left")
        self._enlace(fila, "Regístrate", self.mostrar_registro).pack(side="left")
        for caja in (e1, e2):
            caja.bind("<Return>", lambda _e: self._entrar())
        (e2 if correo else e1).focus_set()

    def _entrar(self):
        try:
            usuario = self.auth.iniciar_sesion(self.v_correo.get(), self.v_clave.get())
        except ErrorAcceso as e:
            self.v_clave.set("")
            return self._aviso(str(e))
        self.v_clave.set("")
        self.al_entrar(usuario)

    # ---------------------------------------------------------------- registro
    def mostrar_registro(self):
        self._limpiar()
        c = self.cuerpo
        v = {k: tk.StringVar() for k in ("nombres", "apellido1", "apellido2", "email", "telefono",
                                         "rol", "codigo", "clave", "confirmar")}
        v["rol"].set(ROLES_VALIDOS[0])
        self.v_reg = v
        tk.Label(c, text="Crear cuenta", font=(FUENTE, 16, "bold"), bg=PANEL, fg=TEXTO).pack(anchor="w")
        tk.Label(c, text="Registra tu usuario y tu rol", font=(FUENTE, 9), bg=PANEL, fg=MUTED
                 ).pack(anchor="w", pady=(0, 14))

        rejilla = tk.Frame(c, bg=PANEL)
        rejilla.pack()
        campos = [
            ("NOMBRE(S) *", "nombres", False), ("PRIMER APELLIDO *", "apellido1", False),
            ("SEGUNDO APELLIDO", "apellido2", False), None,
            ("CORREO ELECTRÓNICO *", "email", False), ("TELÉFONO (10 DÍGITOS) *", "telefono", False),
        ]
        primeras = []
        for i, campo in enumerate(campos):
            if campo is None:                       # el rol es una lista desplegable
                bloque = tk.Frame(rejilla, bg=PANEL)
                tk.Label(bloque, text="ROL *", font=(FUENTE, 8, "bold"), bg=PANEL, fg=MUTED).pack(anchor="w")
                combo = ttk.Combobox(bloque, textvariable=v["rol"], values=list(ROLES_VALIDOS),
                                     state="readonly", width=31)
                combo.pack(fill="x", ipady=3, pady=(3, 0))
                combo.bind("<<ComboboxSelected>>", lambda _e: self._cambio_rol())
            else:
                etiqueta, clave, _ = campo
                bloque, caja = self._campo(rejilla, etiqueta, v[clave], ancho=30)
                primeras.append(caja)
            bloque.grid(row=i // 2, column=i % 2, padx=8, pady=6, sticky="ew")

        self.bloque_codigo, caja_codigo = self._campo(rejilla, "CÓDIGO DE SUPERVISOR *", v["codigo"],
                                                      oculto=True, ancho=30)
        self.bloque_codigo.grid(row=3, column=0, columnspan=2, padx=8, pady=6, sticky="ew")
        b1, e1 = self._campo(rejilla, "CONTRASEÑA * (mínimo 8)", v["clave"], oculto=True, ancho=30)
        b1.grid(row=4, column=0, padx=8, pady=6, sticky="ew")
        b2, e2 = self._campo(rejilla, "CONFIRMAR CONTRASEÑA *", v["confirmar"], oculto=True, ancho=30)
        b2.grid(row=4, column=1, padx=8, pady=6, sticky="ew")
        self._cambio_rol()

        self._mensaje(c, ancho=520).pack(anchor="w", pady=(8, 4), padx=8)
        botones = tk.Frame(c, bg=PANEL)
        botones.pack(fill="x", padx=8, pady=(4, 10))
        Boton(botones, "Crear cuenta", self._registrar).pack(side="left")
        self._enlace(botones, "Ya tengo cuenta", self.mostrar_login).pack(side="right")
        for caja in primeras + [caja_codigo, e1, e2]:
            caja.bind("<Return>", lambda _e: self._registrar())
        primeras[0].focus_set()

    def _cambio_rol(self):
        """El código solo se pide a quien se registra como supervisor."""
        if self.v_reg["rol"].get() == "supervisor":
            self.bloque_codigo.grid()
        else:
            self.bloque_codigo.grid_remove()
            self.v_reg["codigo"].set("")

    def _registrar(self):
        v = {k: x.get() for k, x in self.v_reg.items()}
        try:
            correo = self.auth.registrar(v["nombres"], v["apellido1"], v["apellido2"], v["email"],
                                         v["telefono"], v["rol"], v["clave"], v["confirmar"], v["codigo"])
        except ErrorAcceso as e:
            return self._aviso(str(e))
        self.mostrar_login(correo, "Cuenta creada. Ya puedes iniciar sesión.", VERDE)
