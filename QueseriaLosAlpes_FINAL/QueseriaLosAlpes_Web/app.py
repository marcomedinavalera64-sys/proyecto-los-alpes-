"""Punto de entrada de la versión web (Flask). Ejecutar: py app.py"""
import os

from flask import Flask

from config import CARPETA_DATOS
from controladores.rutas import formato_kilos, formato_soles, rutas


def crear_app(carpeta_datos=CARPETA_DATOS):
    app = Flask(__name__, template_folder="vistas/templates", static_folder="vistas/static")
    app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))
    app.config["CARPETA_DATOS"] = carpeta_datos
    app.jinja_env.filters["soles"] = formato_soles
    app.jinja_env.filters["kilos"] = formato_kilos
    app.register_blueprint(rutas)
    return app


if __name__ == "__main__":
    crear_app().run(host="127.0.0.1", port=5000, debug=False)
