"""Pruebas de la tabla de fuentes y de los indicadores de calidad (PLAN.md §9.2 y §9.3)."""

import numpy as np
import pandas as pd
import pytest

from cafes import calidad


def _edicion():
    """Edición de juguete: un duplicado por nombre y punto, un punto compartido por 3 y una fecha censurada."""
    return pd.DataFrame(
        {
            "id": ["1", "2", "3", "4", "5"],
            "nom_estab": ["CAFE A", "cafe a ", "TACOS", "PAN", "JUGOS"],
            "codigo_act": ["722515", "722515", "722514", "311812", "722515"],
            "per_ocu": pd.Categorical(
                ["0 a 5 personas", None, "0 a 5 personas", "6 a 10 personas", "0 a 5 personas"]
            ),
            "tipo_unidad": ["Fijo", "Fijo", "Semifijo", "Fijo", "Fijo"],
            "lat": [19.4, 19.4, 19.4, 19.5, 10.2584],
            "lon": [-99.1, -99.1, -99.1, -99.2, -124.4455],
            "fecha_alta": pd.PeriodIndex(
                ["2010-07", "2019-05", "2026-01", "2016-02", "2019-01"], freq="M"
            ),
        }
    )


def test_fecha_de_cada_edicion():
    assert calidad.fecha_edicion("2020_11") == pd.Period("2020-11", freq="M")
    assert calidad.fecha_edicion("2015") == pd.Period("2015-02", freq="M")


def test_puntos_compartidos():
    d = _edicion()
    assert list(calidad.compartidos(d["lat"], d["lon"], d["lat"], d["lon"])) == [3, 3, 3, 1, 1]


def test_calidad_de_una_edicion(monkeypatch):
    d = _edicion()
    monkeypatch.setattr(calidad.geo, "dentro_cdmx", lambda lat, lon: np.asarray(lat) > 15)
    q = calidad.calidad_edicion(d, "2020_11")
    assert q["filas"] == 5 and q["duplicados_id"] == 0
    assert q["duplicados_nombre_coord"] == 2  # "CAFE A" y "cafe a " en el mismo punto
    assert q["fuera_cdmx"] == 1  # el punto del Pacífico
    assert q["pct_semifijo"] == pytest.approx(20.0)
    assert q["pct_estrato_vacio"] == pytest.approx(20.0)
    assert q["pct_punto_compartido_3"] == pytest.approx(60.0)
    assert q["cafeterias_722515"] == 3 and q["cafeterias_fijas"] == 3
    assert q["pct_fecha_censurada"] == pytest.approx(20.0)
    assert q["fecha_posterior"] == 1  # 2026-01 es posterior a la edición 11/2020


def test_vacios_cuenta_cadenas_vacias():
    d = pd.DataFrame({"a": ["x", "", None, " "], "b": [1.0, np.nan, 2.0, 3.0]})
    v = calidad.vacios(d)
    assert v["a"] == pytest.approx(75.0) and v["b"] == pytest.approx(25.0)


@pytest.mark.datos
def test_fuentes_reales_coinciden_con_el_inventario():
    f = calidad.tabla_fuentes().set_index("fuente")
    assert f.loc["denue_2020_11", "filas"] == "474,328"
    assert f.loc["denue_2010", "filas"] == "416,898"
    assert (f["tipo"] == "descarga").sum() == 18
    # la afluencia del Metro es opcional: puede no estar en data/raw
    assert f.loc["metro_afluencia_2019", "filas"].startswith(("página", "falta"))
