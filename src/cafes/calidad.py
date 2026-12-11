"""Fuentes y calidad de los datos (PLAN.md §9.2 y §9.3). Nada de aquí usa la etiqueta.

- `tabla_fuentes()`: una fila por archivo descargado (desde `data/manifest.csv`) y por archivo
  hecho a mano (`data/manual/`), con su origen, fecha, edición, tamaño, filas, licencia y checksum.
- `calidad_edicion()`: duplicados, coordenadas, semifijos, estrato, `fecha_alta` y puntos
  compartidos de una edición del DENUE.
- `vacios()`: porcentaje de vacíos por columna.
- `scian_declarado()` y `esquema_edicion()`: lo que dice el propio zip del INEGI sobre la
  clasificación y las columnas.
"""

import csv
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pyogrio

from cafes import config, denue, geo

MANUALES = {
    "aperturas_estaciones.csv": "Borrador de la Fase 0, reemplazado: el código ya no lo usa",
    "estaciones_sin_anio.csv": "Estaciones sin AÑO en el archivo de SEMOVI, resueltas con fuentes",
    "cierres_temporales.csv": "Cierres temporales de estaciones, con fuentes (despliegue)",
    "nombres_genericos.csv": "Lista del equipo: nombres que no son marca",
    "cadenas_revisadas.csv": "Revisión del equipo de las 13 marcas dudosas (Gate 0)",
    "inpc_mensual.csv": "API de indicadores del INEGI, serie 910392 (`just inpc`)",
    "auditoria_enlace.csv": "Muestra de la auditoría, generada por el notebook 02",
    "auditoria_respuestas.csv": "Auditoría manual en Street View (equipo)",
    "bloques.csv": "Sellado del test (`just sellar`, D22)",
    "bloques_semillas.csv": "Sellado del test: semillas probadas",
    "afluencia_metro_anual.csv": "Afluencia anual por estación y línea (`just afluencia`) [Nv2]",
    "afluencia_nombres.csv": "Equivalencias de nombres de estaciones de Metro (equipo e IA) [Nv2]",
}
"""Origen de cada archivo de `data/manual/` (detalle en `data/README.md`)."""

SCIAN_SIN_DICCIONARIO = {
    "2010": "SCIAN 2007 (PLAN.md §4.1)",
    "2015": "sin diccionario en el zip; por verificar (PENDIENTES #9)",
}
"""Las ediciones cuyo zip no trae un diccionario en CSV que diga la versión."""

FECHA_CENSURADA = pd.Period("2010-07", freq="M")
"""`fecha_alta` mínima: quiere decir "ya existía en 2010", no que abrió ese mes."""


def fecha_edicion(edicion: str) -> pd.Period:
    """Mes de referencia de una edición: '2020_11' → 2020-11; '2015' → 2015-02; '2010' → 2010-07."""
    if "_" in edicion:
        anio, mes = edicion.split("_")
        return pd.Period(f"{anio}-{mes}", freq="M")
    return pd.Period({"2015": "2015-02", "2010": "2010-07"}[edicion], freq="M")


def _csv_principal(zf: zipfile.ZipFile) -> str | None:
    """El CSV de datos más grande del zip (no diccionarios, catálogos ni bitácoras)."""
    csvs = [
        i
        for i in zf.infolist()
        if i.filename.lower().endswith(".csv")
        and not any(x in i.filename.lower() for x in ("diccionario", "catalogo", "bitacora"))
    ]
    return max(csvs, key=lambda i: i.file_size).filename if csvs else None


