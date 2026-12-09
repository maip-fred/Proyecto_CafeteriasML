"""Pruebas de la malla H3 del despliegue (PLAN.md §10.6)."""

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
import pytest
import test_fugas
from shapely.geometry import box

from cafes import malla, matriz, movilidad

LAT, LON = 19.4, -99.1


def test_celdas_entran_por_ageb_o_por_cercania():
    centro = h3.latlng_to_cell(LAT, LON, 9)
    ids = sorted(h3.grid_disk(centro, 12))  # unas 470 celdas, de unos 2.5 km de radio
    ageb = gpd.GeoDataFrame(
        geometry=[box(LON - 0.003, LAT - 0.003, LON + 0.003, LAT + 0.003)], crs=4326
    )
    lejos = h3.cell_to_latlng(ids[0])
    universo = pd.DataFrame({"lat": [lejos[0]], "lon": [lejos[1]]})
    c = malla.celdas(ageb, universo, ids=ids).set_index("h3")
    assert c.loc[centro, "toca_ageb"] and c.loc[centro, "entra"]
    assert c.loc[ids[0], "cerca_estab"] and c.loc[ids[0], "entra"]  # sin AGEB, pero con un negocio
    # Entra si toca una AGEB o tiene un negocio a 1 km o menos; las demás quedan fuera.
    assert (c["entra"] == (c["toca_ageb"] | c["cerca_estab"])).all()
    assert (~c["entra"]).sum() > 0


def test_perfil_tipico():
    X = pd.DataFrame(
        {
            "estrato": [0, 0, 1, 3],
            "tiene_tel": [1, 1, 1, 0],
            "tiene_correo": [0, 0, 0, 1],
            "tiene_web": [1, 1, 0, 0],  # empate: 0
            "multi_unidad": [0, 0, 0, 0],
        }
    )
    assert malla.perfil_tipico(X) == {
        "subtipo": "cafe",
        "estrato": 0.5,
        "tiene_tel": 1,
        "tiene_correo": 0,
        "tiene_web": 0,
        "multi_unidad": 0,
    }


def test_la_x_del_mapa_tiene_las_columnas_del_modelo():
    ctx = test_fugas.contexto_de_juguete()
    celda = h3.latlng_to_cell(LAT, LON, 9)
    m = pd.DataFrame({"h3": [celda], "lat": [LAT], "lon": [LON], "cve_mun": ["015"]})
    perfil = {
        "subtipo": "cafe",
        "estrato": 0.0,
        "tiene_tel": 0,
        "tiene_correo": 0,
        "tiene_web": 0,
        "multi_unidad": 0,
    }
    X = malla.construir(m, ctx, perfil)
    assert list(X.columns) == matriz.columnas() and X["id"].iat[0] == celda
    assert X["subtipo"].iat[0] == "cafe" and X["tiene_tel"].iat[0] == 0
    # Una celda no es un negocio del DENUE: no se excluye a sí misma y cuenta a la cafetería P.
    assert X["comp_indep_a1"].iat[0] == 2


@pytest.mark.datos
def test_malla_real():
    ids = malla.celdas_cdmx()
    area = sum(h3.cell_area(c, unit="km^2") for c in ids)
    assert 1400 < area < 1600  # la CDMX mide unos 1,486 km²
    assert set(malla.alcaldias(np.array([19.4326]), np.array([-99.1332]))) == {"015"}  # el Zócalo
    e = movilidad.abiertas_en(movilidad.estaciones(), "2025-05-31", movilidad.cierres())
    assert "Observatorio" not in set(e.loc[e["sistema"] == "Metro", "nombre"])
