from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template,
                   request, send_file, session, url_for)

from config import CANALES
from modelos.base_datos import ErrorBaseDatos
from modelos.persistencia import ErrorArchivo
from modelos.queseria import Queseria
from modelos.validaciones import ErrorValidacion

rutas = Blueprint("rutas", __name__)
PUBLICAS = {"rutas.login", "rutas.configurar", "static"}
ERRORES = (ErrorValidacion, ErrorBaseDatos, ErrorArchivo)
VACIO = {"cliente": "", "canal": "", "producto_id": "", "cantidad": ""}


def tienda():
    """Un solo modelo por petición """
    if "tienda" not in g:
        g.tienda = Queseria(current_app.config["CARPETA_DATOS"])
    return g.tienda


def formato_soles(valor):
    return f"S/ {float(valor):,.2f}"


def formato_kilos(valor):
    return f"{float(valor):g} kg"


def datos_formulario():
    return {"cliente": request.form.get("cliente", ""), "canal": request.form.get("canal", ""),
            "producto_id": request.form.get("producto_id", ""),
            "cantidad": request.form.get("cantidad", "")}


@rutas.before_request
def exigir_sesion():
    """Sin usuarios va a configurar sin sesión va a login."""
    if request.endpoint in PUBLICAS:
        return None
    if not tienda().hay_usuarios():
        return redirect(url_for("rutas.configurar"))
    if "usuario" not in session:
        return redirect(url_for("rutas.login"))
    return None


@rutas.route("/configurar", methods=["GET", "POST"])
def configurar():
    if tienda().hay_usuarios():
        return redirect(url_for("rutas.login"))
    if request.method == "POST":
        try:
            nuevo = tienda().crear_usuario(request.form.get("usuario", ""),
                                           request.form.get("clave", ""),
                                           request.form.get("repetida", ""),
                                           creado_por="sistema")
            session["usuario"] = nuevo
            return redirect(url_for("rutas.pedidos"))
        except ERRORES as error:
            flash(str(error), "error")
    return render_template("acceso.html", titulo="Crear el primer usuario", primera_vez=True)


@rutas.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            session["usuario"] = tienda().iniciar_sesion(request.form.get("usuario", ""),
                                                         request.form.get("clave", ""))
            return redirect(url_for("rutas.pedidos"))
        except ERRORES as error:
            flash(str(error), "error")
    return render_template("acceso.html", titulo="Iniciar sesión", primera_vez=False)


@rutas.route("/salir", methods=["POST"])
def salir():
    session.clear()
    return redirect(url_for("rutas.login"))


@rutas.route("/")
def inicio():
    return redirect(url_for("rutas.pedidos"))


@rutas.route("/pedidos")
def pedidos():
    texto = request.args.get("q", "").strip()
    criterio = request.args.get("orden", "codigo")
    if criterio not in ("codigo", "cliente", "total"):
        criterio = "codigo"
    t = tienda()
    lista = t.listar_ordenado(criterio, texto)
    if texto:
        t.auditar(session["usuario"], "Buscar", f"Cliente: {texto}")
    return render_template("pedidos.html", titulo="Pedidos", pedidos=lista, q=texto,
                           orden=criterio, resumen=t.resumen())


@rutas.route("/pedidos/nuevo", methods=["GET", "POST"])
def nuevo_pedido():
    t = tienda()
    datos = VACIO
    if request.method == "POST":
        datos = datos_formulario()
        try:
            pedido = t.registrar_pedido(**datos, usuario=session["usuario"])
            flash(f"Pedido {pedido['codigo']} registrado.", "ok")
            return redirect(url_for("rutas.pedidos"))
        except ERRORES as error:
            flash(str(error), "error")
    return render_template("pedido_form.html", titulo="Nuevo pedido", datos=datos,
                           productos=t.listar_productos(), canales=CANALES, codigo=None)