def contar_filas(ruta_zip: Path, clave: str) -> str:
    """Filas de una fuente, como texto: registros del CSV principal o elementos de sus capas.

    Para el DENUE se usan los parquet de `data/interim` (mismas filas que el CSV, ya leídas).
    """
    if clave.startswith("denue_"):
        p = config.INTERIM / f"denue_{clave.removeprefix('denue_')}.parquet"
        if p.exists():
            return f"{pq.read_metadata(p).num_rows:,}"
    if ruta_zip.suffix == ".csv":
        with open(ruta_zip, "rb") as f:
            return f"{sum(1 for _ in f) - 1:,}"
    if ruta_zip.suffix == ".html":
        return "página con tablas por trimestre (afluencia.leer_stc)"
    with zipfile.ZipFile(ruta_zip) as zf:
        principal = _csv_principal(zf)
        if principal:
            with zf.open(principal) as f:
                n = sum(1 for _ in f) - 1
            return f"{n:,}"
        capas = [n for n in zf.namelist() if n.lower().endswith(".shp")]
    total = sum(pyogrio.read_info(f"zip://{ruta_zip}!{c}")["features"] for c in capas)
    return f"{total:,} elementos en {len(capas)} capa{'s' if len(capas) > 1 else ''}"


def tabla_fuentes(manifest: Path = config.MANIFEST, manual: Path = config.MANUAL) -> pd.DataFrame:
    """Una fila por fuente: lo descargado (manifest) y lo hecho a mano (`data/manual/`).

    Returns:
        Columnas: fuente, tipo, origen, como_se_obtuvo, edicion, fecha, mb, filas, licencia,
        cita y sha256 (los primeros 16 caracteres; el completo está en el manifest).
    """
    m = pd.read_csv(manifest, dtype=str)
    filas = []
    for _, f in m.iterrows():
        ruta = config.RAIZ / f["archivo"]
        filas.append(
            {
                "fuente": f["fuente"],
                "tipo": "descarga",
                "origen": f["url"],
                "como_se_obtuvo": "`just datos` (descarga directa, verificada con SHA-256)"
                + (
                    "; `just afluencia` arma su tabla anual"
                    if f["fuente"].startswith("metro_afluencia")
                    else ""
                ),
                "edicion": f["edicion"],
                "fecha": f["fecha_descarga"],
                "mb": int(f["bytes"]) / 1e6,
                "filas": contar_filas(ruta, f["fuente"]) if ruta.exists() else "falta el archivo",
                "licencia": f["licencia"],
                "cita": f["cita"],
                "sha256": f["sha256"][:16],
            }
        )
    for ruta in sorted(manual.glob("*.csv")):
        n = len(pd.read_csv(ruta, dtype=str))
        filas.append(
            {
                "fuente": ruta.name,
                "tipo": "manual",
                "origen": MANUALES.get(ruta.name, "ver data/README.md"),
                "como_se_obtuvo": "a mano o con una receta del proyecto (data/README.md)",
                "edicion": "",
                "fecha": "",
                "mb": ruta.stat().st_size / 1e6,
                "filas": f"{n:,}",
                "licencia": "MIT (este repositorio)",
                "cita": "",
                "sha256": "",
            }
        )
    return pd.DataFrame(filas)


def scian_declarado(edicion: str) -> str:
    """La versión del SCIAN que declara el diccionario de datos dentro del zip de la edición."""
    if edicion in SCIAN_SIN_DICCIONARIO:
        return SCIAN_SIN_DICCIONARIO[edicion]
    with zipfile.ZipFile(denue.ruta_zip(edicion)) as zf:
        n = next(x for x in zf.namelist() if x.endswith("denue_diccionario_de_datos.csv"))
        t = zf.read(n).decode("latin-1", errors="ignore")
    m = re.search(r"seg[uú]n el SCIAN (\d{4})", t) or re.search(r"versi[oó]n (\d{4})", t)
    return f"SCIAN {m.group(1)} (diccionario del zip)" if m else "no lo dice el diccionario"


