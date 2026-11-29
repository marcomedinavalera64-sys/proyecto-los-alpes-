from collections import deque


TILDES = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u"}


def texto_comparable(texto):
    texto = texto.lower()
    for con_tilde, sin_tilde in TILDES.items():
        texto = texto.replace(con_tilde, sin_tilde)
    return texto


def ordenar(lista, campo, descendente=False):
    def clave(elemento):
        valor = elemento[campo]
        return texto_comparable(valor) if isinstance(valor, str) else valor

    return sorted(lista, key=clave, reverse=descendente)

def busqueda_lineal(lista, campo, valor):
    for elemento in lista:
        if elemento[campo] == valor:
            return elemento
    return None


def buscar_texto(lista, campo, texto):
    texto = texto_comparable(texto)
    resultado = []
    for elemento in lista:
        if texto in texto_comparable(elemento[campo]):
            resultado.append(elemento)
    return resultado

def sumar(lista, campo):
    total = 0
    for elemento in lista:
        total += elemento[campo]
    return round(total, 3)

def crear_cola(lista):
    return deque(lista)

def crear_matriz_conteo(pedidos, filas, columnas, campo_fila, campo_columna):
    matriz = []
    for _ in filas:
        matriz.append([0] * len(columnas))
    for pedido in pedidos:
        if pedido[campo_fila] in filas and pedido[campo_columna] in columnas:
            i = filas.index(pedido[campo_fila])
            j = columnas.index(pedido[campo_columna])
            matriz[i][j] += 1
    return matriz