@rutas.route("/pedidos/<codigo>", methods=["GET", "POST"])
def editar_pedido(codigo):
    t = tienda()
    try:
        pedido = t.buscar_por_codigo(codigo)
    except ERRORES:
        abort(404)
    if pedido is None:
        abort(404)
    datos = {"cliente": pedido["cliente"], "canal": pedido["canal"],
             "producto_id": str(pedido["producto_id"]), "cantidad": f"{pedido['cantidad']:g}"}
    if request.method == "POST":
        datos = datos_formulario()
        try:
            t.modificar_pedido(pedido["codigo"], datos["cliente"], datos["canal"],
                               datos["producto_id"], datos["cantidad"], session["usuario"])
            flash("Pedido modificado.", "ok")
            return redirect(url_for("rutas.pedidos"))
        except ERRORES as error:
            flash(str(error), "error")
    return render_template("pedido_form.html", titulo=f"Pedido {pedido['codigo']}", datos=datos,
                           productos=t.listar_productos(), canales=CANALES,
                           codigo=pedido["codigo"])


@rutas.route("/pedidos/<codigo>/eliminar", methods=["POST"])
def eliminar_pedido(codigo):
    try:
        tienda().eliminar_pedido(codigo, session["usuario"])
        flash("Pedido eliminado y stock devuelto.", "ok")
    except ERRORES as error:
        flash(str(error), "error")
    return redirect(url_for("rutas.pedidos"))


@rutas.route("/atencion")
def atencion():
    return render_template("atencion.html", titulo="Atención", cola=tienda().cola_de_atencion())


@rutas.route("/atencion/entregar", methods=["POST"])
def entregar():
    try:
        pedido = tienda().atender_siguiente(session["usuario"])
        flash(f"Entregado {pedido['codigo']} a {pedido['cliente']}.", "ok")
    except ERRORES as error:
        flash(str(error), "error")
    return redirect(url_for("rutas.atencion"))


@rutas.route("/inventario", methods=["GET", "POST"])
def inventario():
    t = tienda()
    if request.method == "POST":
        try:
            producto = t.reponer_stock(request.form.get("producto_id", ""),
                                       request.form.get("cantidad", ""), session["usuario"])
            flash(f"Stock de {producto['nombre']}: {producto['stock']:g} kg.", "ok")
        except ERRORES as error:
            flash(str(error), "error")
        return redirect(url_for("rutas.inventario"))
    return render_template("inventario.html", titulo="Inventario", productos=t.listar_productos())


@rutas.route("/auditoria")
def auditoria():
    return render_template("auditoria.html", titulo="Auditoría",
                           eventos=tienda().historial_reciente(100))


@rutas.route("/usuarios", methods=["GET", "POST"])
def usuarios():
    t = tienda()
    if request.method == "POST":
        try:
            nuevo = t.crear_usuario(request.form.get("usuario", ""),
                                    request.form.get("clave", ""),
                                    request.form.get("repetida", ""), session["usuario"])
            flash(f"Usuario «{nuevo}» creado.", "ok")
        except ERRORES as error:
            flash(str(error), "error")
        return redirect(url_for("rutas.usuarios"))
    return render_template("usuarios.html", titulo="Usuarios", usuarios=t.listar_usuarios())


@rutas.route("/reportes")
def reportes():
    t = tienda()
    productos, canales, matriz = t.matriz_producto_canal()
    filas = list(zip(productos, matriz))
    return render_template("reportes.html", titulo="Reportes", resumen=t.resumen(),
                           canales=canales, filas=filas)


@rutas.route("/reportes/<formato>")
def exportar(formato):
    t = tienda()
    try:
        ruta = t.exportar(formato)
        t.auditar(session["usuario"], "Exportar", formato.upper())
    except ERRORES as error:
        flash(str(error), "error")
        return redirect(url_for("rutas.reportes"))
    return send_file(ruta, as_attachment=True)
