"""Hoja de trabajo de la auditoría en Excel, y regreso de las respuestas (PLAN.md §7.4).

Uso:

    just auditoria-excel                 # arma los dos Excel en data/processed/ (no se suben)
    just auditoria-importar A.xlsx B.xlsx  # pasa las respuestas a data/manual/auditoria_respuestas.csv

Se arman **dos archivos**, uno por revisión, para que quien hace la segunda revisión de un caso no
vea la respuesta de la primera (el kappa de Cohen exige revisiones independientes). Cada uno trae
una pestaña de instrucciones y otra de revisiones, con listas desplegables, para no escribir
categorías a mano, y enlaces para abrir cada punto **a mano** en Google Maps y en Street View.

Al importar nunca se borra una respuesta ya capturada: solo se llenan las vacías, y una respuesta
distinta de la ya capturada es un error (salvo con `--forzar`). Así se puede importar por partes.
"""

import argparse
import sys
import urllib.parse
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from cafes import auditoria, config

CONFIANZA = ["alta", "media", "baja"]
SITIO = ["si", "no", "no_verificable"]

HOJA_CSV = config.PROCESSED / "auditoria_hoja.csv"
RESPUESTAS = config.MANUAL / "auditoria_respuestas.csv"

COLUMNAS = [
    "orden",
    "id_cifrado",
    "revision",
    "nombre_2020",
    "direccion_2020",
    "en_plaza_o_mercado",
    "mapa",
    "street_view",
    "revisor",
    "fecha_revision",
    "anio_imagen_inicial",
    "anio_imagen_final",
    "estado_real",
    "cafeteria_en_sitio_final",
    "confianza",
    "nota",
]
"""Columnas de la pestaña de revisiones. Las de respuesta son las de `auditoria.COLUMNAS_RESPUESTA`."""

ANCHOS = {
    "orden": 7,
    "id_cifrado": 19,
    "revision": 9,
    "nombre_2020": 38,
    "direccion_2020": 60,
    "en_plaza_o_mercado": 11,
    "mapa": 9,
    "street_view": 12,
    "revisor": 14,
    "fecha_revision": 14,
    "anio_imagen_inicial": 12,
    "anio_imagen_final": 12,
    "estado_real": 30,
    "cafeteria_en_sitio_final": 14,
    "confianza": 11,
    "nota": 45,
}

INSTRUCCIONES = [  # (texto, es_título)
    ("Auditoría del enlace: para qué", True),
    (
        "Comprobamos a mano si la etiqueta automática «sobrevivió / cerró» acierta. Cada fila es una "
        "cafetería (clase 722515: cafeterías, fuentes de sodas, neverías, refresquerías y similares) "
        "que estaba en el directorio del INEGI en 2020. Hay que ver qué pasó con ella hacia 2024–2025.",
        False,
    ),
    ("Reglas", True),
    (
        "1. Es ciega: no abras data/manual/auditoria_enlace.csv ni preguntes qué dijo el algoritmo.",
        False,
    ),
    (
        "2. Es manual: solo navegador; nada de programas que lean Google Maps automáticamente.",
        False,
    ),
    ("3. Sin datos personales en las notas (nombres de personas, teléfonos, placas).", False),
    (
        "4. El archivo de la revisión 2 lo llena OTRA persona, sin ver el de la revisión 1.",
        False,
    ),
    ("Pasos por caso (unos 5 minutos)", True),
    ("1. Da clic en «Street View» (o en «Mapa» y arrastra el muñequito al punto).", False),
    (
        "2. El punto y la dirección son los que registró el INEGI en 2019–2020 (DENUE 11/2020); "
        "pueden tener errores. El punto puede estar corrido decenas de metros: revisa los locales de "
        "alrededor, hasta unos 100 m. Si el punto y la dirección no coinciden, da clic en la "
        "dirección para buscarla, revisa los dos lugares y anótalo en la nota.",
        False,
    ),
    (
        "   Si en_plaza_o_mercado dice «si», el local está dentro de un mercado o plaza y casi nunca "
        "se ve desde la calle: si no lo ves, elige no_verificable.",
        False,
    ),
    (
        "3. Con «Ver más fechas» (el reloj arriba a la izquierda), busca la imagen más cercana a 2019 "
        "y la más cercana a 2024–2025. Anota sus años (Street View dice «Captura de imagen: mes año»).",
        False,
    ),
    ("4. Busca el nombre del negocio en el letrero y compara las dos imágenes.", False),
    ("5. Elige estado_real, cafeteria_en_sitio_final y confianza de las listas.", False),
    ("6. Escribe tu nombre en revisor y la fecha de hoy en fecha_revision. Guarda seguido.", False),
    ("estado_real: qué escoger", True),
    (
        "opera_mismo_negocio: en la imagen final sigue el mismo negocio (mismo nombre o letrero) en "
        "el mismo local.",
        False,
    ),
    (
        "cambio_nombre_mismo_negocio: es el mismo negocio (mismo local, giro y aspecto), con otro "
        "nombre.",
        False,
    ),
    ("cerro_local_vacio: el local está cerrado, vacío, tapiado o en renta.", False),
    ("otro_negocio_en_el_local: en el local hay otro negocio distinto.", False),
    (
        "se_mudo: hay evidencia de que el mismo negocio se mudó (letrero o el mismo nombre en otro "
        "local cercano). Cuenta como cierre, porque la pregunta es por la ubicación.",
        False,
    ),
    (
        "no_verificable: no hay imágenes en esas fechas, no se ve el local o no se puede identificar "
        "el negocio. Úsalo sin miedo: es mejor que adivinar.",
        False,
    ),
    ("Las demás columnas", True),
    (
        "cafeteria_en_sitio_final: en la imagen final, ¿hay en ese punto algún negocio de la clase "
        "(cafetería, juguería, nevería, refresquería), sea o no el mismo? si / no / no_verificable.",
        False,
    ),
    ("confianza: alta (se ve claro), media (algo de duda), baja (con mucha duda).", False),
    ("nota: lo que ayude a entender el caso, en pocas palabras.", False),
    ("Al terminar", True),
    (
        "Guarda el archivo y entrégalo. Se importa con «just auditoria-importar», que solo llena "
        "respuestas vacías y nunca borra las ya capturadas.",
        False,
    ),
]


