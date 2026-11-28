import os
from datetime import datetime

from config import (ARCHIVO_BASE_DATOS, ARCHIVO_REPORTE_CSV, ARCHIVO_REPORTE_PDF,
                    ARCHIVO_REPORTE_TXT, ARCHIVO_RESPALDO_BIN, ARCHIVO_RESPALDO_JSON,
                    CANALES, ESTADO_ENTREGADO, ESTADO_PENDIENTE,
                    PRODUCTOS_INICIALES)
from modelos import algoritmos, usuarios
from modelos.base_datos import abrir, crear_tablas
from modelos.persistencia import (exportar_binario, exportar_csv, exportar_json,
                                  exportar_pdf, exportar_txt)
from modelos.validaciones import (ErrorValidacion, formatear_codigo, numero_de_codigo,
                                  validar_canal, validar_cantidad, validar_cliente,
                                  validar_id_producto)

COLUMNAS_CSV = ["codigo", "fecha", "cliente", "canal", "producto",
                "cantidad", "precio", "total", "estado"]

CONSULTA_PEDIDOS = """
    SELECT p.numero, p.fecha, p.cliente, p.canal, p.producto_id, pr.nombre AS producto,
           p.cantidad, p.precio, p.total, p.estado
    FROM pedidos AS p
    JOIN productos AS pr ON pr.id = p.producto_id
"""


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def ahora_exacto():
    """Fecha y hora con segundos, para la auditoría."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def fila_a_pedido(fila):
    """Convierte una fila de SQLite en diccionario y le agrega su código."""
    pedido = dict(fila)
    pedido["codigo"] = formatear_codigo(pedido["numero"])
    return pedido


class Queseria:
    def __init__(self, carpeta_datos):
        self.carpeta = carpeta_datos
        os.makedirs(self.carpeta, exist_ok=True)
        self.ruta_bd = os.path.join(self.carpeta, ARCHIVO_BASE_DATOS)
        crear_tablas(self.ruta_bd, PRODUCTOS_INICIALES)

    # ------------------------------------------------------------------
    # Lecturas
    # ------------------------------------------------------------------
    def listar_productos(self):
        with abrir(self.ruta_bd) as con:
            return [dict(f) for f in con.execute("SELECT * FROM productos ORDER BY id")]

    def listar_pedidos(self):
        """Todos los pedidos en orden de llegada (por número)."""
        with abrir(self.ruta_bd) as con:
            filas = con.execute(CONSULTA_PEDIDOS + " ORDER BY p.numero").fetchall()
        return [fila_a_pedido(f) for f in filas]

    def obtener_producto(self, producto_id):
        producto = algoritmos.busqueda_lineal(self.listar_productos(), "id", producto_id)
        if producto is None:
            raise ErrorValidacion("El producto elegido no existe.")
        return producto

    def buscar_por_codigo(self, codigo):
        """Búsqueda lineal por número: PED-0003 → 3."""
        numero = numero_de_codigo(codigo)
        return algoritmos.busqueda_lineal(self.listar_pedidos(), "numero", numero)

    def _pedido_pendiente(self, codigo, mensaje_si_entregado):
        pedido = self.buscar_por_codigo(codigo)
        if pedido is None:
            raise ErrorValidacion("No existe un pedido con ese código.")
        if pedido["estado"] != ESTADO_PENDIENTE:
            raise ErrorValidacion(mensaje_si_entregado)
        return pedido

    def buscar_por_cliente(self, texto):
        return algoritmos.buscar_texto(self.listar_pedidos(), "cliente", texto.strip())

    def listar_ordenado(self, criterio, texto_cliente=""):
        """Filtra por cliente (opcional) y ordena por código, cliente o total."""
        if texto_cliente.strip():
            base = self.buscar_por_cliente(texto_cliente)
        else:
            base = self.listar_pedidos()
        if criterio == "cliente":
            return algoritmos.ordenar(base, "cliente")
        if criterio == "total":
            return algoritmos.ordenar(base, "total", descendente=True)
        return algoritmos.ordenar(base, "numero")      # por código

    def cola_de_atencion(self):
        """Pedidos pendientes en orden de llegada, como cola FIFO (sesión 3.4)."""
        pendientes = [p for p in self.listar_pedidos() if p["estado"] == ESTADO_PENDIENTE]
        return algoritmos.crear_cola(pendientes)

    def historial_reciente(self, cantidad=30):
        """Auditoría: lo último ocurrido aparece primero."""
        with abrir(self.ruta_bd) as con:
            filas = con.execute("SELECT * FROM historial ORDER BY id DESC LIMIT ?",
                                (cantidad,)).fetchall()
        return [dict(f) for f in filas]

    def resumen(self):
        pedidos = self.listar_pedidos()
        return {
            "pedidos": len(pedidos),
            "pendientes": len([p for p in pedidos if p["estado"] == ESTADO_PENDIENTE]),
            "kg_vendidos": algoritmos.sumar(pedidos, "cantidad"),
            "ingresos": round(algoritmos.sumar(pedidos, "total"), 2),
        }

    def matriz_producto_canal(self):
        nombres = [p["nombre"] for p in self.listar_productos()]
        matriz = algoritmos.crear_matriz_conteo(self.listar_pedidos(), nombres, CANALES,
                                                "producto", "canal")
        return nombres, CANALES, matriz

    # ------------------------------------------------------------------
    # Escrituras: cada una es UNA transacción (todo o nada)
    # ------------------------------------------------------------------
    @staticmethod
    def _anotar(con, usuario, accion, detalle):
        """Auditoría: guarda quién hizo la acción, cuál y cuándo."""
        con.execute("INSERT INTO historial (fecha, usuario, accion, detalle) VALUES (?, ?, ?, ?)",
                    (ahora_exacto(), usuario, accion, detalle))

    # ------------------------------------------------------------------
    # Usuarios (la lógica está en modelos/usuarios.py)
    # ------------------------------------------------------------------
    def hay_usuarios(self):
        return usuarios.hay_usuarios(self.ruta_bd)

    def listar_usuarios(self):
        return usuarios.listar_usuarios(self.ruta_bd)

    def crear_usuario(self, nuevo, clave, repetida, creado_por):
        nuevo = usuarios.crear_usuario(self.ruta_bd, nuevo, clave, repetida)
        self.auditar(creado_por, "Insertar", f"Usuario '{nuevo}' creado")
        return nuevo

    def iniciar_sesion(self, usuario, clave):
        usuario = usuarios.verificar_usuario(self.ruta_bd, usuario, clave)
        self.auditar(usuario, "Iniciar sesión", "Ingreso al sistema")
        return usuario

    def auditar(self, usuario, accion, detalle):
        """Registra en la auditoría una acción que no cambia datos (Buscar, Iniciar sesión…)."""
        with abrir(self.ruta_bd) as con:
            self._anotar(con, usuario, accion, detalle)

    @staticmethod
    def _cambiar_stock(con, producto_id, nuevo_stock):
        con.execute("UPDATE productos SET stock = ? WHERE id = ?",
                    (round(nuevo_stock, 3), producto_id))

    def registrar_pedido(self, cliente, canal, producto_id, cantidad, usuario):
        cliente = validar_cliente(cliente)
        canal = validar_canal(canal)
        producto = self.obtener_producto(validar_id_producto(producto_id))
        cantidad = validar_cantidad(cantidad)
        if cantidad > producto["stock"]:
            raise ErrorValidacion(
                f"Stock insuficiente de {producto['nombre']}: quedan {producto['stock']} kg.")
        total = round(producto["precio"] * cantidad, 2)

        with abrir(self.ruta_bd) as con:
            cursor = con.execute(
                "INSERT INTO pedidos (fecha, cliente, canal, producto_id, cantidad, precio, total, estado) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (ahora(), cliente, canal, producto["id"], cantidad, producto["precio"],
                 total, ESTADO_PENDIENTE))
            codigo = formatear_codigo(cursor.lastrowid)
            self._cambiar_stock(con, producto["id"], producto["stock"] - cantidad)
            self._anotar(con, usuario, "Insertar",
                         f"{codigo} · {cliente} · {cantidad} kg de {producto['nombre']}")
        return self.buscar_por_codigo(codigo)

    def modificar_pedido(self, codigo, cliente, canal, producto_id, cantidad, usuario):
        pedido = self._pedido_pendiente(codigo, "Solo se pueden modificar pedidos pendientes.")
        cliente = validar_cliente(cliente)
        canal = validar_canal(canal)
        nuevo = self.obtener_producto(validar_id_producto(producto_id))
        cantidad = validar_cantidad(cantidad)
        

        mismo_producto = nuevo["id"] == pedido["producto_id"]
        disponible = nuevo["stock"] + (pedido["cantidad"] if mismo_producto else 0)
        if cantidad > disponible:
            raise ErrorValidacion(
                f"Stock insuficiente de {nuevo['nombre']}: hay {round(disponible, 3)} kg.")

        anterior = self.obtener_producto(pedido["producto_id"])
        with abrir(self.ruta_bd) as con:
            if mismo_producto:
                self._cambiar_stock(con, nuevo["id"], disponible - cantidad)
            else:
                self._cambiar_stock(con, anterior["id"], anterior["stock"] + pedido["cantidad"])
                self._cambiar_stock(con, nuevo["id"], nuevo["stock"] - cantidad)
            con.execute(
                "UPDATE pedidos SET cliente = ?, canal = ?, producto_id = ?, cantidad = ?, "
                "precio = ?, total = ? WHERE numero = ?",
                (cliente, canal, nuevo["id"], cantidad, nuevo["precio"],
                 round(nuevo["precio"] * cantidad, 2), pedido["numero"]))
            self._anotar(con, usuario, "Modificar",
                         f"{pedido['codigo']} · ahora {cantidad} kg de {nuevo['nombre']}")
            
        return self.buscar_por_codigo(pedido["codigo"])

    def eliminar_pedido(self, codigo, usuario):
        pedido = self._pedido_pendiente(codigo, "Un pedido entregado no se puede eliminar.")
        producto = self.obtener_producto(pedido["producto_id"])
        with abrir(self.ruta_bd) as con:
            self._cambiar_stock(con, producto["id"], producto["stock"] + pedido["cantidad"])
            con.execute("DELETE FROM pedidos WHERE numero = ?", (pedido["numero"],))
            self._anotar(con, usuario, "Eliminar",
                         f"{pedido['codigo']} · se devolvieron {pedido['cantidad']} kg")

    def atender_siguiente(self, usuario):
        """Saca el primero de la cola (FIFO) y lo marca como entregado."""
        cola = self.cola_de_atencion()
        if not cola:
            raise ErrorValidacion("No hay pedidos pendientes.")
        pedido = cola.popleft()
        with abrir(self.ruta_bd) as con:
            con.execute("UPDATE pedidos SET estado = ? WHERE numero = ?",
                        (ESTADO_ENTREGADO, pedido["numero"]))
            self._anotar(con, usuario, "Entregar", f"{pedido['codigo']} · {pedido['cliente']}")
        pedido["estado"] = ESTADO_ENTREGADO
        return pedido

    def reponer_stock(self, producto_id, cantidad, usuario):
        producto = self.obtener_producto(validar_id_producto(producto_id))
        cantidad = validar_cantidad(cantidad)
        with abrir(self.ruta_bd) as con:
            self._cambiar_stock(con, producto["id"], producto["stock"] + cantidad)
            self._anotar(con, usuario, "Reponer", f"+{cantidad} kg de {producto['nombre']}")
        return self.obtener_producto(producto["id"])

    # ------------------------------------------------------------------
    # Exportaciones y reportes
    # ------------------------------------------------------------------
    def exportar_csv(self):
        ruta = os.path.join(self.carpeta, ARCHIVO_REPORTE_CSV)
        return exportar_csv(ruta, self.listar_pedidos(), COLUMNAS_CSV)

    def _datos_completos(self):
        return {"exportado": ahora(), "productos": self.listar_productos(),
                "pedidos": self.listar_pedidos()}

    def exportar_json(self):
        return exportar_json(os.path.join(self.carpeta, ARCHIVO_RESPALDO_JSON),
                             self._datos_completos())

    def exportar_txt(self):
        return exportar_txt(os.path.join(self.carpeta, ARCHIVO_REPORTE_TXT),
                            self.listar_pedidos(), self.resumen())

    def exportar_binario(self):
        return exportar_binario(os.path.join(self.carpeta, ARCHIVO_RESPALDO_BIN),
                                self._datos_completos())

    def exportar_pdf(self):
        return exportar_pdf(os.path.join(self.carpeta, ARCHIVO_REPORTE_PDF),
                            self.listar_pedidos(), self.resumen())

    def exportar(self, formato):
        """Elige el exportador según el formato pedido (diccionario de funciones)."""
        exportadores = {"csv": self.exportar_csv, "json": self.exportar_json,
                        "txt": self.exportar_txt, "bin": self.exportar_binario,
                        "pdf": self.exportar_pdf}
        if formato not in exportadores:
            raise ErrorValidacion("Formato de exportación no disponible.")
        return exportadores[formato]()
