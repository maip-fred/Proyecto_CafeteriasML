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


def test_abiertas_en_una_fecha_con_cierres():
    e = _estaciones()
    e["abierta_desde"] = [None, None, None, None, "2012-04-01", None, "2022-12-01"]
    cerradas = pd.DataFrame(
        {
            "sistema": ["Metro"],
            "linea": ["01"],
            "nombre": ["Centro"],
            "cerrada_desde": ["2023-11-09"],
            "reabierta": ["2025-11-16"],
        }
    )
    a = movilidad.abiertas_en(e, "2025-05-31", cerradas)
    # La de 2020 y la de 2022 ya abrieron; Centro está cerrada; la dudosa no cuenta.
    assert set(a["nombre"]) == {"Norte", "Nueva", "Renombrada", "Plan 2022"}
    assert "Centro" in set(movilidad.abiertas_en(e, "2025-11-16", cerradas)["nombre"])  # ya reabrió
    # Un año del archivo igual al de la fecha solo cuenta si la fecha es el 31 de diciembre.
    assert "Nueva" not in set(movilidad.abiertas_en(e, "2020-06-30")["nombre"])
    assert "Nueva" in set(movilidad.abiertas_en(e, "2020-12-31")["nombre"])


@pytest.mark.datos
def test_abiertas_en_coincide_con_la_regla_de_la_cohorte_a():
    e = movilidad.estaciones()
    a = movilidad.abiertas_en(e, "2019-12-31", movilidad.cierres())
    b = movilidad.abiertas_en_t0_a(e)
    pd.testing.assert_frame_equal(a, b)
    d = movilidad.abiertas_en(e, "2025-05-31", movilidad.cierres())
    linea1 = set(d.loc[(d["sistema"] == "Metro") & (d["linea"] == "01"), "nombre"])
    assert {"Juanacatlán", "Tacubaya", "Observatorio"}.isdisjoint(linea1) and len(linea1) == 17
    assert ((d["sistema"] == "Metro") & (d["nombre"] == "Tacubaya")).sum() == 2  # Líneas 7 y 9


def test_afluencia_de_la_estacion_de_metro_mas_cercana():
    a = movilidad.abiertas_en_t0_a(_estaciones(), 2019)
    puntos = pd.DataFrame({"lat": [LAT, LAT + 0.0021], "lon": [LON, LON]})
    sin = movilidad.variables_movilidad(puntos, a)
    assert sin["afluencia_metro"].isna().all()  # sin la tabla de afluencia, queda vacía
    con = movilidad.variables_movilidad(puntos, a, pd.Series({"centro": 12_000.0}))
    assert con["afluencia_metro"].tolist() == [12_000.0, 12_000.0]  # la única de Metro: Centro
    vacia = movilidad.variables_movilidad(puntos, a, pd.Series({"otra": 5.0}))
    assert vacia["afluencia_metro"].isna().all()  # una estación sin dato queda faltante


@pytest.mark.datos
def test_afluencia_real_empareja_todas_las_estaciones():
    from cafes import afluencia

    e = movilidad.estaciones()
    capa = set(e.loc[e["sistema"] == "Metro", "nombre"].map(afluencia.normalizar))
    for anio in (2014, 2019, 2024):
        s = afluencia.por_estacion(anio)
        assert set(s.index) == capa, anio
    sin_dato = set(afluencia.por_estacion(2024).index[afluencia.por_estacion(2024).isna()])
    # el tramo poniente de la Línea 1, cerrado todo 2024; Tacubaya no, porque tiene las líneas 7 y 9
    assert sin_dato == {
        "chapultepec",
        "cuauhtemoc",
        "insurgentes",
        "juanacatlan",
        "observatorio",
        "sevilla",
    }