def esquema_edicion(edicion: str) -> str:
    """El esquema de columnas de la edición, leído del encabezado del CSV (`denue.detectar_esquema`)."""
    ed = config.EDICIONES_DENUE[edicion]
    with zipfile.ZipFile(denue.ruta_zip(edicion)) as zf:
        datos = [
            n
            for n in zf.namelist()
            if n.lower().endswith(".csv") and "diccionario" not in n.lower()
        ]
        with zf.open(datos[0]) as f:
            linea = f.readline().decode(ed.codificacion).lstrip("﻿")
    return denue.detectar_esquema(next(csv.reader(io.StringIO(linea))))


def _clave_punto(lat, lon) -> pd.Series:
    """Coordenadas a 6 decimales como texto "lat,lon" (para contar puntos idénticos)."""
    la = pd.Series(np.round(np.asarray(lat, dtype=float), 6)).astype(str)
    lo = pd.Series(np.round(np.asarray(lon, dtype=float), 6)).astype(str)
    return la + "," + lo


def compartidos(lat, lon, lat_ref, lon_ref) -> np.ndarray:
    """Cuántos puntos de referencia tienen exactamente las mismas coordenadas (a 6 decimales)."""
    cuenta = _clave_punto(lat_ref, lon_ref).value_counts()
    return _clave_punto(lat, lon).map(cuenta).fillna(0).astype(int).to_numpy()


def calidad_edicion(d: pd.DataFrame, edicion: str) -> dict:
    """Indicadores de calidad de una edición armonizada del DENUE (una fila del reporte §9.3)."""
    ok = d["lat"].notna() & d["lon"].notna()
    fuera = ok.copy()
    fuera[ok] = ~geo.dentro_cdmx(d.loc[ok, "lat"], d.loc[ok, "lon"])
    nombre = d["nom_estab"].fillna("").str.upper().str.strip()
    clave = nombre + "|" + d["lat"].round(6).astype(str) + "|" + d["lon"].round(6).astype(str)
    comp = compartidos(d["lat"], d["lon"], d["lat"], d["lon"])
    cafe = d["codigo_act"] == "722515"
    fa = d["fecha_alta"] if "fecha_alta" in d else pd.Series(pd.NaT, index=d.index)
    tiene_fecha = fa.notna().any()
    return {
        "edicion": edicion,
        "filas": len(d),
        "ids_unicos": int(d["id"].nunique()) if d["id"].notna().any() else np.nan,
        "duplicados_id": int(d["id"].duplicated(keep=False).sum())
        if d["id"].notna().any()
        else np.nan,
        "duplicados_nombre_coord": int(clave[ok].duplicated(keep=False).sum()),
        "sin_coordenadas": int((~ok).sum()),
        "fuera_cdmx": int(fuera.sum()),
        "pct_semifijo": float((d["tipo_unidad"] != "Fijo").mean() * 100),
        "pct_estrato_vacio": float(d["per_ocu"].isna().mean() * 100),
        "pct_punto_compartido_3": float((comp >= 3).mean() * 100),
        "cafeterias_722515": int(cafe.sum()),
        "cafeterias_fijas": int((cafe & (d["tipo_unidad"] == "Fijo")).sum()),
        "pct_cafe_punto_compartido_3": float((comp[cafe.to_numpy()] >= 3).mean() * 100)
        if cafe.any()
        else np.nan,
        "pct_fecha_vacia": float(fa.isna().mean() * 100) if tiene_fecha else np.nan,
        "pct_fecha_censurada": float((fa == FECHA_CENSURADA).mean() * 100)
        if tiene_fecha
        else np.nan,
        "fecha_posterior": int((fa > fecha_edicion(edicion)).sum()) if tiene_fecha else np.nan,
    }


def vacios(d: pd.DataFrame) -> pd.Series:
    """Porcentaje de vacíos por columna. En texto, una cadena vacía también cuenta como vacío."""
    out = {}
    for c in d.columns:
        s = d[c]
        v = s.isna()
        if pd.api.types.is_string_dtype(s) or s.dtype == object:
            v = v | s.astype("string").str.strip().eq("").fillna(False)
        out[c] = float(v.mean() * 100)
    return pd.Series(out)
