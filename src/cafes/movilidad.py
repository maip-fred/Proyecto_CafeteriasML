"""Variables de movilidad: Metro y Metrobús abiertos en la fecha t0 (PLAN.md §10.2).

**Qué estaciones estaban abiertas en t0.** Los archivos oficiales de SEMOVI (Portal de Datos
Abiertos de la CDMX) traen el año de apertura de cada estación (`AÑO`):

- **Metro:** las 195 estaciones abrieron en 2012 o antes, así que todas estaban abiertas en el t0 de
  la cohorte A (2019-12-31).
- **Metrobús:** abierta en t0 si su `AÑO` ≤ el año de t0. Así quedan fuera, por ejemplo, las 26
  estaciones de la ampliación de la Línea 5 de 2020 y las 7 de 2021. Las 20 estaciones **sin**
  `AÑO` (casi todas renombradas después de 2019) se resuelven con
  `data/manual/estaciones_sin_anio.csv`, con su fuente; las que no tienen una fuente verificada
  no se cuentan.

**En otra fecha** (`abiertas_en`, para el despliegue): cuenta lo que ya había abierto en esa fecha
y quita los **cierres temporales** de `data/manual/cierres_temporales.csv`, con su fuente. Al
2025-05-31 (t0 del despliegue) seguían cerradas Juanacatlán, Tacubaya (solo el andén de la Línea 1)
y Observatorio, por la modernización de la Línea 1. La Línea 12 ya estaba completa desde el
2024-01-30. Las estaciones de la ruta sur de 2022 de la Línea 4 del Metrobús sí cuentan. El archivo
de SEMOVI llega hasta estaciones de 2023: una estación abierta en 2024 o 2025 no aparece.

Una estación de transbordo aparece una vez por línea. Para `n_est_800` se cuenta una sola vez: se
juntan las filas con el mismo sistema y nombre a 300 m o menos.
"""

import geopandas as gpd
import numpy as np
import pandas as pd

from cafes import config, geo

RADIO_N = 800.0
"""Radio de `n_est_800`, en metros."""

RADIO_MISMA = 300.0
"""Filas con el mismo nombre y sistema a esta distancia o menos son la misma estación física."""

DICCIONARIO = {
    "dist_metro": ("Distancia a la estación de Metro abierta en t0 más cercana", "metros"),
    "dist_mb": ("Distancia a la estación de Metrobús abierta en t0 más cercana", "metros"),
    "n_est_800": (
        "Estaciones de Metro y Metrobús abiertas en t0 a 800 m o menos (transbordos una vez)",
        "conteo",
    ),
    "afluencia_metro": (
        "Afluencia diaria promedio, en el año de t0, de la estación de Metro abierta más cercana "
        "(entradas por torniquete de todas sus líneas) [Nv2]",
        "personas/día",
    ),
}
"""Variable → (descripción, unidad), para el diccionario de datos."""


def _leer(ruta_zip: str, capa: str, sistema: str) -> pd.DataFrame:
    """Lee una capa de estaciones y la deja con sistema, línea, nombre, año, lat y lon."""
    g = gpd.read_file(f"zip://{config.RAW / ruta_zip}!{capa}").to_crs(4326)
    return pd.DataFrame(
        {
            "sistema": sistema,
            "linea": g["LINEA"].astype(str).str.zfill(2),
            "nombre": g["NOMBRE"].astype(str).str.strip(),
            "anio": pd.to_numeric(g["AÑO"], errors="coerce"),
            "lat": g.geometry.y.to_numpy(),
            "lon": g.geometry.x.to_numpy(),
        }
    )


def estaciones() -> pd.DataFrame:
    """Todas las estaciones de Metro y Metrobús, con el año de apertura completado y su fuente.

    Returns:
        `sistema`, `linea`, `nombre`, `anio` (del archivo oficial), `lat`, `lon`,
        `abierta_desde` (fecha de `estaciones_sin_anio.csv`, si aplica) y `regla_t0_a`
        ("año del archivo", "manual: si", "manual: no" o "sin verificar").
    """
    metro = _leer(
        "metro/stc_metro_lineas_estaciones_shp.zip",
        "stcmetro_shp/STC_Metro_estaciones_utm14n.shp",
        "Metro",
    )
    mb = _leer(
        "metrobus/metrobus_lineas_estaciones_shp.zip", "mb_shp/Metrobus_estaciones.shp", "Metrobús"
    )
    e = pd.concat([metro, mb], ignore_index=True)
    man = pd.read_csv(config.MANUAL / "estaciones_sin_anio.csv", dtype=str)
    man["linea"] = man["linea"].str.zfill(2)
    e = e.merge(
        man[["sistema", "linea", "nombre", "abierta_desde", "abierta_en_t0_a"]],
        on=["sistema", "linea", "nombre"],
        how="left",
    )
    e["regla_t0_a"] = np.select(
        [e["anio"].notna(), e["abierta_en_t0_a"].eq("si"), e["abierta_en_t0_a"].eq("no")],
        ["año del archivo", "manual: si", "manual: no"],
        default="sin verificar",
    )
    return e.drop(columns="abierta_en_t0_a")


def abiertas_en_t0_a(e: pd.DataFrame, anio_t0: int = int(config.T0["A"][:4])) -> pd.DataFrame:
    """Estaciones abiertas en el t0 de la cohorte A: `anio` ≤ año de t0, o "manual: si"."""
    ok = (e["anio"] <= anio_t0) | e["regla_t0_a"].eq("manual: si")
    return e[ok].reset_index(drop=True)


