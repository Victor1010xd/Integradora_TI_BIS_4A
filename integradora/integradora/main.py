"""
main.py
Punto de entrada de YARD CONSOLE.
    python main.py              -> interfaz gráfica (Tkinter, tema oscuro)
    python main.py --consola    -> versión de consola original

Une Model + View + Controller. Todos los datos viven en PostgreSQL (Models/fabrica.py; configuración en Controller/config.py).
"""
import sys

from Models.esquema import ESQUEMAS
from Models.fabrica import construir_modelos
from Models.modelos import ModeloError
from Views.vistas import Vista, VistaPrincipal
from Controller.controladores import CONTROLADORES, ControladorPrincipal


def construir_aplicacion():
    # ---- MODELS: PostgreSQL (ver Models/fabrica.py). Sin conexión la app no arranca ----
    modelos = construir_modelos()
    print("Base de datos: PostgreSQL")

    # ---- VIEW + CONTROLLER por cada tabla ----
    controladores = {}
    opciones = []
    for numero, clave in enumerate(ESQUEMAS, start=1):
        entidad = ESQUEMAS[clave]
        vista = Vista(entidad)
        controladores[str(numero)] = CONTROLADORES[clave](entidad, modelos[clave], vista)
        opciones.append((numero, entidad.titulo))

    vista_principal = VistaPrincipal("YARD CONSOLE", opciones)
    return ControladorPrincipal(vista_principal, controladores)


if __name__ == "__main__":
    try:
        if "--consola" in sys.argv:
            construir_aplicacion().ejecutar()
        else:
            from Views.gui import App
            App().mainloop()
    except ModeloError as e:
        sys.exit(f"Sin conexión a PostgreSQL: {e}")
