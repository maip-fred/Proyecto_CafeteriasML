"""Pruebas de la interpolación del Censo por área (PLAN.md §10.2).

Dos AGEB cuadradas de 1 km × 1 km comparten un borde, y el círculo de 500 m se centra en ese
borde: la mitad del círculo cae en cada una, así que cada AGEB aporta (π·500²/2)/1,000,000 de su
conteo.
"""

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box

from cafes import censo, geo

LAT, LON = 19.4, -99.1


def _ageb(suprimir=False):
    x, y = geo.a_metros([LAT], [LON])[0]
    datos = pd.DataFrame(
        {
            "cvegeo": ["A1", "A2"],
            "POBTOT": [1000.0, 3000.0],
            "P_18A24": [100.0, 500.0],
            "P_15YMAS": [800.0, 2000.0],
            "GRAPROES": [10.0, 12.0],
            "VPH_INTER": [100.0, 300.0],
            "VPH_AUTOM": [50.0, np.nan if suprimir else 150.0],
            "TVIVPARHAB": [200.0, 300.0],
        }
    )
    geom = [box(x - 1000, y - 500, x, y + 500), box(x, y - 500, x + 1000, y + 500)]
    return gpd.GeoDataFrame(datos, geometry=geom, crs=geo.EPSG_METROS)


def _punto():
    return pd.DataFrame({"lat": [LAT], "lon": [LON]})


def test_conteos_y_cocientes_por_area():
    r = censo.interpolar(_punto(), _ageb()).iloc[0]
    w = np.pi * 500**2 / 2 / 1e6
    assert r["pob_500"] == pytest.approx(w * 4000, rel=0.01)
    assert r["p18a24_500"] == pytest.approx(
        600 / 4000 * 100, rel=1e-6
    )  # el peso es igual en las dos
    assert r["escolaridad_500"] == pytest.approx((10 * 800 + 12 * 2000) / 2800, rel=1e-6)
    assert r["internet_500"] == pytest.approx(400 / 500 * 100, rel=1e-6)
    assert r["cobertura_500"] == pytest.approx(1.0, abs=0.01)


def test_una_ageb_suprimida_no_entra_en_ese_cociente():
    r = censo.interpolar(_punto(), _ageb(suprimir=True)).iloc[0]
    assert r["auto_500"] == pytest.approx(50 / 200 * 100, rel=1e-6)  # solo A1
    assert r["internet_500"] == pytest.approx(80.0, rel=1e-6)  # este no cambia


def test_punto_sin_ageb_cerca():
    lejos = pd.DataFrame({"lat": [LAT + 0.1], "lon": [LON]})
    r = censo.interpolar(lejos, _ageb()).iloc[0]
    assert r["pob_500"] == 0 and r["cobertura_500"] == 0 and np.isnan(r["internet_500"])


@pytest.mark.datos
def test_ageb_reales():
    """De las 2,433 AGEB urbanas del Censo, 2 no tienen polígono en la capa 09a (7,108 personas)."""
    a = censo.ageb_con_datos()
    assert len(a) == 2431 and a["POBTOT"].notna().all()
    faltan = set(censo.leer_ageb_2020()["cvegeo"]) - set(a["cvegeo"])
    assert faltan == censo.AGEB_SIN_POLIGONO
