"""Pruebas de las variables de movilidad (PLAN.md §10.2): solo cuentan las estaciones abiertas en t0."""

import pandas as pd
import pytest

from cafes import movilidad

LAT, LON = 19.4, -99.1


def _estaciones():
    filas = [
        ("Metro", "01", "Centro", 1969, 0.002, "año del archivo"),  # ~222 m
        ("Metrobús", "01", "Norte", 2005, 0.004, "año del archivo"),  # ~445 m
        (
            "Metrobús",
            "04",
            "Norte",
            2012,
            0.0043,
            "año del archivo",
        ),  # transbordo a ~33 m de la otra
        ("Metrobús", "05", "Nueva", 2020, 0.001, "año del archivo"),  # abrió después de t0
        ("Metrobús", "04", "Renombrada", None, 0.006, "manual: si"),  # ~667 m
        ("Metrobús", "04", "Dudosa", None, 0.0005, "sin verificar"),
        ("Metrobús", "04", "Plan 2022", None, 0.0005, "manual: no"),
    ]
    return pd.DataFrame(
        [
            {
                "sistema": s,
                "linea": li,
                "nombre": n,
                "anio": a,
                "lat": LAT + d,
                "lon": LON,
                "regla_t0_a": r,
            }
            for s, li, n, a, d, r in filas
        ]
    )


def test_solo_abiertas_en_t0():
    a = movilidad.abiertas_en_t0_a(_estaciones(), 2019)
    assert set(a["nombre"]) == {"Centro", "Norte", "Renombrada"}


def test_transbordo_se_cuenta_una_vez():
    a = movilidad.abiertas_en_t0_a(_estaciones(), 2019)
    assert len(movilidad.unicas(a)) == 3


def test_variables_de_movilidad():
    a = movilidad.abiertas_en_t0_a(_estaciones(), 2019)
    X = movilidad.variables_movilidad(pd.DataFrame({"lat": [LAT], "lon": [LON]}), a).iloc[0]
    assert X["dist_metro"] == pytest.approx(222.4, abs=1)
    assert X["dist_mb"] == pytest.approx(444.8, abs=1)  # la de 2020 y la dudosa no cuentan
    assert X["n_est_800"] == 3  # Centro, Norte (una vez) y Renombrada


@pytest.mark.datos
def test_estaciones_reales():
    e = movilidad.estaciones()
    a = movilidad.abiertas_en_t0_a(e)
    assert (a["sistema"] == "Metro").sum() == 195  # todas abrieron en 2012 o antes
    assert not (a["anio"] > 2019).any()  # ni la Línea 5 de 2020 ni nada posterior
    assert ((e["sistema"] == "Metrobús") & (e["anio"] == 2020)).sum() == 26
    assert set(e.loc[e["regla_t0_a"] == "sin verificar", "nombre"]) == {
        "Eje Central",
        "Buenavista II",
    }
    assert {"La Merced", "Archivo General", "Terminal San Lázaro"} <= set(a["nombre"])
