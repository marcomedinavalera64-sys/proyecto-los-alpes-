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

# FUNCIÓN PARA REGISTRAR UN PEDIDO
def registrar_pedido():
    print("\n--- REGISTRO DE PEDIDO ---")

    cliente = input("Nombre del cliente: ").strip()

    if len(cliente) < 2:
        print("Error: Ingrese un nombre válido.")
        return

    canal = input(
        "Canal de atención (Presencial/Telefónico): "
    ).strip()

    if canal.lower() not in ["presencial", "telefónico", "telefonico"]:
        print("Error: Canal de atención no válido.")
        return

    mostrar_productos()

    try:
        opcion = int(input("Seleccione un producto: "))

        if opcion < 1 or opcion > len(productos):
            print("Error: Producto no válido.")
            return

        indice = opcion - 1

        cantidad = float(
            input("Cantidad solicitada en kg: ")
        )

        if cantidad <= 0:
            print("Error: La cantidad debe ser mayor a cero.")
            return

        if cantidad > stock[indice]:
            print("Error: Stock insuficiente.")
            print(
                f"Disponible: {stock[indice]:.2f} kg"
            )
            return

        # CALCULAR EL IMPORTE
        total = cantidad * precios[indice]

        # GENERAR CÓDIGO CONSECUTIVO
        codigo = f"PED-{len(pedidos) + 1:06d}"

        # GUARDAR EL PEDIDO EN UNA LISTA
        pedido = {
            "codigo": codigo,
            "cliente": cliente,
            "canal": canal,
            "producto": productos[indice],
            "cantidad": cantidad,
            "precio": precios[indice],
            "total": total
        }

        pedidos.append(pedido)

        # ACTUALIZAR INVENTARIO
        stock[indice] -= cantidad

        print("\n¡PEDIDO REGISTRADO CORRECTAMENTE!")
        print(f"Código: {codigo}")
        print(f"Cliente: {cliente}")
        print(f"Producto: {productos[indice]}")
        print(f"Cantidad: {cantidad:.2f} kg")
        print(f"Total: S/ {total:.2f}")

    except ValueError:
        print("Error: Debe ingresar valores numéricos válidos.")


# FUNCIÓN DE BÚSQUEDA SECUENCIAL
def buscar_pedido():
    print("\n--- BUSCAR PEDIDO ---")

codigo = input(
    "Ingrese el código del pedido: "
).strip().upper().replace(" ", "")

    encontrado = False

    for pedido in pedidos:
        if pedido["codigo"] == codigo:
            print("\nPEDIDO ENCONTRADO")
            print(f"Código: {pedido['codigo']}")
            print(f"Cliente: {pedido['cliente']}")
            print(f"Canal: {pedido['canal']}")
            print(f"Producto: {pedido['producto']}")
            print(f"Cantidad: {pedido['cantidad']:.2f} kg")
            print(f"Total: S/ {pedido['total']:.2f}")

            encontrado = True
            break

    if not encontrado:
        print("No se encontró el pedido solicitado.")

