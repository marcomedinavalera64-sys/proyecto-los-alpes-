from config import CANALES
from modelos.validaciones import ErrorValidacion, normalizar_codigo


class ControladorEscritorio:
    def __init__(self, tienda):
        self.tienda = tienda        # el modelo: única fuente de datos
        self.usuario = None         # quién inició sesión

    # ----- Inicio de sesión -----
    def hay_usuarios(self):
        return self.tienda.hay_usuarios()

    def al_iniciar_sesion(self, usuario, clave):
        self.usuario = self.tienda.iniciar_sesion(usuario, clave)
        return f"Bienvenido, {self.usuario}."

    def al_crear_primer_usuario(self, usuario, clave, repetida):
        self.usuario = self.tienda.crear_usuario(usuario, clave, repetida, creado_por="sistema")
        return f"Usuario «{self.usuario}» creado."

    # ----- Datos para llenar los controles -----
    def canales(self):
        return list(CANALES)

    def opciones_producto(self):
        """Texto de cada opción del ComboBox, p. ej. «1 · Queso fresco (S/ 18.00 el kg)»."""
        return [f"{p['id']} · {p['nombre']} (S/ {p['precio']:.2f} el kg)"
                for p in self.tienda.listar_productos()]

    @staticmethod
    def id_de_opcion(opcion):
        """Saca el número de producto del texto elegido en el ComboBox."""
        texto = opcion.split("·")[0].strip()
        if not texto.isdigit():
            raise ErrorValidacion("Elige un producto de la lista.")
        return int(texto)

    def opcion_de_producto(self, producto_id):
        for opcion in self.opciones_producto():
            if self.id_de_opcion(opcion) == producto_id:
                return opcion
        return ""

    @staticmethod
    def _fila_pedido(p):
        return (p["codigo"], p["cliente"], p["canal"], p["producto"],
                f"{p['cantidad']:g}", f"S/ {p['total']:.2f}", p["estado"])

    def filas_tabla(self, texto_cliente="", criterio="codigo"):
        """Filas listas para mostrar en la tabla (lista de tuplas de texto)."""
        pedidos = self.tienda.listar_ordenado(criterio, texto_cliente)
        return [self._fila_pedido(p) for p in pedidos]

    def al_ordenar(self, criterio):
        """Ordena por código, cliente o total. Devuelve (filas, mensaje)."""
        nombres = {"codigo": "código", "cliente": "cliente (A-Z)", "total": "total (mayor primero)"}
        return self.filas_tabla(criterio=criterio), f"Ordenado por {nombres[criterio]}."

    # ----- Otras pestañas: cada una pide sus filas al modelo -----
    def texto_resumen(self):
        r = self.tienda.resumen()
        return (f"Pedidos: {r['pedidos']}   Pendientes: {r['pendientes']}   "
                f"Kg vendidos: {r['kg_vendidos']:g}   Ingresos: S/ {r['ingresos']:.2f}")

    def filas_inventario(self):
        return [(p["id"], p["nombre"], f"S/ {p['precio']:.2f}", f"{p['stock']:g}")
                for p in self.tienda.listar_productos()]

    def al_reponer(self, opcion_producto, cantidad):
        producto = self.tienda.reponer_stock(self.id_de_opcion(opcion_producto),
                                             cantidad, self.usuario)
        return f"Stock de {producto['nombre']}: {producto['stock']:g} kg."

    def filas_cola(self):
        """Pendientes en orden de llegada (cola FIFO): el primero es el siguiente."""
        return [(n, p["codigo"], p["cliente"], p["producto"], f"{p['cantidad']:g}")
                for n, p in enumerate(self.tienda.cola_de_atencion(), start=1)]

    def filas_auditoria(self):
        return [(e["fecha"], e["usuario"], e["accion"], e["detalle"])
                for e in self.tienda.historial_reciente(100)]

    def filas_usuarios(self):
        return [(u["usuario"], u["creado"]) for u in self.tienda.listar_usuarios()]

    def al_crear_usuario(self, nuevo, clave, repetida):
        nuevo = self.tienda.crear_usuario(nuevo, clave, repetida, self.usuario)
        return f"Usuario «{nuevo}» creado."

    def al_exportar(self, formato):
        ruta = self.tienda.exportar(formato)
        self.tienda.auditar(self.usuario, "Exportar", formato.upper())
        return f"Archivo guardado en:\n{ruta}"

    def texto_analisis(self):
        """Pedidos por producto y canal (matriz de 2 dimensiones, sesiones 3.1 y 4.3)."""
        productos, canales, matriz = self.tienda.matriz_producto_canal()
        ancho = max(len(nombre) for nombre in productos) + 2
        lineas = ["Pedidos por producto y canal:",
                  " " * ancho + "".join(f"{canal:>12}" for canal in canales)]
        for i, nombre in enumerate(productos):
            lineas.append(f"{nombre:<{ancho}}" + "".join(f"{cuenta:>12}" for cuenta in matriz[i]))
        return "\n".join(lineas)

    def datos_de_pedido(self, codigo):
        """Datos de un pedido para rellenar el formulario al seleccionar una fila."""
        pedido = self.tienda.buscar_por_codigo(normalizar_codigo(codigo))
        if pedido is None:
            raise ErrorValidacion("No existe un pedido con ese código.")
        return {"cliente": pedido["cliente"], "canal": pedido["canal"],
                "producto": self.opcion_de_producto(pedido["producto_id"]),
                "cantidad": f"{pedido['cantidad']:g}"}

    # Handlers de los botones 
    def al_registrar(self, cliente, canal, opcion_producto, cantidad):
        pedido = self.tienda.registrar_pedido(
            cliente, canal, self.id_de_opcion(opcion_producto), cantidad, self.usuario)
        return f"Pedido {pedido['codigo']} registrado correctamente."

    def al_modificar(self, codigo, cliente, canal, opcion_producto, cantidad):
        self._exigir_seleccion(codigo)
        pedido = self.tienda.modificar_pedido(
            codigo, cliente, canal, self.id_de_opcion(opcion_producto), cantidad, self.usuario)
        return f"Pedido {pedido['codigo']} modificado."

    def al_eliminar(self, codigo):
        self._exigir_seleccion(codigo)
        self.tienda.eliminar_pedido(codigo, self.usuario)
        return f"Pedido {codigo} eliminado."

    def al_entregar_siguiente(self):
        pedido = self.tienda.atender_siguiente(self.usuario)
        return f"Entregado {pedido['codigo']} a {pedido['cliente']}."

    def al_buscar(self, texto):
        if not texto.strip():
            raise ErrorValidacion("Escribe el nombre del cliente que buscas.")
        self.tienda.auditar(self.usuario, "Buscar", f"Cliente: {texto.strip()}")
        return self.filas_tabla(texto)

    @staticmethod
    def _exigir_seleccion(codigo):
        if not codigo:
            raise ErrorValidacion("Primero selecciona un pedido de la tabla.")
