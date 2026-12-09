"""Lectura y armonización de las ediciones del DENUE a un esquema común (PLAN.md §6.3).

Hay cuatro esquemas (PLAN.md §4.1), y este módulo los reconoce por sus columnas:

- **2010:** nombres largos en español; sin `id`, sin `fecha_alta` y con el municipio por nombre.
- **2015:** nombres largos en español; la fecha es "Fecha de incorporación al DENUE" ("JULIO 2010").
- **corto** (11/2019 a 05/2026): `id`, `nom_estab`, …; desde 11/2024 se agrega `clee`.
- **mayúsculas** (11/2026): los mismos nombres en mayúsculas, más `CVEGEO`, `CVE_AGEB` y `CVE_MZA`.

Por defecto no se conservan los datos de contacto ni la razón social (`con_pii=False`): solo
quedan los indicadores `tiene_tel`, `tiene_correo` y `tiene_web` (regla de datos personales,
PLAN.md §1.4).

Uso: `just interim` escribe `data/interim/denue_<edicion>.parquet` para cada edición descargada.
"""

import sys
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from cafes import config

COLUMNAS_PII = ["raz_social", "telefono", "correoelec", "www"]
"""Columnas con datos de personas o de contacto. Solo salen con `con_pii=True`."""

COLUMNAS_SALIDA = [
    "id",
    "clee",
    "nom_estab",
    "raz_social",
    "codigo_act",
    "per_ocu",
    "per_ocu_medio",
    "telefono",
    "correoelec",
    "www",
    "tiene_tel",
    "tiene_correo",
    "tiene_web",
    "tipo_unidad",
    "lat",
    "lon",
    "cve_mun",
    "ageb",
    "fecha_alta",
    "edicion",
]

ESTRATOS = [
    "0 a 5 personas",
    "6 a 10 personas",
    "11 a 30 personas",
    "31 a 50 personas",
    "51 a 100 personas",
    "101 a 250 personas",
    "251 y más personas",
]
"""Estratos de personal ocupado, en orden."""

PUNTO_MEDIO = dict(zip(ESTRATOS, [3.0, 8.0, 20.5, 40.5, 75.5, 175.5, 300.0], strict=True))
"""Personal ocupado representativo de cada estrato. En el primero se usa 3, el punto medio de 1–5,
porque un negocio en operación tiene al menos una persona. "251 y más" se prueba también con 500."""

CVE_MUN = {
    "AZCAPOTZALCO": "002",
    "COYOACAN": "003",
    "CUAJIMALPA DE MORELOS": "004",
    "GUSTAVO A. MADERO": "005",
    "IZTACALCO": "006",
    "IZTAPALAPA": "007",
    "LA MAGDALENA CONTRERAS": "008",
    "MILPA ALTA": "009",
    "ALVARO OBREGON": "010",
    "TLAHUAC": "011",
    "TLALPAN": "012",
    "XOCHIMILCO": "013",
    "BENITO JUAREZ": "014",
    "CUAUHTEMOC": "015",
    "MIGUEL HIDALGO": "016",
    "VENUSTIANO CARRANZA": "017",
}
"""Clave de cada alcaldía, tomada de la columna "Clave municipio" del DENUE 2015. Sirve para la
edición 2010, que solo trae el nombre."""

MESES = {
    "ENERO": 1,
    "FEBRERO": 2,
    "MARZO": 3,
    "ABRIL": 4,
    "MAYO": 5,
    "JUNIO": 6,
    "JULIO": 7,
    "AGOSTO": 8,
    "SEPTIEMBRE": 9,
    "OCTUBRE": 10,
    "NOVIEMBRE": 11,
    "DICIEMBRE": 12,
}

