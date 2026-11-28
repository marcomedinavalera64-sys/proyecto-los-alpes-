import csv
import json
import pickle


class ErrorArchivo(Exception):
    """Problema al escribir un archivo de exportación."""


def exportar_csv(ruta, filas, columnas):
    try:
        with open(ruta, "w", encoding="utf-8-sig", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=columnas, extrasaction="ignore")
            escritor.writeheader()
            for fila in filas:
                escritor.writerow(fila)
    except OSError as error:
        raise ErrorArchivo(f"No se pudo exportar el CSV: {error}") from None
    return ruta


def exportar_json(ruta, datos):
    """Serializa los datos en JSON legible, conservando tildes y ñ."""
    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=2)
    except OSError as error:
        raise ErrorArchivo(f"No se pudo exportar el JSON: {error}") from None
    return ruta


def exportar_txt(ruta, pedidos, resumen):
    """Reporte de texto plano con columnas alineadas (se abre con el Bloc de notas)."""
    linea = "-" * 92
    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write("QUESERÍA LOS ALPES - REPORTE DE PEDIDOS\n")
            archivo.write(linea + "\n")
            archivo.write(f"{'CÓDIGO':<10}{'FECHA':<18}{'CLIENTE':<24}{'PRODUCTO':<18}"
                          f"{'KG':>8}{'TOTAL':>12}\n")
            archivo.write(linea + "\n")
            for p in pedidos:
                archivo.write(f"{p['codigo']:<10}{p['fecha']:<18}{p['cliente'][:23]:<24}"
                              f"{p['producto'][:17]:<18}{p['cantidad']:>8.3f}{p['total']:>12.2f}\n")
            archivo.write(linea + "\n")
            archivo.write(f"Pedidos: {resumen['pedidos']}   "
                          f"Kg vendidos: {resumen['kg_vendidos']}   "
                          f"Ingresos: S/ {resumen['ingresos']:.2f}\n")
    except OSError as error:
        raise ErrorArchivo(f"No se pudo exportar el TXT: {error}") from None
    return ruta


def exportar_binario(ruta, datos):
    """Guarda los datos en un archivo binario ('wb') usando pickle.

    El archivo no se puede leer con el Bloc de notas: solo un programa
    que conozca su estructura (Python con pickle) puede recuperarlo.
    """
    try:
        with open(ruta, "wb") as archivo:
            pickle.dump(datos, archivo)
    except OSError as error:
        raise ErrorArchivo(f"No se pudo exportar el archivo binario: {error}") from None
    return ruta


def leer_binario(ruta):
    """Recupera los datos de un respaldo binario creado por este mismo programa.

    Importante: pickle solo debe usarse con archivos propios y confiables.
    """
    try:
        with open(ruta, "rb") as archivo:
            return pickle.load(archivo)
    except (OSError, pickle.UnpicklingError) as error:
        raise ErrorArchivo(f"No se pudo leer el archivo binario: {error}") from None


def exportar_pdf(ruta, pedidos, resumen):
    """Reporte PDF con una tabla de pedidos, usando la biblioteca reportlab."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    estilos = getSampleStyleSheet()
    filas = [["Código", "Fecha", "Cliente", "Producto", "Kg", "Total (S/)", "Estado"]]
    for p in pedidos:
        filas.append([p["codigo"], p["fecha"], p["cliente"], p["producto"],
                      f"{p['cantidad']:.3f}", f"{p['total']:.2f}", p["estado"]])

    tabla = Table(filas, repeatRows=1, hAlign="LEFT")
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2b2620")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (4, 1), (5, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#faf7f0")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#e6dfd2")),
    ]))
    contenido = [
        Paragraph("Quesería Los Alpes — Reporte de pedidos", estilos["Title"]),
        Paragraph(f"Pedidos: {resumen['pedidos']} · Kg vendidos: {resumen['kg_vendidos']} · "
                  f"Ingresos: S/ {resumen['ingresos']:.2f}", estilos["Normal"]),
        Spacer(1, 12),
        tabla if pedidos else Paragraph("Todavía no hay pedidos.", estilos["Normal"]),
    ]
    try:
        SimpleDocTemplate(ruta, pagesize=landscape(A4), title="Reporte de pedidos").build(contenido)
    except OSError as error:
        raise ErrorArchivo(f"No se pudo exportar el PDF: {error}") from None
    return ruta
