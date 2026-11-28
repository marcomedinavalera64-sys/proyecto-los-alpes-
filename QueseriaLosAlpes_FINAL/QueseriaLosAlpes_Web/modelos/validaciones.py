from config import (CANALES, CANTIDAD_MAXIMA_KG, DECIMALES_MAXIMOS,
                    NOMBRE_MAXIMO, NOMBRE_MINIMO)


class ErrorValidacion(Exception):
    """Dato incorrecto escrito por el usuario. El mensaje se le muestra tal cual."""


def limpiar_texto(texto):
    """Quita espacios al inicio, al final y los repetidos en medio."""
    return " ".join(str(texto).split())


def validar_cliente(nombre):
    """Devuelve el nombre limpio o lanza ErrorValidacion."""
    nombre = limpiar_texto(nombre)
    if len(nombre) < NOMBRE_MINIMO or len(nombre) > NOMBRE_MAXIMO:
        raise ErrorValidacion(
            f"El nombre debe tener entre {NOMBRE_MINIMO} y {NOMBRE_MAXIMO} caracteres.")
    for caracter in nombre:  # recorrido de la cadena, carácter por carácter
        if not (caracter.isalpha() or caracter == " "):
            raise ErrorValidacion("El nombre solo puede tener letras y espacios.")
    return nombre.title()


def validar_nombre_usuario(usuario):
    """Usuario para iniciar sesión: 3 a 20 letras o números, sin espacios."""
    usuario = str(usuario).strip().lower()
    if len(usuario) < 3 or len(usuario) > 20 or not usuario.isalnum():
        raise ErrorValidacion("El usuario debe tener de 3 a 20 letras o números, sin espacios.")
    return usuario


def validar_clave(clave, repetida):
    if len(clave) < 6:
        raise ErrorValidacion("La contraseña debe tener al menos 6 caracteres.")
    if clave != repetida:
        raise ErrorValidacion("Las contraseñas no coinciden.")
    return clave


def validar_canal(canal):
    canal = limpiar_texto(canal)
    if canal not in CANALES:
        raise ErrorValidacion("Elige un canal válido: " + ", ".join(CANALES) + ".")
    return canal


def validar_cantidad(texto):
    """Convierte un texto como '1.5' o '1,5' en kilogramos (float)."""
    texto = limpiar_texto(texto).replace(",", ".")
    # Solo dígitos y como máximo un punto: así se rechazan negativos, letras, 'nan' o '1e3'.
    if texto == "" or not texto.replace(".", "", 1).isdigit():
        raise ErrorValidacion("Escribe la cantidad en kg con números. Ejemplo: 1.5")
    if "." in texto and len(texto.split(".")[1]) > DECIMALES_MAXIMOS:
        raise ErrorValidacion(f"Usa como máximo {DECIMALES_MAXIMOS} decimales (gramos).")
    cantidad = float(texto)
    if cantidad <= 0 or cantidad > CANTIDAD_MAXIMA_KG:
        raise ErrorValidacion(f"La cantidad debe ser mayor que 0 y hasta {CANTIDAD_MAXIMA_KG} kg.")
    return cantidad


def validar_id_producto(texto):
    texto = limpiar_texto(texto)
    if not texto.isdigit():
        raise ErrorValidacion("Elige un producto de la lista.")
    return int(texto)


def normalizar_codigo(texto):
    """Acepta 'ped-1', ' PED-0001 ' o 'PED 1' y devuelve 'PED-0001'."""
    codigo = limpiar_texto(texto).upper().replace(" ", "")
    if not codigo.startswith("PED"):
        raise ErrorValidacion("Código inválido. Ejemplo: PED-0001")
    numero = codigo[3:]                  # lo que viene después de "PED"
    if numero.startswith("-"):
        numero = numero[1:]
    if not numero.isdigit() or int(numero) == 0:
        raise ErrorValidacion("Código inválido. Ejemplo: PED-0001")
    return formatear_codigo(int(numero))


def numero_de_codigo(codigo):
    """'PED-0012' -> 12. Usa slicing de cadenas (sesión 4.2)."""
    return int(normalizar_codigo(codigo)[4:])


def formatear_codigo(numero):
    return f"PED-{numero:04d}"
