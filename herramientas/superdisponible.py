# -*- coding: utf-8 -*-
"""Convierte el Excel de Disponibilidad Comercial en data/superdisponible.json.

El modulo Super Disponible del Llavero necesita tres cosas que el corte diario
no trae: el estado de disponibilidad del mes, los transitos que llegan y las
unidades por tienda del portafolio completo (el corte solo reporta lo exhibido
en piso).  Todo lo demas -- foto, nombre, categoria, linea, sublinea,
CORE/COMPLEMENTO, disponible en CENDIS y ordenes de compra -- lo resuelve el
modulo contra el llavero.json del dia, asi que aqui no se duplica.

Uso:
    python -I herramientas/superdisponible.py "ruta/al/Disponibilidad.xlsx"

Opcional, para dejarlo en otra ruta:
    python -I herramientas/superdisponible.py archivo.xlsx data/superdisponible.json

Se corre una vez al mes, cuando llega el Excel nuevo.  No toca el llavero.json
ni el historial: escribe un archivo aparte.
"""
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

# La hoja nombra las tiendas y el Llavero las identifica por codigo de bodega.
# Las seis ultimas no coinciden por texto, por eso la tabla es explicita.
TIENDAS = {
    "PRINCIPAL": "01",
    "CUATRO VIENTOS": "CV",
    "BUCARAMANGA": "18",
    "HIPERJAMAR": "24",
    "JAMAR RIOHACHA": "39",
    "MONTERIA": "55",
    "JAMAR SINCELEJO": "65",
    "SAN FELIPE": "67",
    "JAMAR LA PLAZUELA": "84",
    "SANTA MARTA": "85",
    "JAMAR NORTE": "95",
    "JAMAR NORTE BOGOTA": "F7",
    "JAMAR FABRICATO": "F8",
    "JAMAR EL EDEN": "H1",
    "JAMAR CRA 30": "H4",
    "JAMAR SANTA BARBARA": "H9",
    "ALMACEN VALLEDUPAR LOPERENA": "45",
    "JAMAR CC FLORIDA": "F6",
    "JAMAR LOS MOLINOS": "C6",
    "JAMAR PLAZA DE LAS AMERICAS": "B9",
    "JAMAR MEDELLIN": "B8",
    "JAMAR SUR": "29",
}

ESTADOS = {
    1: ("Alta disponibilidad", "Impulsar"),
    2: ("Disponibilidad suficiente", "Vender normal"),
    3: ("Disponibilidad ajustada", "Vender sin impulsar"),
    4: ("Disponibilidad limitada", "No impulsar"),
    5: ("Inactivo con disponibilidad", "Agotar existencias"),
}

COL = {"cat": 0, "lin": 1, "sub": 2, "tipo": 3, "cod": 4, "nom": 5,
       "estado": 6, "invCol": 7, "transito": 8, "dispMes": 9}
PRIMERA_TIENDA = 11


def limpiar(v):
    """Texto sin espacios de sobra ni caracteres de control."""
    s = "" if v is None else str(v)
    s = unicodedata.normalize("NFC", s)
    return " ".join(s.split())


def entero(v):
    try:
        return int(round(float(str(v).replace("%", "").replace(",", ".").strip())))
    except (TypeError, ValueError):
        return 0


def periodo_de(nombre):
    """Saca el AAAA-MM del nombre del archivo (261201 ... DIC) o usa hoy."""
    m = re.search(r"(\d{2})(\d{2})(\d{2})", nombre)
    if m:
        aa, mm, dd = m.groups()
        try:
            return datetime(2000 + int(aa), int(mm), int(dd)).strftime("%Y-%m")
        except ValueError:
            pass
    return datetime.now().strftime("%Y-%m")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    origen = Path(sys.argv[1])
    if not origen.exists():
        print("No existe el archivo:", origen)
        return 2
    destino = Path(sys.argv[2]) if len(sys.argv) > 2 else (
        Path(__file__).resolve().parent.parent / "data" / "superdisponible.json")

    wb = openpyxl.load_workbook(origen, read_only=True, data_only=True)
    if "Consolidado" not in wb.sheetnames:
        print("El archivo no tiene la hoja 'Consolidado'. Hojas:", wb.sheetnames)
        return 2
    filas = list(wb["Consolidado"].iter_rows(values_only=True))
    if not filas:
        print("La hoja Consolidado esta vacia.")
        return 2

    encabezado = [limpiar(c) for c in filas[0]]
    nombres = encabezado[PRIMERA_TIENDA:]
    sin_mapa = [n for n in nombres if n and n.upper() not in TIENDAS]
    if sin_mapa:
        print("Hay columnas de tienda que no estan en la tabla TIENDAS:", sin_mapa)
        print("Agregalas al diccionario antes de volver a correr.")
        return 2

    codigos = [TIENDAS[n.upper()] for n in nombres if n]
    registros = []
    vistos = set()
    repetidos = []
    for fila in filas[1:]:
        if fila is None or fila[COL["cod"]] is None:
            continue
        cod = limpiar(fila[COL["cod"]])
        if not cod:
            continue
        if cod in vistos:
            repetidos.append(cod)
            continue
        vistos.add(cod)
        etiqueta = limpiar(fila[COL["estado"]])
        try:
            estado = int(etiqueta[0])
        except (ValueError, IndexError):
            estado = 0
        unidades = [entero(fila[PRIMERA_TIENDA + i]) for i in range(len(codigos))]
        registros.append({
            "c": cod,
            "n": limpiar(fila[COL["nom"]]),
            "cat": limpiar(fila[COL["cat"]]),
            "lin": limpiar(fila[COL["lin"]]),
            "sub": limpiar(fila[COL["sub"]]),
            "t": limpiar(fila[COL["tipo"]]).upper() or "SIN CLASIFICAR",
            "e": estado,
            "inv": entero(fila[COL["invCol"]]),
            "tr": entero(fila[COL["transito"]]),
            "dis": entero(fila[COL["dispMes"]]),
            "u": unidades,
        })

    salida = {
        "version": 1,
        "periodo": periodo_de(origen.name),
        "fuente": origen.name,
        "generado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "estados": [{"n": n, "t": t, "a": a} for n, (t, a) in sorted(ESTADOS.items())],
        "tiendas": codigos,
        "rows": registros,
    }
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")),
                       encoding="utf-8")

    sin_estado = sum(1 for r in registros if not r["e"])
    print("archivo   ", origen.name)
    print("periodo   ", salida["periodo"])
    print("tiendas   ", len(codigos), codigos)
    print("codigos   ", len(registros), "| sin estado:", sin_estado,
          "| repetidos ignorados:", len(repetidos))
    for n in sorted(ESTADOS):
        print("  estado", n, sum(1 for r in registros if r["e"] == n))
    print("escrito   ", destino, destino.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
