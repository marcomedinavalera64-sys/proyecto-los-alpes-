# =====================================================
# SISTEMA DE PEDIDOS - QUESERÍA LOS ALPES
# Curso: Fundamentos de Programación
# Proyecto académico - Examen parcial
# =====================================================

# LISTAS PARA EL CATÁLOGO DE PRODUCTOS
productos = [
    "Queso fresco",
    "Queso mantecoso",
    "Queso suizo",
    "Mantequilla"
]

precios = [18.0, 22.0, 28.0, 25.0]
stock = [20.0, 15.0, 12.0, 25.0]

# LISTA DONDE SE ALMACENAN LOS PEDIDOS
pedidos = []


# FUNCIÓN PARA MOSTRAR EL MENÚ PRINCIPAL
def mostrar_menu():
    print("\n" + "=" * 50)
    print("       QUESERÍA LOS ALPES - CAJAMARCA")
    print("       SISTEMA DE PEDIDOS E INVENTARIO")
    print("=" * 50)
    print("1. Registrar nuevo pedido")
    print("2. Buscar pedido por código")
    print("3. Listar pedidos ordenados")
    print("4. Consultar inventario disponible")
    print("5. Consultar resumen de pedidos")
    print("0. Salir del sistema")
    print("=" * 50)


# FUNCIÓN PARA MOSTRAR EL CATÁLOGO
def mostrar_productos():
    print("\n--- CATÁLOGO DE PRODUCTOS ---")
    print(f"{'N°':<5}{'PRODUCTO':<22}{'PRECIO/KG':<13}{'STOCK'}")
    print("-" * 55)

    for i in range(len(productos)):
        print(
            f"{i + 1:<5}"
            f"{productos[i]:<22}"
            f"S/ {precios[i]:<10.2f}"
            f"{stock[i]:.2f} kg"
        )

    print("-" * 55)
