"""Distancias y vecinos en coordenadas geográficas (PLAN.md §5.2).

Todo en metros, con haversine sobre una esfera de radio medio terrestre. A la escala de la CDMX
el error frente al elipsoide es despreciable para radios de decenas o cientos de metros.
"""

from functools import cache

import geopandas as gpd
import numpy as np
from pyproj import Transformer
from sklearn.neighbors import BallTree

from cafes import config

RADIO_TIERRA_M = 6_371_008.8
"""Radio medio de la Tierra (IUGG), en metros."""


EPSG_METROS = 6372
"""México ITRF2008 / LCC: la proyección en metros del proyecto (bloques, áreas y círculos)."""

_A_METROS = Transformer.from_crs(4326, EPSG_METROS, always_xy=True)


def a_metros(lat, lon) -> np.ndarray:
    """Coordenadas en grados → metros en EPSG:6372, como arreglo n × 2 (x, y)."""
    x, y = _A_METROS.transform(np.asarray(lon, dtype=float), np.asarray(lat, dtype=float))
    return np.column_stack([x, y])


def haversine_m(lat1, lon1, lat2, lon2) -> np.ndarray:
    """Distancia en metros entre pares de puntos (vectorizada; acepta escalares o arreglos)."""
    lat1, lon1, lat2, lon2 = (
        np.radians(np.asarray(x, dtype=float)) for x in (lat1, lon1, lat2, lon2)
    )
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA_M * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def arbol(lat, lon) -> BallTree:
    """Construye un `BallTree` con métrica haversine a partir de latitudes y longitudes en grados."""
    return BallTree(np.radians(np.column_stack([lat, lon])), metric="haversine")


def vecinos_en_radio(tree: BallTree, lat, lon, radio_m: float) -> tuple[np.ndarray, np.ndarray]:
    """Para cada punto, los índices de los puntos del árbol a `radio_m` o menos y sus distancias (m)."""
    consulta = np.radians(np.column_stack([lat, lon]))
    ind, dist = tree.query_radius(consulta, r=radio_m / RADIO_TIERRA_M, return_distance=True)
    return ind, np.array([d * RADIO_TIERRA_M for d in dist], dtype=object)


@cache
def contorno_cdmx() -> gpd.GeoSeries:
    """Polígono de la CDMX (Marco Geoestadístico 2020, capa `09ent`), en EPSG:4326."""
    ruta = config.RAW / "marco_geo" / "09_ciudaddemexico.zip"
    ent = gpd.read_file(f"zip://{ruta}!conjunto_de_datos/09ent.shp")
    return ent.to_crs(4326).geometry


def dentro_cdmx(lat, lon) -> np.ndarray:
    """Indica qué puntos (en grados) caen dentro del contorno de la CDMX; NaN cuenta como fuera."""
    lat, lon = np.asarray(lat, dtype=float), np.asarray(lon, dtype=float)
    ok = np.isfinite(lat) & np.isfinite(lon)
    puntos = gpd.GeoSeries(gpd.points_from_xy(lon[ok], lat[ok]), crs=4326)
    salida = np.zeros(len(lat), dtype=bool)
    salida[ok] = puntos.within(contorno_cdmx().union_all()).to_numpy()
    return salida
