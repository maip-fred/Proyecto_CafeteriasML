"""Variables del Censo de Población por AGEB, interpoladas por área en círculos (PLAN.md §10.2).

Reglas del Censo (§10.2):

- Solo las filas de AGEB (en el archivo de 2020, manzana "000" y AGEB distinta de "0000"). Los
  totales de entidad, municipio y localidad se descartan. Los valores suprimidos (`*`, `N/D`) son
  faltantes.
- **Conteos** (como `POBTOT`): cada AGEB aporta su conteo × (área de la AGEB dentro del círculo /
  área de la AGEB), en EPSG:6372. Se supone que la población está repartida de forma pareja dentro
  de cada AGEB.
- **Porcentajes y promedios:** se ponderan por su denominador, repartido igual. Una AGEB con el
  numerador o el denominador suprimido no entra en ese cociente.

El Censo 2020 es el de la cohorte A y del despliegue (§1.4.1). Solo cubre AGEB de la CDMX: cerca
del límite con el Estado de México, parte del círculo queda sin datos (`cobertura_500`).
"""

import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd

from cafes import config, geo

RADIO_M = 500.0

AGEB_SIN_POLIGONO = {"0901101101107", "0901201351227"}
"""AGEB del Censo 2020 sin polígono en la capa `09a` del Marco 2020: 3,050 y 4,058 personas, el
0.08% de la población urbana. La segunda solo tiene polígonos por manzana (capa `09m`). Se dejan
fuera y se declaran como limitación."""

COLUMNAS = ["POBTOT", "P_18A24", "P_15YMAS", "GRAPROES", "VPH_INTER", "VPH_AUTOM", "TVIVPARHAB"]
"""Columnas del Censo que se usan (diccionario de datos del INEGI, CPV 2020)."""

DICCIONARIO = {
    "pob_500": (
        "Población residente dentro del círculo de 500 m (también es su densidad)",
        "personas",
    ),
    "p18a24_500": ("Porcentaje de la población de 18 a 24 años en el círculo", "%"),
    "escolaridad_500": ("Grado promedio de escolaridad de la población de 15 años o más", "años"),
    "internet_500": ("Porcentaje de viviendas particulares habitadas con internet", "%"),
    "auto_500": ("Porcentaje de viviendas particulares habitadas con automóvil o camioneta", "%"),
}
"""Variable → (descripción, unidad), para el diccionario de datos."""


RUTAS_CENSO = {
    2020: config.RAW / "censo2020" / "ageb_mza_urbana_09_cpv2020_csv.zip",
    2010: config.RAW / "censo2010" / "resageburb_09_2010_csv.zip",
}
"""El archivo de resultados por AGEB urbana de cada censo (2010: cohorte B [Nv2])."""

AGEB_2010_SIN_POLIGONO_2020 = {"0900500012502", "0901600010938"}
"""Las 2 de 2,432 AGEB del Censo 2010 cuya clave ya no está en el Marco 2020 (sin población)."""


