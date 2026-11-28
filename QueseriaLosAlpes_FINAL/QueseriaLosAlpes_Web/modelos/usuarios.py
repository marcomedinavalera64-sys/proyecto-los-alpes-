import hashlib
import hmac
import os
from datetime import datetime

from modelos.base_datos import abrir
from modelos.validaciones import ErrorValidacion, validar_clave, validar_nombre_usuario


ITERACIONES = 200_000


def generar_hash(clave):
    """Huella de la contraseña con una "sal" aleatoria (así dos claves iguales no dan lo mismo)."""
    sal = os.urandom(16)
    huella = hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), sal, ITERACIONES)
    return sal.hex() + "$" + huella.hex()


def comprobar_hash(guardado, clave):
    sal, huella = guardado.split("$")
    nueva = hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), bytes.fromhex(sal), ITERACIONES)
    return hmac.compare_digest(nueva.hex(), huella)


def hay_usuarios(ruta_bd):
    with abrir(ruta_bd) as con:
        return con.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] > 0


def listar_usuarios(ruta_bd):
    with abrir(ruta_bd) as con:
        return [dict(f) for f in con.execute("SELECT usuario, creado FROM usuarios ORDER BY usuario")]


def crear_usuario(ruta_bd, usuario, clave, repetida):
    usuario = validar_nombre_usuario(usuario)
    clave = validar_clave(clave, repetida)
    with abrir(ruta_bd) as con:
        existe = con.execute("SELECT 1 FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()
        if existe:
            raise ErrorValidacion("Ese usuario ya existe.")
        con.execute("INSERT INTO usuarios (usuario, clave_hash, creado) VALUES (?, ?, ?)",
                    (usuario, generar_hash(clave),
                     datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    return usuario


def verificar_usuario(ruta_bd, usuario, clave):
    """Devuelve el nombre de usuario si los datos son correctos.

    El mensaje de error es el mismo si falla el usuario o la contraseña,
    para no revelar qué usuarios existen.
    """
    usuario = str(usuario).strip().lower()
    with abrir(ruta_bd) as con:
        fila = con.execute("SELECT usuario, clave_hash FROM usuarios WHERE usuario = ?",
                           (usuario,)).fetchone()
    if fila is None or not comprobar_hash(fila["clave_hash"], clave):
        raise ErrorValidacion("Usuario o contraseña incorrectos.")
    return fila["usuario"]
