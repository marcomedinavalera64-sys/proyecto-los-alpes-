"""Punto de entrada de la versión de escritorio (Tkinter).

Ejecutar:  python escritorio.py
Usa la misma base de datos (datos/queseria.db) que la versión web.
"""
from config import CARPETA_DATOS
from controladores.eventos import ControladorEscritorio
from modelos.queseria import Queseria
from vistas.ventana_tk import Aplicacion


def main():
    controlador = ControladorEscritorio(Queseria(CARPETA_DATOS))
    Aplicacion(controlador).mainloop()     # bucle de espera de eventos


if __name__ == "__main__":
    main()