EJEMPLO = [
    ("revisor", "Alfredo"),
    ("fecha_revision", "2026-12-09"),
    ("anio_imagen_inicial", "2019"),
    ("anio_imagen_final", "2024"),
    ("estado_real", "otro_negocio_en_el_local"),
    ("cafeteria_en_sitio_final", "no"),
    ("confianza", "media"),
    ("nota", "En 2024 el local es una papelería; el letrero de la cafetería ya no está"),
]
"""Fila de ejemplo para la pestaña de instrucciones (no va en la pestaña de revisiones)."""


def _url_mapa(lat: float, lon: float) -> str:
    """Enlace para abrir el punto en Google Maps (Maps URLs, para uso manual)."""
    return f"https://www.google.com/maps/search/?api=1&query={lat:.6f},{lon:.6f}"


def _url_busqueda(texto: str) -> str:
    """Enlace para buscar una dirección en Google Maps (Maps URLs, para uso manual)."""
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote_plus(
        f"{texto}, Ciudad de México"
    )


def _url_street_view(lat: float, lon: float) -> str:
    """Enlace para abrir Street View en el punto (Maps URLs, `map_action=pano`, para uso manual)."""
    return f"https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat:.6f},{lon:.6f}"


def exportar(hoja: pd.DataFrame, ruta: Path, revision: int) -> int:
    """Escribe el Excel de una revisión (1 o 2) con sus instrucciones, listas y enlaces.

    Args:
        hoja: la hoja de `auditoria.archivos_auditoria` (240 filas: 200 de revisión 1 y 40 de la 2).
        ruta: el archivo `.xlsx` de salida.
        revision: cuál revisión va en este archivo.

    Returns:
        Cuántas filas de revisión se escribieron.
    """
    filas = hoja[hoja["revision"] == revision].sort_values("orden").reset_index(drop=True)
    wb = Workbook()
    ins = wb.active
    ins.title = "Instrucciones"
    ins.column_dimensions["A"].width = 120
    ins.append([f"Revisión {revision} de 2: {len(filas)} casos"])
    ins["A1"].font = Font(bold=True, size=14)
    for texto, es_titulo in INSTRUCCIONES:
        ins.append([texto])
        celda = ins.cell(row=ins.max_row, column=1)
        celda.alignment = Alignment(wrap_text=True, vertical="top")
        if es_titulo:
            celda.font = Font(bold=True, size=12)

    ins.append([])
    ins.append(["Ejemplo de una fila llenada (solo para ver el formato; no se importa)"])
    ins.cell(row=ins.max_row, column=1).font = Font(bold=True, size=12)
    for campo, valor in EJEMPLO:
        ins.append([f"{campo}: {valor}"])

    ws = wb.create_sheet("Revisiones")
    ws.append(COLUMNAS)
    for c, nombre in enumerate(COLUMNAS, start=1):
        celda = ws.cell(row=1, column=c)
        celda.font = Font(bold=True)
        celda.fill = PatternFill("solid", fgColor="E7E7E7")
        ws.column_dimensions[celda.column_letter].width = ANCHOS[nombre]
    for _, f in filas.iterrows():
        ws.append(
            [
                int(f["orden"]),
                f["id_cifrado"],
                int(f["revision"]),
                f["nombre_2020"],
                f.get("direccion_2020") if pd.notna(f.get("direccion_2020")) else None,
                f.get("en_plaza_o_mercado") if pd.notna(f.get("en_plaza_o_mercado")) else None,
                "Mapa",
                "Street View",
                *[None] * (len(COLUMNAS) - 8),
            ]
        )
        r = ws.max_row
        col = {nombre: i + 1 for i, nombre in enumerate(COLUMNAS)}
        enlaces = {
            "mapa": _url_mapa(f["lat_2020"], f["lon_2020"]),
            "street_view": _url_street_view(f["lat_2020"], f["lon_2020"]),
        }
        if pd.notna(f.get("direccion_2020")):
            enlaces["direccion_2020"] = _url_busqueda(f["direccion_2020"])
        for nombre, url in enlaces.items():
            ws.cell(row=r, column=col[nombre]).hyperlink = url
            ws.cell(row=r, column=col[nombre]).font = Font(color="1757AC", underline="single")
    ultima = ws.max_row
    for nombre, opciones in [
        ("estado_real", auditoria.ESTADOS),
        ("cafeteria_en_sitio_final", SITIO),
        ("confianza", CONFIANZA),
    ]:
        letra = ws.cell(row=1, column=COLUMNAS.index(nombre) + 1).column_letter
        dv = DataValidation(type="list", formula1='"' + ",".join(opciones) + '"', allow_blank=True)
        dv.error, dv.errorTitle = "Elige una opción de la lista", "Valor no válido"
        dv.add(f"{letra}2:{letra}{ultima}")
        ws.add_data_validation(dv)
    for nombre in ("anio_imagen_inicial", "anio_imagen_final"):
        letra = ws.cell(row=1, column=COLUMNAS.index(nombre) + 1).column_letter
        dv = DataValidation(type="whole", operator="between", formula1="2007", formula2="2026")
        dv.error, dv.errorTitle = "Año de la imagen, de 2007 a 2026", "Año no válido"
        dv.add(f"{letra}2:{letra}{ultima}")
        ws.add_data_validation(dv)
    ws.freeze_panes = ws.cell(row=2, column=COLUMNAS.index("mapa") + 1).coordinate
    ws.auto_filter.ref = f"A1:{ws.cell(row=1, column=len(COLUMNAS)).column_letter}{ultima}"
    wb.active = 1
    ruta.parent.mkdir(parents=True, exist_ok=True)
    wb.save(ruta)
    return len(filas)


