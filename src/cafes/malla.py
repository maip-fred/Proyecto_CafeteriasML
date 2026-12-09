"""Malla H3 de resolución 9 para el despliegue (PLAN.md §10.6): el mapa de "dónde abrir".

1. `celdas()`: las celdas de resolución 9 cuyo centro cae dentro de la CDMX y que **tocan una AGEB
   urbana** (capa `09a` del Marco 2020) o están a **1 km o menos de algún establecimiento** del
   DENUE de t0. Así quedan fuera el suelo de conservación y las zonas vacías.
2. `alcaldias()`: la alcaldía de cada centro (capa `09mun`).
3. `perfil_tipico()`: lo que el mapa supone del negocio, porque una celda no es una cafetería
   (§10.2): subtipo "café", la mediana del estrato y la moda de las variables 0/1 de las
   cafeterías de entrenamiento.
4. `construir()`: la matriz X de cada centro con `matriz.construir(…, solo_ubicacion=True)`, el
   mismo código del entrenamiento y del test, más el perfil típico.

El contexto del despliegue (DENUE 05/2025, historia 11/2020 → 05/2025, Censo 2020 y estaciones
abiertas al 2025-05-31) lo arma `matriz.contexto_despliegue()`.
"""

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
from shapely.geometry import Polygon

from cafes import config, geo, matriz

RESOLUCION = 9
"""Resolución H3 del mapa: en la latitud de la CDMX, celdas de unos 0.12 km² en promedio."""

RADIO_ESTAB_M = 1000.0
"""Una celda sin AGEB urbana entra si tiene un establecimiento a esta distancia o menos."""

SUBTIPO = "cafe"
"""El mapa es para quien abre una cafetería (§10.2)."""


def celdas_cdmx(res: int = RESOLUCION) -> list[str]:
    """Las celdas H3 de resolución `res` cuyo centro cae dentro del contorno de la CDMX."""
    forma = geo.contorno_cdmx().union_all()
    return sorted(h3.geo_to_cells(forma.__geo_interface__, res))


def _poligonos(ids: list[str]) -> gpd.GeoSeries:
    """El hexágono de cada celda, en EPSG:4326."""
    return gpd.GeoSeries(
        [Polygon([(lon, lat) for lat, lon in h3.cell_to_boundary(c)]) for c in ids], crs=4326
    )


def celdas(
    ageb: gpd.GeoDataFrame,
    universo: pd.DataFrame,
    res: int = RESOLUCION,
    ids: list[str] | None = None,
) -> pd.DataFrame:
    """Las celdas del mapa y por qué entran.

    Args:
        ageb: los polígonos de las AGEB urbanas (cualquier CRS), por ejemplo `censo.poligonos_ageb_2020()`.
        universo: los establecimientos de t0, con `lat` y `lon`.
        res: la resolución H3.
        ids: las celdas candidatas; por defecto, `celdas_cdmx(res)` (las pruebas pasan otras).

    Returns:
        Una fila por celda dentro de la CDMX: `h3`, `lat` y `lon` del centro, `toca_ageb`,
        `cerca_estab` (a `RADIO_ESTAB_M` o menos de un establecimiento) y `entra` (cualquiera de
        las dos).
    """
    ids = celdas_cdmx(res) if ids is None else list(ids)
    centro = np.array([h3.cell_to_latlng(c) for c in ids])
    hexagonos = gpd.GeoDataFrame({"h3": ids}, geometry=_poligonos(ids))
    urbana = ageb.to_crs(4326)[["geometry"]]
    toca = gpd.sjoin(hexagonos, urbana, how="inner", predicate="intersects")["h3"].unique()
    arbol = geo.arbol(universo["lat"], universo["lon"])
    d, _ = arbol.query(np.radians(centro), k=1)
    out = pd.DataFrame({"h3": ids, "lat": centro[:, 0], "lon": centro[:, 1]})
    out["toca_ageb"] = out["h3"].isin(set(toca))
    out["cerca_estab"] = d[:, 0] * geo.RADIO_TIERRA_M <= RADIO_ESTAB_M
    out["entra"] = out["toca_ageb"] | out["cerca_estab"]
    return out


def _municipios() -> gpd.GeoDataFrame:
    """Las 16 alcaldías (capa `09mun` del Marco 2020), en EPSG:4326."""
    ruta = config.RAW / "marco_geo" / "09_ciudaddemexico.zip"
    return gpd.read_file(f"zip://{ruta}!conjunto_de_datos/09mun.shp").to_crs(4326)


def nombres_alcaldias() -> pd.Series:
    """Clave de la alcaldía (`cve_mun`) → su nombre."""
    return _municipios().set_index("CVE_MUN")["NOMGEO"]


def alcaldias(lat, lon) -> np.ndarray:
    """La clave de la alcaldía (`cve_mun`, tres dígitos) de cada punto; vacío si cae fuera."""
    mun = _municipios()
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(lon, lat), crs=4326)
    j = gpd.sjoin(pts, mun[["CVE_MUN", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    return j["CVE_MUN"].reindex(pts.index).to_numpy()


def perfil_tipico(X_train: pd.DataFrame) -> dict:  # noqa: N803 (X es la notación del curso)
    """El negocio que supone el mapa (§10.2), aprendido de las cafeterías de entrenamiento.

    Returns:
        `subtipo` = "cafe"; `estrato` = la mediana del entrenamiento; `tiene_tel`, `tiene_correo`,
        `tiene_web` y `multi_unidad` = su moda (en empate, 0).
    """
    perfil = {"subtipo": SUBTIPO, "estrato": float(X_train["estrato"].median())}
    for c in ("tiene_tel", "tiene_correo", "tiene_web", "multi_unidad"):
        perfil[c] = int(X_train[c].mean() > 0.5)
    return perfil


def construir(malla: pd.DataFrame, ctx: matriz.Contexto, perfil: dict) -> pd.DataFrame:
    """La matriz X del mapa: las variables de ubicación de cada centro, más el perfil típico.

    Args:
        malla: con `h3`, `lat`, `lon` y `cve_mun` (las celdas que entran).
        ctx: `matriz.contexto_despliegue()`.
        perfil: `perfil_tipico()`.

    Returns:
        Las columnas de `matriz.columnas()`, con `id` = la celda H3.
    """
    puntos = malla.rename(columns={"h3": "id"})[["id", "lat", "lon", "cve_mun"]]
    X = matriz.construir(puntos, ctx, solo_ubicacion=True)
    for k, v in perfil.items():
        X[k] = v
    X = X[matriz.columnas()]
    matriz.verificar_columnas(X)
    return X