# Columnas de origen → nombre común, por esquema.
_MAPA_LARGO_2010 = {
    "Nombre de la unidad económica": "nom_estab",
    "Razón social": "raz_social",
    "Código de la clase de actividad": "codigo_act",
    "Personal ocupado (estrato)": "per_ocu",
    "Municipio": "municipio",
    "Área geoestadística básica": "ageb",
    "Número de teléfono": "telefono",
    "Correo electrónico": "correoelec",
    "Sitio en Internet": "www",
    "Tipo de unidad económica": "tipo_unidad",
    "Latitud": "lat",
    "Longitud": "lon",
}
_MAPA_LARGO_2015 = {
    "ID": "id",
    "Nombre de la Unidad Económica": "nom_estab",
    "Razón social": "raz_social",
    "Código de la clase de actividad SCIAN": "codigo_act",
    "Descripcion estrato personal ocupado": "per_ocu",
    "Clave municipio": "cve_mun",
    "Área geoestadística básica ": "ageb",  # el nombre original trae un espacio al final
    "Número de teléfono": "telefono",
    "Correo electrónico": "correoelec",
    "Sitio en Internet": "www",
    "Tipo de establecimiento": "tipo_unidad",
    "Latitud": "lat",
    "Longitud": "lon",
    "Fecha de incorporación al DENUE": "fecha_alta",
}
_MAPA_CORTO = {
    "id": "id",
    "clee": "clee",
    "nom_estab": "nom_estab",
    "raz_social": "raz_social",
    "codigo_act": "codigo_act",
    "per_ocu": "per_ocu",
    "cve_mun": "cve_mun",
    "ageb": "ageb",
    "cve_ageb": "ageb",  # 11/2026
    "telefono": "telefono",
    "correoelec": "correoelec",
    "www": "www",
    "tipoUniEco": "tipo_unidad",
    "latitud": "lat",
    "longitud": "lon",
    "fecha_alta": "fecha_alta",
}


def detectar_esquema(columnas: list[str]) -> str:
    """Reconoce el esquema de una edición por sus columnas: '2010', '2015', 'corto' o 'mayusculas'."""
    cols = set(columnas)
    if "Fecha de incorporación al DENUE" in cols:
        return "2015"
    if "Personal ocupado (estrato)" in cols:
        return "2010"
    if "CVEGEO" in cols or "NOM_ESTAB" in cols:
        return "mayusculas"
    if "nom_estab" in cols:
        return "corto"
    raise ValueError(f"Esquema del DENUE no reconocido: {sorted(cols)[:8]}…")


def _sin_acentos(texto: str) -> str:
    """Quita los acentos y la diéresis (descomposición NFKD), para comparar nombres de columnas."""
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


def parsear_fecha_alta(serie: pd.Series) -> pd.Series:
    """Convierte `fecha_alta` a periodo mensual.

    Acepta los formatos que aparecen en las ediciones: "JULIO 2010" (2015), "2010-07",
    "2017 03" (con espacio) y "06/10/2023" (día/mes/año, un caso en 11/2024). Lo que no se
    reconoce queda como NaT.
    """
    texto = serie.astype("string").str.strip().str.upper()
    anio = pd.Series(np.nan, index=serie.index)
    mes = pd.Series(np.nan, index=serie.index)

    m = texto.str.extract(r"^(\d{4})[- ](\d{1,2})$")  # 2010-07 o 2017 03
    anio, mes = anio.fillna(m[0].astype(float)), mes.fillna(m[1].astype(float))

    m = texto.str.extract(r"^\d{1,2}/(\d{1,2})/(\d{4})$")  # 06/10/2023
    anio, mes = anio.fillna(m[1].astype(float)), mes.fillna(m[0].astype(float))

    m = texto.map(_sin_acentos, na_action="ignore").str.extract(
        r"^([A-Z]+)\s+(\d{4})$"
    )  # JULIO 2010
    anio = anio.fillna(m[1].astype(float))
    mes = mes.fillna(m[0].map(MESES).astype(float))

    ok = anio.notna() & mes.between(1, 12)
    salida = pd.Series(pd.NaT, index=serie.index, dtype="period[M]")
    salida[ok] = pd.PeriodIndex.from_fields(
        year=anio[ok].astype(int).to_numpy(), month=mes[ok].astype(int).to_numpy(), freq="M"
    )
    return salida


def normalizar_estrato(serie: pd.Series) -> pd.Series:
    """Lleva el estrato de personal ocupado a una categoría ordenada común ("NO ESPECIFICADO" → NaN)."""
    texto = (
        serie.astype("string").str.strip().str.lower().str.replace(r"\bmas\b", "más", regex=True)
    )
    texto = texto.where(texto.isin(ESTRATOS))  # lo que no es un estrato conocido queda vacío
    return pd.Series(pd.Categorical(texto, categories=ESTRATOS, ordered=True), index=serie.index)


def _texto(serie: pd.Series) -> pd.Series:
    """Pasa a texto sin espacios en los extremos; las cadenas vacías quedan como nulo."""
    s = serie.astype("string").str.strip()
    return s.mask(s == "")


def _rellenar_ceros(serie: pd.Series, ancho: int) -> pd.Series:
    """Clave como texto con ceros a la izquierda hasta `ancho` (por ejemplo, alcaldía 2 → "002")."""
    s = _texto(serie)
    return s.str.zfill(ancho)