def _id_como_texto(v) -> str:
    """`id_cifrado` como texto de 16 caracteres, aunque una hoja de cálculo lo haya leído como número.

    Raises:
        ValueError: si el valor no se puede recuperar sin ambigüedad.
    """
    if isinstance(v, str) and len(v) == 16:
        return v
    raise ValueError(f"id_cifrado dañado por la hoja de cálculo: {v!r}")


def leer_excel(ruta: Path) -> pd.DataFrame:
    """Lee la pestaña de revisiones de un Excel llenado y devuelve las columnas de respuesta.

    Raises:
        ValueError: si alguna categoría no es de las listas o falta una columna.
    """
    wb = load_workbook(ruta, read_only=True, data_only=True)
    filas = list(wb["Revisiones"].iter_rows(values_only=True))
    encabezado = [c for c in filas[0] if c is not None]
    # Google Sheets exporta las filas sin sus celdas vacías del final: se rellenan.
    datos = [list(f[: len(encabezado)]) + [None] * (len(encabezado) - len(f)) for f in filas[1:]]
    df = pd.DataFrame(datos, columns=encabezado)
    df = df[df["id_cifrado"].notna()]
    df["id_cifrado"] = df["id_cifrado"].map(_id_como_texto)
    faltan = set(auditoria.COLUMNAS_RESPUESTA) - set(df.columns)
    if faltan:
        raise ValueError(f"{ruta.name}: faltan columnas {sorted(faltan)}")
    df = df[auditoria.COLUMNAS_RESPUESTA].copy()
    df["revision"] = df["revision"].astype(int)
    for col in ("anio_imagen_inicial", "anio_imagen_final"):
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    df["fecha_revision"] = df["fecha_revision"].map(
        lambda v: v.date().isoformat() if hasattr(v, "date") else v
    )
    for col, validas in [
        ("estado_real", auditoria.ESTADOS),
        ("cafeteria_en_sitio_final", SITIO),
        ("confianza", CONFIANZA),
    ]:
        malas = df[col].notna() & ~df[col].isin(validas)
        if malas.any():
            raise ValueError(
                f"{ruta.name}: valores no válidos en {col}: {sorted(set(df.loc[malas, col]))}"
            )
    return df


