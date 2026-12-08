"""
estilo.py
Colores, fuente y widgets base compartidos por todas las pantallas (tema oscuro).
"""
import tkinter as tk
from tkinter import ttk

FONDO = "#0A0E1A"      # fondo general
PANEL = "#111827"      # paneles / tablas
PANEL2 = "#1A2338"     # elementos elevados
BORDE = "#27324D"
TEXTO = "#E7ECF6"
MUTED = "#8793AE"
ACENTO = "#22D3EE"     # cian
ACENTO2 = "#8B5CF6"    # violeta
VERDE = "#34D399"
AMBAR = "#FBBF24"
ROJO = "#F43F5E"
GRIS_AZUL = "#7C89A6"
SELEC = "#1D2B4F"
FUENTE = "Segoe UI"


def mezclar(c1, c2, t):
    """Mezcla dos colores #RRGGBB (t=0 -> c1, t=1 -> c2)."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Boton(tk.Label):
    ESTILOS = {"primario": (ACENTO, FONDO), "secundario": (PANEL2, TEXTO),
               "peligro": (ROJO, "#FFFFFF"), "exito": (VERDE, FONDO)}

    def __init__(self, master, texto, comando, estilo="primario", **kw):
        bg, fg = self.ESTILOS[estilo]
        super().__init__(master, text=texto, bg=bg, fg=fg, font=(FUENTE, 10, "bold"),
                         padx=16, pady=8, cursor="hand2", **kw)
        self._bg, self._hover = bg, mezclar(bg, "#FFFFFF", 0.2)
        self.bind("<Enter>", lambda _e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda _e: self.config(bg=self._bg))
        self.bind("<ButtonRelease-1>", lambda e: comando() if 0 <= e.x < self.winfo_width()
                  and 0 <= e.y < self.winfo_height() else None)


def entrada(master, var, ancho=30):
    return tk.Entry(master, textvariable=var, font=(FUENTE, 10), width=ancho, bg=PANEL2, fg=TEXTO,
                    insertbackground=ACENTO, relief="flat", highlightthickness=1,
                    highlightbackground=BORDE, highlightcolor=ACENTO)


class Franja(tk.Canvas):
    """Línea fina con degradado cian -> violeta."""

    def __init__(self, master, alto=3):
        super().__init__(master, height=alto, bg=FONDO, highlightthickness=0, bd=0)
        self.bind("<Configure>", self._dibujar)

    def _dibujar(self, _e=None):
        self.delete("all")
        w, h, n = self.winfo_width(), int(self["height"]), 160
        for i in range(n):
            self.create_rectangle(w * i / n, 0, w * (i + 1) / n + 1, h,
                                  fill=mezclar(ACENTO, ACENTO2, i / (n - 1)), width=0)


# ---------------------------------------------------------------- modo claro / oscuro
# Las constantes de arriba son el tema OSCURO por defecto (no cambian; el login las usa tal cual).
# P guarda la paleta activa de la ventana principal y alternar_tema() recolorea sus widgets.
OSCURO = dict(FONDO=FONDO, PANEL=PANEL, PANEL2=PANEL2, BORDE=BORDE, TEXTO=TEXTO, MUTED=MUTED,
              ACENTO=ACENTO, ACENTO2=ACENTO2, VERDE=VERDE, AMBAR=AMBAR, ROJO=ROJO,
              GRIS_AZUL=GRIS_AZUL, SELEC=SELEC, TXT_MENU="#B6C0D6")
CLARO = dict(FONDO="#F1F4F9", PANEL="#FDFEFF", PANEL2="#E6ECF5", BORDE="#C9D3E3", TEXTO="#1A2233",
             MUTED="#5A6682", ACENTO="#0E7490", ACENTO2="#7C3AED", VERDE="#059669", AMBAR="#B45309",
             ROJO="#E11D48", GRIS_AZUL="#64748B", SELEC="#CFE0F7", TXT_MENU="#3F4B66")


class _Paleta:
    pass


P = _Paleta()          # paleta activa
P.__dict__.update(OSCURO)
P.claro = False

_OPCIONES = ("background", "foreground", "highlightbackground", "highlightcolor", "insertbackground",
             "activebackground", "activeforeground", "selectbackground", "selectforeground",
             "disabledforeground", "troughcolor")


def _mapa(desde, hacia):
    return {desde[k].upper(): hacia[k] for k in desde}


def convertir(color, desde=OSCURO, hacia=None):
    """Traduce un color de la paleta `desde` a la paleta `hacia` (por defecto, la activa)."""
    hacia = hacia or (CLARO if P.claro else OSCURO)
    return _mapa(desde, hacia).get(str(color).upper(), color)


def recolorear(raiz, desde, hacia, omitir=()):
    """Cambia, en `raiz` y todo lo que contiene, los colores de la paleta `desde` a la `hacia`."""
    mapa = _mapa(desde, hacia)

    def cv(c):
        return mapa.get(str(c).upper(), c)

    def rec(w):
        if any(w is o for o in omitir):
            return
        if isinstance(w, ttk.Widget):
            if isinstance(w, ttk.Combobox):      # lista desplegable (widget tk interno)
                try:
                    lista = w.tk.call("ttk::combobox::PopdownWindow", str(w)) + ".f.l"
                    w.tk.call(lista, "configure", "-background", hacia["PANEL2"], "-foreground",
                              hacia["TEXTO"], "-selectbackground", hacia["ACENTO"],
                              "-selectforeground", hacia["FONDO"])
                except tk.TclError:
                    pass
        else:
            try:
                claves = w.keys()
            except tk.TclError:
                claves = ()
            for o in _OPCIONES:
                if o in claves:
                    try:
                        nuevo = cv(w.cget(o))
                        if nuevo != w.cget(o):
                            w.configure(**{o: nuevo})
                    except tk.TclError:
                        pass
            if isinstance(w, tk.Canvas):
                for item in w.find_all():
                    for o in ("fill", "outline"):
                        try:
                            actual = w.itemcget(item, o)
                            if actual and cv(actual) != actual:
                                w.itemconfigure(item, **{o: cv(actual)})
                        except tk.TclError:
                            pass
            if isinstance(w, Boton):
                w._bg = cv(w._bg)
                w._hover = mezclar(w._bg, "#FFFFFF", 0.2)
                w.config(bg=w._bg)
        for hijo in w.winfo_children():
            rec(hijo)

    rec(raiz)


def _hooks(w):
    """Widgets con método `retema()` recalculan sus colores mezclados con la paleta ya activa."""
    gancho = getattr(w, "retema", None)
    if callable(gancho):
        gancho()
    for hijo in w.winfo_children():
        _hooks(hijo)


def adaptar(raiz):
    """Para ventanas nuevas (nacen oscuras): las pasa a la paleta activa."""
    if P.claro:
        recolorear(raiz, OSCURO, CLARO)
    _hooks(raiz)


def alternar_tema(raiz, omitir=()):
    """Cambia entre oscuro y claro. `omitir`: widgets que no deben cambiar (el login)."""
    desde, hacia = (CLARO, OSCURO) if P.claro else (OSCURO, CLARO)
    recolorear(raiz, desde, hacia, omitir)
    P.__dict__.update(hacia)
    P.claro = hacia is CLARO
    _hooks(raiz)
    return P.claro