def leer_ageb(anio: int = 2020) -> pd.DataFrame:
    """Las filas de AGEB urbana de un censo de la CDMX, con `cvegeo` y las `COLUMNAS` numéricas.

    El de 2010 trae las mismas columnas en minúsculas y con BOM; se leen igual.
    """
    with zipfile.ZipFile(RUTAS_CENSO[anio]) as zf:
        n = next(x for x in zf.namelist() if x.endswith(".csv") and "conjunto_de_datos" in x)
        d = pd.read_csv(zf.open(n), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    d.columns = [c.upper() for c in d.columns]
    d = d[(d["MZA"] == "000") & (d["AGEB"] != "0000")].copy()
    d["cvegeo"] = d["ENTIDAD"] + d["MUN"] + d["LOC"] + d["AGEB"]
    for c in COLUMNAS:
        d[c] = pd.to_numeric(d[c].replace({"*": None, "N/D": None, "": None}), errors="coerce")
    return d[["cvegeo", *COLUMNAS]].reset_index(drop=True)


def leer_ageb_2020() -> pd.DataFrame:
    """Las filas de AGEB urbana del Censo 2020 (`leer_ageb(2020)`)."""
    return leer_ageb(2020)


def poligonos_ageb_2020() -> gpd.GeoDataFrame:
    """Polígonos de las AGEB urbanas (Marco Geoestadístico 2020, capa `09a`), en EPSG:6372."""
    ruta = config.RAW / "marco_geo" / "09_ciudaddemexico.zip"
    g = gpd.read_file(f"zip://{ruta}!conjunto_de_datos/09a.shp")
    return g.rename(columns={"CVEGEO": "cvegeo"})[["cvegeo", "geometry"]].to_crs(geo.EPSG_METROS)


def interpolar(
    puntos: pd.DataFrame, ageb: gpd.GeoDataFrame, radio: float = RADIO_M
) -> pd.DataFrame:
    """Variables del Censo en un círculo de `radio` metros alrededor de cada punto.

    Args:
        puntos: con `lat` y `lon` (grados).
        ageb: polígonos en EPSG:6372 con `cvegeo` y las `COLUMNAS` (la unión de
            `poligonos_ageb_2020()` y `leer_ageb_2020()`).
        radio: el radio del círculo, en metros.

    Returns:
        Con el índice de `puntos`: las columnas de `DICCIONARIO` y `cobertura_500`, la fracción
        del círculo cubierta por AGEB con datos (diagnóstico; no es una variable del modelo).
    """
    xy = geo.a_metros(puntos["lat"], puntos["lon"])
    circ = gpd.GeoDataFrame(
        {"punto": np.arange(len(puntos))},
        geometry=gpd.points_from_xy(xy[:, 0], xy[:, 1]).buffer(radio, quad_segs=32),
        crs=geo.EPSG_METROS,
    )
    a = ageb.assign(area_ageb=ageb.geometry.area)
    inter = gpd.overlay(circ, a, how="intersection", keep_geom_type=True)
    w = inter.geometry.area / inter["area_ageb"]
    t = pd.DataFrame({"punto": inter["punto"], "w": w, "area": inter.geometry.area})
    for c in COLUMNAS:
        t[c] = inter[c].to_numpy() * w.to_numpy()
    t["grado_x_p15"] = inter["GRAPROES"].to_numpy() * inter["P_15YMAS"].to_numpy() * w.to_numpy()

    def cociente(num: str, den: str, escala: float) -> pd.Series:
        """Σ numerador / Σ denominador por punto, solo con las AGEB que tienen los dos."""
        ok = t[num].notna() & t[den].notna()
        g = t[ok].groupby("punto")
        return g[num].sum() / g[den].sum().replace(0, np.nan) * escala

    g = t.groupby("punto")
    out = pd.DataFrame(index=pd.RangeIndex(len(puntos), name="punto"))
    out["pob_500"] = g["POBTOT"].sum()
    out["p18a24_500"] = cociente("P_18A24", "POBTOT", 100)
    out["escolaridad_500"] = cociente("grado_x_p15", "P_15YMAS", 1)
    out["internet_500"] = cociente("VPH_INTER", "TVIVPARHAB", 100)
    out["auto_500"] = cociente("VPH_AUTOM", "TVIVPARHAB", 100)
    out["cobertura_500"] = g["area"].sum() / (np.pi * radio**2)
    out["pob_500"] = out["pob_500"].fillna(0.0)
    out["cobertura_500"] = out["cobertura_500"].fillna(0.0).clip(upper=1.0)
    out.index = puntos.index
    return out


def ageb_con_datos(anio: int = 2020) -> gpd.GeoDataFrame:
    """Polígonos de AGEB unidos con los datos de un censo (las AGEB sin polígono se reportan).

    Para 2010 [Nv2] se usan los polígonos del Marco 2020 con la misma clave: el Marco 2010 ya no se
    puede descargar del INEGI, y 2,430 de las 2,432 AGEB de 2010 conservan su clave en 2020, con el
    100% de la población (D27). Las fronteras pueden haber cambiado un poco; se declara.
    """
    pol, dat = poligonos_ageb_2020(), leer_ageb(anio)
    return pol.merge(dat, on="cvegeo", how="inner", validate="one_to_one")