def leer_respuestas(ruta: Path = RESPUESTAS) -> pd.DataFrame:
    """Lee `auditoria_respuestas.csv` con sus tipos: los años como enteros, aunque haya vacíos.

    Así, volver a escribirlo no cambia `2020` por `2020.0` en las respuestas ya congeladas.
    """
    return pd.read_csv(
        ruta,
        dtype={"id_cifrado": str, "anio_imagen_inicial": "Int64", "anio_imagen_final": "Int64"},
    )


def combinar(actual: pd.DataFrame, nuevas: pd.DataFrame, forzar: bool = False) -> pd.DataFrame:
    """Llena las respuestas vacías de `actual` con las de `nuevas`, sin borrar ninguna capturada.

    Raises:
        ValueError: si una respuesta ya capturada cambia (salvo con `forzar`) o si aparece una
            revisión que no está en la plantilla.
    """
    clave = ["id_cifrado", "revision"]
    act = actual.set_index(clave)
    nue = nuevas.set_index(clave)
    extra = nue.index.difference(act.index)
    if len(extra):
        raise ValueError(f"Revisiones que no están en la plantilla: {list(extra)[:5]}")
    out = act.copy().astype(object)
    for col in [c for c in auditoria.COLUMNAS_RESPUESTA if c not in clave]:
        nuevo = nue[col].reindex(act.index)
        viejo = act[col]
        cambia = viejo.notna() & nuevo.notna() & (viejo.astype(str) != nuevo.astype(str))
        if cambia.any() and not forzar:
            raise ValueError(
                f"Cambiarían respuestas ya capturadas en {col}: {list(viejo[cambia].index)[:5]}"
            )
        llenar = nuevo.notna() & (viejo.isna() | forzar)
        out.loc[llenar, col] = nuevo[llenar]
    return out.reset_index()[auditoria.COLUMNAS_RESPUESTA]


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de `python -m cafes.hoja_auditoria` (recetas `auditoria-excel` e `-importar`)."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="accion", required=True)
    sub.add_parser("excel", help="arma los dos Excel en data/processed/")
    imp = sub.add_parser("importar", help="pasa las respuestas a data/manual/")
    imp.add_argument("archivos", nargs="+", type=Path)
    imp.add_argument("--forzar", action="store_true", help="permite cambiar respuestas capturadas")
    a = p.parse_args(argv)
    if a.accion == "excel":
        if not HOJA_CSV.exists():
            print("Falta data/processed/auditoria_hoja.csv: corre el notebook 02 con CAFES_SAL.")
            return 1
        hoja = pd.read_csv(HOJA_CSV, dtype={"id_cifrado": str})
        for rev in (1, 2):
            ruta = config.PROCESSED / f"auditoria_revision{rev}.xlsx"
            print(f"{ruta.relative_to(config.RAIZ)}: {exportar(hoja, ruta, rev)} casos")
        return 0
    actual = leer_respuestas()
    nuevas = pd.concat([leer_excel(r) for r in a.archivos], ignore_index=True)
    combinado = combinar(actual, nuevas, a.forzar)
    combinado.to_csv(RESPUESTAS, index=False)
    print(
        f"{RESPUESTAS.name}: {combinado['estado_real'].notna().sum()} de {len(combinado)} capturadas"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