def armonizar(df: pd.DataFrame, edicion: str, con_pii: bool = False) -> pd.DataFrame:
    """Lleva una edición del DENUE, tal como viene en el CSV, al esquema común.

    Args:
        df: el CSV leído con todas las columnas como texto.
        edicion: clave de la edición, por ejemplo "2020_11".
        con_pii: si es True, conserva la razón social y los datos de contacto.

    Returns:
        Un DataFrame con las columnas de `COLUMNAS_SALIDA` (sin las de `COLUMNAS_PII` si
        `con_pii` es False), con los mismos tipos en todas las ediciones.
    """
    esquema = detectar_esquema(list(df.columns))
    if esquema == "2010":
        mapa = _MAPA_LARGO_2010
    elif esquema == "2015":
        mapa = _MAPA_LARGO_2015
    else:
        mapa = _MAPA_CORTO
    origen = {c.lower() if esquema == "mayusculas" else c: c for c in df.columns}
    if esquema == "mayusculas":
        mapa = {k.lower(): v for k, v in mapa.items()}
    datos = {nuevo: df[origen[viejo]] for viejo, nuevo in mapa.items() if viejo in origen}

    out = pd.DataFrame(index=df.index)
    if "id" in datos:
        out["id"] = _texto(datos["id"]).str.lstrip("0")
    else:
        out["id"] = pd.Series(pd.NA, index=df.index, dtype="string")
    out["clee"] = (
        _texto(datos["clee"])
        if "clee" in datos
        else pd.Series(pd.NA, index=df.index, dtype="string")
    )
    out["nom_estab"] = _texto(datos["nom_estab"])
    for c in COLUMNAS_PII:
        out[c] = _texto(datos[c])
    out["codigo_act"] = _texto(datos["codigo_act"])
    out["per_ocu"] = normalizar_estrato(datos["per_ocu"])
    out["per_ocu_medio"] = out["per_ocu"].map(PUNTO_MEDIO).astype("float64")
    out["tiene_tel"] = out["telefono"].notna()
    out["tiene_correo"] = out["correoelec"].notna()
    out["tiene_web"] = out["www"].notna()
    out["tipo_unidad"] = _texto(datos["tipo_unidad"]).str.capitalize()
    out["lat"] = pd.to_numeric(datos["lat"], errors="coerce")
    out["lon"] = pd.to_numeric(datos["lon"], errors="coerce")
    if "cve_mun" in datos:
        out["cve_mun"] = _rellenar_ceros(datos["cve_mun"], 3)
    else:
        nombres = _texto(datos["municipio"]).str.upper().map(_sin_acentos, na_action="ignore")
        out["cve_mun"] = nombres.map(CVE_MUN).astype("string")
    out["ageb"] = _rellenar_ceros(datos["ageb"], 4)
    if "fecha_alta" in datos:
        out["fecha_alta"] = parsear_fecha_alta(datos["fecha_alta"])
    else:
        out["fecha_alta"] = pd.Series(pd.NaT, index=df.index, dtype="period[M]")
    out["edicion"] = edicion

    columnas = [c for c in COLUMNAS_SALIDA if con_pii or c not in COLUMNAS_PII]
    return out[columnas].reset_index(drop=True)


def leer_csv_zip(ruta_zip: Path, codificacion: str) -> pd.DataFrame:
    """Lee el CSV de datos de un zip del DENUE (no el diccionario), con todo como texto."""
    with zipfile.ZipFile(ruta_zip) as zf:
        csvs = [
            n
            for n in zf.namelist()
            if n.lower().endswith(".csv") and "diccionario" not in n.lower()
        ]
        if len(csvs) != 1:
            raise ValueError(f"{ruta_zip.name}: se esperaba un solo CSV de datos y hay {csvs}")
        with zf.open(csvs[0]) as f:
            return pd.read_csv(f, encoding=codificacion, dtype=str, keep_default_na=False)


def ruta_zip(edicion: str) -> Path:
    """Devuelve la ruta del zip de una edición en `data/raw/denue/<edicion>/`."""
    zips = sorted((config.RAW / "denue" / edicion).glob("*.zip"))
    if len(zips) != 1:
        raise FileNotFoundError(
            f"Se esperaba un zip en data/raw/denue/{edicion}/ y hay {len(zips)}. Corre `just datos`."
        )
    return zips[0]


def _limpio(v: str) -> str:
    """Texto de un campo de dirección, vacío si el INEGI lo dejó en blanco, en 0 o como "SN"."""
    v = str(v).strip()
    return "" if v.upper() in ("", "0", "SN", "S/N", "NINGUNO") else v


