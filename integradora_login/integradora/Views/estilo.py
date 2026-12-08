"""
estilo.py
Colores, fuente y widgets base compartidos por todas las pantallas (tema oscuro).
"""
import tkinter as tk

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
