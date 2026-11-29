"""Interfaz gráfica de escritorio con Tkinter (sesión de eventos e interfaces gráficas).

Es la VISTA del patrón MVC: no toca la base de datos ni valida nada. Solo hace tres cosas:
  1. Crear los componentes (Label, Entry, Combobox, Button, Treeview).
  2. Asociar cada evento a su handler (binding): command=... y bind(...).
  3. Mostrar el resultado: messagebox de éxito/error y la tabla actualizada.

Trinidad del evento:  Evento (clic) → Listener (command=/bind) → Handler (_al_registrar…)
Una sola fuente de datos: después de cada cambio la tabla se vuelve a leer del modelo.
"""
import tkinter as tk
from tkinter import messagebox, ttk

from modelos.base_datos import ErrorBaseDatos
from modelos.validaciones import ErrorValidacion

ERRORES_ESPERADOS = (ErrorValidacion, ErrorBaseDatos)
COLUMNAS = (("codigo", "Código", 80), ("cliente", "Cliente", 170), ("canal", "Canal", 90),
            ("producto", "Producto", 130), ("cantidad", "Kg", 60),
            ("total", "Total", 90), ("estado", "Estado", 90))


class Aplicacion(tk.Tk):
    """Ventana principal. Primero pide el acceso y luego muestra la gestión de pedidos."""

    def __init__(self, controlador):
        super().__init__()
        self.control = controlador
        self.title("Quesería Los Alpes")
        self._mostrar_acceso()

    # ------------------------------------------------------------------
    # Pantalla de acceso (login o creación del primer usuario)
    # ------------------------------------------------------------------
    def _mostrar_acceso(self):
        primera_vez = not self.control.hay_usuarios()
        self.marco = ttk.Frame(self, padding=20)
        self.marco.pack()

        titulo = "Crear el primer usuario" if primera_vez else "Iniciar sesión"
        ttk.Label(self.marco, text=titulo, font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 10))

        self.var_usuario = tk.StringVar()
        self.var_clave = tk.StringVar()
        self.var_repetida = tk.StringVar()
        campos = [("Usuario", self.var_usuario, ""), ("Contraseña", self.var_clave, "*")]
        if primera_vez:
            campos.append(("Repetir contraseña", self.var_repetida, "*"))
        for fila, (texto, variable, mascara) in enumerate(campos, start=1):
            ttk.Label(self.marco, text=texto).grid(row=fila, column=0, sticky="w", pady=3)
            ttk.Entry(self.marco, textvariable=variable, show=mascara, width=24).grid(
                row=fila, column=1, pady=3)

        accion = self._al_crear_usuario if primera_vez else self._al_iniciar_sesion
        boton = ttk.Button(self.marco, text="Crear y entrar" if primera_vez else "Ingresar",
                           command=accion)
        boton.grid(row=len(campos) + 1, column=0, columnspan=2, pady=(10, 0))
        self.bind("<Return>", lambda evento: accion())      # evento de teclado: Enter

    def _al_iniciar_sesion(self):
        self._ejecutar(lambda: self.control.al_iniciar_sesion(
            self.var_usuario.get(), self.var_clave.get()), despues=self._entrar)

    def _al_crear_usuario(self):
        self._ejecutar(lambda: self.control.al_crear_primer_usuario(
            self.var_usuario.get(), self.var_clave.get(), self.var_repetida.get()),
            despues=self._entrar)

    def _entrar(self):
        self.unbind("<Return>")
        self.marco.destroy()
        self._construir_gestion()
        self._refrescar()

    # ------------------------------------------------------------------
    # Pantalla principal: formulario + botones + tabla
    # ------------------------------------------------------------------
    def _construir_gestion(self):
        self.title(f"Quesería Los Alpes — sesión de {self.control.usuario}")
        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill="both", expand=True, padx=5, pady=5)
        pedidos = ttk.Frame(self.pestanas)
        self.pestanas.add(pedidos, text="Pedidos")
        self._construir_pedidos(pedidos)
        self._construir_inventario(self._nueva_pestana("Inventario"))
        self._construir_cola(self._nueva_pestana("Atención"))
        self._construir_auditoria(self._nueva_pestana("Auditoría"))
        self._construir_usuarios(self._nueva_pestana("Usuarios"))
        self._construir_reportes(self._nueva_pestana("Reportes"))
        # Evento «cambio de pestaña»: cada pestaña se vuelve a leer del modelo al abrirla
        self.pestanas.bind("<<NotebookTabChanged>>", lambda evento: self._refrescar())

    def _nueva_pestana(self, titulo):
        marco = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(marco, text=titulo)
        return marco

    def _construir_pedidos(self, raiz):
        self.codigo_elegido = ""           # pedido seleccionado en la tabla ("" = ninguno)
        self.var_cliente = tk.StringVar()
        self.var_canal = tk.StringVar()
        self.var_producto = tk.StringVar()
        self.var_cantidad = tk.StringVar()
        self.var_buscar = tk.StringVar()

        formulario = ttk.LabelFrame(raiz, text="Datos del pedido", padding=10)
        formulario.pack(fill="x", padx=10, pady=(10, 5))
        ttk.Label(formulario, text="Cliente").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(formulario, textvariable=self.var_cliente, width=30).grid(row=0, column=1, pady=3)
        ttk.Label(formulario, text="Canal").grid(row=0, column=2, sticky="w", padx=(15, 0))
        ttk.Combobox(formulario, textvariable=self.var_canal, values=self.control.canales(),
                     state="readonly", width=14).grid(row=0, column=3)
        ttk.Label(formulario, text="Producto").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Combobox(formulario, textvariable=self.var_producto,
                     values=self.control.opciones_producto(), state="readonly",
                     width=36).grid(row=1, column=1)
        ttk.Label(formulario, text="Cantidad (kg)").grid(row=1, column=2, sticky="w", padx=(15, 0))
        ttk.Entry(formulario, textvariable=self.var_cantidad, width=16).grid(row=1, column=3)

        # Cada botón es un componente que dispara un evento «clic»; command= es el listener
        botones = ttk.Frame(raiz, padding=(10, 0))
        botones.pack(fill="x")
        for texto, handler in (("Registrar", self._al_registrar),
                               ("Modificar", self._al_modificar),
                               ("Eliminar", self._al_eliminar),
                               ("Limpiar", self._al_limpiar),
                               ("Entregar siguiente", self._al_entregar)):
            ttk.Button(botones, text=texto, command=handler).pack(side="left", padx=(0, 6), pady=5)

        busqueda = ttk.Frame(raiz, padding=(10, 0))
        busqueda.pack(fill="x")
        ttk.Label(busqueda, text="Buscar cliente").pack(side="left")
        ttk.Entry(busqueda, textvariable=self.var_buscar, width=24).pack(side="left", padx=6)
        ttk.Button(busqueda, text="Buscar", command=self._al_buscar).pack(side="left")
        ttk.Button(busqueda, text="Ver todos", command=self._refrescar).pack(side="left", padx=6)
        for texto, criterio in (("Por código", "codigo"), ("Por cliente", "cliente"),
                                ("Por total", "total")):
            ttk.Button(busqueda, text="Ordenar: " + texto,
                       command=lambda c=criterio: self._al_ordenar(c)).pack(side="left", padx=2)

        self.tabla = ttk.Treeview(raiz, columns=[c[0] for c in COLUMNAS], show="headings",
                                  height=10, selectmode="browse")
        for clave, titulo, ancho in COLUMNAS:
            self.tabla.heading(clave, text=titulo)
            self.tabla.column(clave, width=ancho)
        self.tabla.pack(padx=10, pady=8)
        # Evento «selection»: al elegir una fila se llena el formulario
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar_fila)

        self.var_mensaje = tk.StringVar(value="Listo.")
        ttk.Label(raiz, textvariable=self.var_mensaje, foreground="#555").pack(
            anchor="w", padx=10, pady=(0, 8))

    # ----- Otras pestañas -----
    @staticmethod
    def _crear_tabla(raiz, columnas, alto=10):
        tabla = ttk.Treeview(raiz, columns=[c[0] for c in columnas], show="headings", height=alto)
        for clave, titulo, ancho in columnas:
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho)
        tabla.pack(pady=6)
        return tabla

    @staticmethod
    def _poner_filas(tabla, filas):
        tabla.delete(*tabla.get_children())
        for fila in filas:
            tabla.insert("", "end", values=fila)

    def _construir_inventario(self, raiz):
        self.tabla_inventario = self._crear_tabla(
            raiz, (("id", "N.º", 50), ("nombre", "Producto", 180),
                   ("precio", "Precio/kg", 90), ("stock", "Stock (kg)", 90)), alto=5)
        self.var_repo_producto = tk.StringVar()
        self.var_repo_cantidad = tk.StringVar()
        fila = ttk.Frame(raiz)
        fila.pack(anchor="w")
        ttk.Combobox(fila, textvariable=self.var_repo_producto,
                     values=self.control.opciones_producto(), state="readonly",
                     width=34).pack(side="left")
        ttk.Entry(fila, textvariable=self.var_repo_cantidad, width=10).pack(side="left", padx=6)
        ttk.Button(fila, text="Reponer stock (kg)", command=self._al_reponer).pack(side="left")

    def _construir_cola(self, raiz):
        ttk.Label(raiz, text="Cola de atención (el primero en llegar se entrega primero)").pack(
            anchor="w")
        self.tabla_cola = self._crear_tabla(
            raiz, (("n", "Turno", 60), ("codigo", "Código", 80), ("cliente", "Cliente", 170),
                   ("producto", "Producto", 140), ("kg", "Kg", 60)))
        ttk.Button(raiz, text="Entregar siguiente", command=self._al_entregar).pack(anchor="w")

    def _construir_auditoria(self, raiz):
        ttk.Label(raiz, text="Historial de cambios (lo más reciente primero)").pack(anchor="w")
        self.tabla_auditoria = self._crear_tabla(
            raiz, (("fecha", "Fecha y hora", 140), ("usuario", "Usuario", 90),
                   ("accion", "Acción", 100), ("detalle", "Detalle", 300)), alto=14)

    def _construir_usuarios(self, raiz):
        self.tabla_usuarios = self._crear_tabla(
            raiz, (("usuario", "Usuario", 150), ("creado", "Creado", 150)), alto=5)
        self.var_nuevo_usuario = tk.StringVar()
        self.var_nueva_clave = tk.StringVar()
        self.var_nueva_repetida = tk.StringVar()
        for texto, variable, mascara in (("Usuario nuevo", self.var_nuevo_usuario, ""),
                                         ("Contraseña", self.var_nueva_clave, "*"),
                                         ("Repetir contraseña", self.var_nueva_repetida, "*")):
            fila = ttk.Frame(raiz)
            fila.pack(anchor="w", pady=2)
            ttk.Label(fila, text=texto, width=18).pack(side="left")
            ttk.Entry(fila, textvariable=variable, show=mascara, width=22).pack(side="left")
        ttk.Button(raiz, text="Agregar usuario", command=self._al_agregar_usuario).pack(
            anchor="w", pady=6)

    def _construir_reportes(self, raiz):
        self.var_resumen = tk.StringVar()
        ttk.Label(raiz, textvariable=self.var_resumen).pack(anchor="w")
        self.var_analisis = tk.StringVar()
        ttk.Label(raiz, textvariable=self.var_analisis, justify="left").pack(anchor="w", pady=8)
        fila = ttk.LabelFrame(raiz, text="Exportar datos", padding=8)
        fila.pack(anchor="w", fill="x")
        for formato in ("csv", "json", "txt", "bin", "pdf"):
            ttk.Button(fila, text=formato.upper(),
                       command=lambda f=formato: self._al_exportar(f)).pack(side="left", padx=4)

    # ----- Handlers -----
    def _al_registrar(self):
        self._ejecutar(lambda: self.control.al_registrar(
            self.var_cliente.get(), self.var_canal.get(),
            self.var_producto.get(), self.var_cantidad.get()),
            despues=self._despues_de_cambiar)

    def _al_modificar(self):
        self._ejecutar(lambda: self.control.al_modificar(
            self.codigo_elegido, self.var_cliente.get(), self.var_canal.get(),
            self.var_producto.get(), self.var_cantidad.get()),
            despues=self._despues_de_cambiar)

    def _al_eliminar(self):
        if not self.codigo_elegido:
            messagebox.showerror("Error", "Primero selecciona un pedido de la tabla.")
            return
        # Confirmar antes de una acción crítica
        if not messagebox.askyesno("Confirmar", f"¿Eliminar el pedido {self.codigo_elegido}?"):
            return
        self._ejecutar(lambda: self.control.al_eliminar(self.codigo_elegido),
                       despues=self._despues_de_cambiar)

    def _al_entregar(self):
        self._ejecutar(self.control.al_entregar_siguiente, despues=self._despues_de_cambiar)

    def _al_buscar(self):
        try:
            filas = self.control.al_buscar(self.var_buscar.get())
        except ERRORES_ESPERADOS as error:
            messagebox.showerror("Error", str(error))
            return
        self._llenar_tabla(filas)
        self.var_mensaje.set(f"{len(filas)} pedido(s) encontrados.")

    def _al_ordenar(self, criterio):
        filas, mensaje = self.control.al_ordenar(criterio)
        self._llenar_tabla(filas)
        self.var_mensaje.set(mensaje)

    def _al_reponer(self):
        self._ejecutar(lambda: self.control.al_reponer(
            self.var_repo_producto.get(), self.var_repo_cantidad.get()),
            despues=self._refrescar)

    def _al_agregar_usuario(self):
        self._ejecutar(lambda: self.control.al_crear_usuario(
            self.var_nuevo_usuario.get(), self.var_nueva_clave.get(),
            self.var_nueva_repetida.get()), despues=self._despues_de_agregar_usuario)

    def _despues_de_agregar_usuario(self):
        for variable in (self.var_nuevo_usuario, self.var_nueva_clave, self.var_nueva_repetida):
            variable.set("")
        self._refrescar()

    def _al_exportar(self, formato):
        self._ejecutar(lambda: self.control.al_exportar(formato), despues=self._refrescar)

    def _al_limpiar(self):
        self.codigo_elegido = ""
        for variable in (self.var_cliente, self.var_canal, self.var_producto,
                         self.var_cantidad, self.var_buscar):
            variable.set("")
        self.tabla.selection_remove(self.tabla.selection())

    def _al_seleccionar_fila(self, evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        self.codigo_elegido = self.tabla.item(seleccion[0], "values")[0]
        try:
            datos = self.control.datos_de_pedido(self.codigo_elegido)
        except ERRORES_ESPERADOS as error:
            messagebox.showerror("Error", str(error))
            return
        self.var_cliente.set(datos["cliente"])
        self.var_canal.set(datos["canal"])
        self.var_producto.set(datos["producto"])
        self.var_cantidad.set(datos["cantidad"])

    # ----- Apoyo -----
    def _ejecutar(self, accion, despues=None):
        """try/except común: éxito → cuadro informativo; error esperado → cuadro de error."""
        try:
            mensaje = accion()
        except ERRORES_ESPERADOS as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Listo", mensaje)
        if hasattr(self, "var_mensaje"):
            self.var_mensaje.set(mensaje)
        if despues:
            despues()

    def _despues_de_cambiar(self):
        self._al_limpiar()
        self._refrescar()

    def _refrescar(self):
        """Vuelve a leer del modelo: ninguna tabla guarda datos propios."""
        self._llenar_tabla(self.control.filas_tabla())
        self._poner_filas(self.tabla_inventario, self.control.filas_inventario())
        self._poner_filas(self.tabla_cola, self.control.filas_cola())
        self._poner_filas(self.tabla_auditoria, self.control.filas_auditoria())
        self._poner_filas(self.tabla_usuarios, self.control.filas_usuarios())
        self.var_resumen.set(self.control.texto_resumen())
        self.var_analisis.set(self.control.texto_analisis())

    def _llenar_tabla(self, filas):
        self._poner_filas(self.tabla, filas)