def armar_direccion(fila: pd.Series) -> str:
    """Dirección legible a partir de las columnas del DENUE (una fila del CSV en minúsculas).

    Ejemplo: "CALLE MORELOS 12 A, int. 3, COLONIA CENTRO, C.P. 06000, Cuauhtémoc". Si el negocio
    está en un centro comercial, mercado o plaza, se agrega al final con su número de local.
    """
    calle = " ".join(
        x for x in (_limpio(fila.get("tipo_vial", "")), _limpio(fila.get("nom_vial", ""))) if x
    )
    numero = _limpio(fila.get("numero_ext", "")) + _limpio(fila.get("letra_ext", ""))
    partes = [" ".join(x for x in (calle, numero or "s/n") if x)]
    interior = _limpio(fila.get("numero_int", "")) + _limpio(fila.get("letra_int", ""))
    if interior:
        partes.append(f"int. {interior}")
    asentamiento = " ".join(
        x for x in (_limpio(fila.get("tipo_asent", "")), _limpio(fila.get("nomb_asent", ""))) if x
    )
    if asentamiento:
        partes.append(asentamiento)
    if _limpio(fila.get("cod_postal", "")):
        partes.append(f"C.P. {_limpio(fila['cod_postal'])}")
    if _limpio(fila.get("municipio", "")):
        partes.append(_limpio(fila["municipio"]))
    centro = " ".join(
        x for x in (_limpio(fila.get("tipocencom", "")), _limpio(fila.get("nom_cencom", ""))) if x
    )
    if centro:
        local = _limpio(fila.get("num_local", ""))
        partes.append(f"en {centro}" + (f", local {local}" if local else ""))
    return ", ".join(partes)


def direcciones(edicion: str, ids=None) -> pd.DataFrame:
    """Dirección de cada negocio de una edición, como la registró el INEGI (no se guarda en disco).

    Solo sirve para la hoja privada de la auditoría: ayuda a encontrar el local cuando las
    coordenadas están corridas. Las ediciones 2010 y 2015 tienen otro esquema y no se usan aquí.

    Args:
        edicion: por ejemplo "2020_11".
        ids: si se da, solo esos `id` (armar las 474 mil direcciones tarda más de un minuto).

    Returns:
        Columnas `id` (texto, como en `leer_edicion`), `direccion` y `en_plaza_o_mercado` (si el INEGI registró un
        centro comercial, mercado o plaza).
    """
    ed = config.EDICIONES_DENUE[edicion]
    df = leer_csv_zip(ruta_zip(edicion), ed.codificacion)
    df.columns = [c.strip().lower() for c in df.columns]
    df["id"] = df["id"].str.strip()
    if ids is not None:
        df = df[df["id"].isin({str(i).strip() for i in ids})]
    return pd.DataFrame(
        {
            "id": df["id"],
            "direccion": df.apply(armar_direccion, axis=1),
            "en_plaza_o_mercado": df.get("nom_cencom", pd.Series("", index=df.index))
            .map(_limpio)
            .ne(""),
        }
    )


def leer_edicion(edicion: str, con_pii: bool = False) -> pd.DataFrame:
    """Lee una edición del DENUE desde `data/raw/` y la devuelve armonizada.

    Args:
        edicion: clave de `config.EDICIONES_DENUE`, por ejemplo "2020_11".
        con_pii: si es True, conserva la razón social y los datos de contacto.
    """
    ed = config.EDICIONES_DENUE[edicion]
    return armonizar(leer_csv_zip(ruta_zip(edicion), ed.codificacion), edicion, con_pii=con_pii)


def escribir_interim(ediciones: list[str] | None = None) -> list[Path]:
    """Escribe `data/interim/denue_<edicion>.parquet` (sin datos personales) para cada edición descargada."""
    config.INTERIM.mkdir(parents=True, exist_ok=True)
    salidas = []
    for edicion in ediciones or list(config.EDICIONES_DENUE):
        if not (config.RAW / "denue" / edicion).exists():
            print(f"  {edicion}: no está en data/raw; se omite")
            continue
        df = leer_edicion(edicion)
        destino = config.INTERIM / f"denue_{edicion}.parquet"
        df.to_parquet(destino, index=False)
        sin_fecha = df["fecha_alta"].isna().mean() if edicion != "2010" else float("nan")
        print(
            f"  {edicion}: {len(df):,} filas → {destino.name} (fecha_alta sin reconocer: {sin_fecha:.4%})"
        )
        salidas.append(destino)
    return salidas


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de `python -m cafes.denue` (receta `just interim`)."""
    argv = sys.argv[1:] if argv is None else argv
    ediciones = [a for a in argv if not a.startswith("-")] or None
    escribir_interim(ediciones)
    return 0


if __name__ == "__main__":
    sys.exit(main())