def cierres() -> pd.DataFrame:
    """Los cierres temporales con su fuente (`data/manual/cierres_temporales.csv`)."""
    c = pd.read_csv(config.MANUAL / "cierres_temporales.csv", dtype=str)
    c["linea"] = c["linea"].str.zfill(2)
    return c


def abiertas_en(e: pd.DataFrame, fecha: str, cerradas: pd.DataFrame | None = None) -> pd.DataFrame:
    """Estaciones abiertas en `fecha` (AAAA-MM-DD), sin las cerradas temporalmente ese día.

    - Con `AÑO` del archivo (solo trae el año): abierta si `AÑO` < el año de `fecha`, o si es el
      mismo año y `fecha` es el 31 de diciembre. Si no, no se sabe y no se cuenta.
    - Las de `estaciones_sin_anio.csv`: abierta si su `abierta_desde` es ≤ `fecha`. Sin fecha
      verificada, no se cuenta.
    - Se quitan las que en `fecha` están dentro de un cierre temporal (`cerrada_desde` ≤ `fecha` <
      `reabierta`), por sistema, línea y nombre.

    Con `fecha` = 2019-12-31 y sin cierres da lo mismo que `abiertas_en_t0_a` (`test_movilidad.py`).
    """
    f = pd.Timestamp(fecha)
    fin_de_anio = f.month == 12 and f.day == 31
    por_anio = (e["anio"] < f.year) | ((e["anio"] == f.year) & fin_de_anio)
    desde = pd.to_datetime(e["abierta_desde"], errors="coerce")
    por_fecha = e["anio"].isna() & desde.notna() & (desde <= f)
    ok = por_anio | por_fecha
    if cerradas is not None and len(cerradas):
        c = cerradas[
            (pd.to_datetime(cerradas["cerrada_desde"]) <= f)
            & (f < pd.to_datetime(cerradas["reabierta"]))
        ]
        clave = ["sistema", "linea", "nombre"]
        cerrada = e[clave].merge(c[clave].drop_duplicates(), how="left", indicator=True)["_merge"]
        ok &= ~cerrada.eq("both").to_numpy()
    return e[ok].reset_index(drop=True)


def unicas(e: pd.DataFrame, radio: float = RADIO_MISMA) -> pd.DataFrame:
    """Una fila por estación física: junta las del mismo sistema y nombre a `radio` metros o menos."""
    filas = []
    for _, g in e.groupby(["sistema", "nombre"], sort=True):
        usadas = np.zeros(len(g), dtype=bool)
        lat, lon = g["lat"].to_numpy(), g["lon"].to_numpy()
        for i in range(len(g)):
            if usadas[i]:
                continue
            cerca = geo.haversine_m(lat[i], lon[i], lat, lon) <= radio
            usadas |= cerca
            filas.append(g.iloc[i])
    return pd.DataFrame(filas).reset_index(drop=True)


def _distancia_minima(puntos: pd.DataFrame, ref: pd.DataFrame) -> np.ndarray:
    """Metros a la estación de `ref` más cercana."""
    tree = geo.arbol(ref["lat"], ref["lon"])
    d, _ = tree.query(np.radians(np.column_stack([puntos["lat"], puntos["lon"]])), k=1)
    return d[:, 0] * geo.RADIO_TIERRA_M


def variables_movilidad(
    puntos: pd.DataFrame, abiertas: pd.DataFrame, afluencia: pd.Series | None = None
) -> pd.DataFrame:
    """Las variables de movilidad de cada punto, con las estaciones abiertas en t0.

    Son `dist_metro`, `dist_mb`, `n_est_800` y `afluencia_metro`.

    Args:
        puntos: con `lat` y `lon`.
        abiertas: de `abiertas_en_t0_a(estaciones())` (u otra fecha, en el despliegue).
        afluencia: afluencia diaria por estación en el año de t0 (`afluencia.por_estacion`), con el
            nombre normalizado como índice. Sin ella, `afluencia_metro` queda vacía.
    """
    from cafes import afluencia as af  # aquí: solo hace falta con la afluencia

    X = pd.DataFrame(index=puntos.index)
    metro = abiertas[abiertas["sistema"] == "Metro"].reset_index(drop=True)
    tree = geo.arbol(metro["lat"], metro["lon"])
    d, k = tree.query(np.radians(np.column_stack([puntos["lat"], puntos["lon"]])), k=1)
    X["dist_metro"] = d[:, 0] * geo.RADIO_TIERRA_M
    X["dist_mb"] = _distancia_minima(puntos, abiertas[abiertas["sistema"] == "Metrobús"])
    u = unicas(abiertas)
    tree_u = geo.arbol(u["lat"], u["lon"])
    consulta = np.radians(np.column_stack([puntos["lat"], puntos["lon"]]))
    X["n_est_800"] = tree_u.query_radius(consulta, r=RADIO_N / geo.RADIO_TIERRA_M, count_only=True)
    if afluencia is None:
        X["afluencia_metro"] = np.nan
    else:
        eq = af.equivalencias()
        cercana = metro.loc[k[:, 0], "nombre"].map(lambda n: af.canonico(n, eq)).to_numpy()
        X["afluencia_metro"] = pd.Series(cercana, index=puntos.index).map(afluencia).astype(float)
    return X
