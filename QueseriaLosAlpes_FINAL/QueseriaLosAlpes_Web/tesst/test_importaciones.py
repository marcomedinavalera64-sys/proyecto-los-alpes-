
import importlib
import pytest

# Módulos principales de la capa de modelos
MODULOS = [
    "modelos.algoritmos",
    "modelos.base_datos",
    "modelos.persistencia",
    "modelos.queseria",
    "modelos.usuarios",
    "modelos.validaciones",
]

@pytest.mark.parametrize("modulo", MODULOS)
def test_importacion_modulos(modulo):
    """Comprueba que cada módulo pueda importarse."""
    resultado = importlib.import_module(modulo)
    assert resultado is not None
