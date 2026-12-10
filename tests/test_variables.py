"""Pruebas de las variables del DENUE (PLAN.md §10.2), con un barrio de juguete.

0.001° de latitud son unos 111 m, así que cada vecino cae en un anillo conocido.
"""

import numpy as np
import pandas as pd
import pytest

from cafes import variables

LAT, LON = 19.4, -99.1


def _est(id_, dlat, codigo, tipo="Fijo", cadena=False, po=3.0, rs="", dlon=0.0):
    return {
        "id": id_,
        "nom_estab": f"N{id_}",
        "raz_social": rs,
        "codigo_act": codigo,
        "tipo_unidad": tipo,
        "lat": LAT + dlat,
        "lon": LON + dlon,
        "per_ocu_medio": po,
        "es_cadena": cadena,
        "rs_norm": rs,
    }


def _t0():
    return pd.DataFrame(
        [
            _est("P", 0.0, "722515", rs="cafes"),  # la propia cafetería: no se cuenta
            _est("I1", 0.001, "722515"),  # independiente a ~111 m → a1
            _est("I2", 0.003, "722515"),  # independiente a ~334 m → a2
            _est("I3", 0.020, "722515"),  # a ~2.2 km: fuera de los anillos
            _est("C1", 0.002, "722515", cadena=True),  # cadena a ~222 m → a1
            _est("S1", 0.004, "722515", tipo="Semifijo"),  # semifijo a ~445 m
            _est("O1", 0.005, "541110", po=20.0),  # oficina a ~556 m → a3, fuera de los 500 m
            _est("U1", 0.0, "611310", dlon=0.001),  # universidad a ~105 m: univ, no educ
            _est("E1", 0.0018, "611111"),  # escuela a ~200 m → educ_a1
            _est("R1", 0.0027, "722511"),  # restaurante a ~300 m → restaurantes_a2
            _est("X1", 0.0, "722515", rs="cafes", dlon=0.05),  # misma razón social, lejos
        ]
    )


def _anterior():
    return pd.DataFrame(
        [
            _est("H1", 0.0009, "722515"),  # cafetería de 2015 que siguió
            _est("H2", 0.0018, "722515"),  # cafetería de 2015 que cerró
            _est("H3", 0.0010, "461110"),  # otro negocio de 2015
        ]
    )


def _puntos():
    return pd.DataFrame(
        {
            "id": ["P"],
            "lat": [LAT],
            "lon": [LON],
            "cve_mun": ["015"],
            "nom_estab": ["CAFE LA ESQUINA"],
            "per_ocu": ["0 a 5 personas"],
            "tiene_tel": [True],
            "tiene_correo": [False],
            "tiene_web": [False],
        }
    )


@pytest.fixture
def X():
    ant = _anterior()
    y_hist = pd.Series([1, 0], index=ant.index[:2])
    return variables.construir_variables(_puntos(), _t0(), ant, anios=5.75, y_hist=y_hist).iloc[0]


def test_competencia_y_cadenas(X):
    assert (X["comp_indep_a1"], X["comp_indep_a2"], X["comp_indep_a3"]) == (1, 1, 0)
    assert X["dist_indep"] == pytest.approx(111.2, abs=1)
    assert (X["cadenas_a1"], X["cadena_250"]) == (1, 1)
    assert X["dist_cadena"] == pytest.approx(222.4, abs=1)
    assert X["semifijos_500"] == 1


def test_demanda(X):
    assert X["oficinas_a3"] == 1 and X["oficinas_a1"] == 0
    assert X["oficinas_pd_500"] == 0  # la oficina está a más de 500 m
    assert X["univ_a1"] == 1 and X["educ_a1"] == 1  # 6113 no cuenta como educ
    assert X["restaurantes_a2"] == 1  # 722511 sí; 722515 no
    # Personal a 500 m o menos, sin la propia cafetería: I1, I2, C1, S1, U1, E1 y R1 (3 c/u)
    assert X["pob_diurna_500"] == pytest.approx(7 * 3.0)


def test_historia(X):
    n_t0, n_ant = 7, 3  # establecimientos a 500 m o menos, sin la propia cafetería
    assert X["delta_estab_500"] == pytest.approx((np.log1p(n_t0) - np.log1p(n_ant)) / 5.75)
    assert X["cierre_hist_500"] == pytest.approx(0.5)  # una de las dos cafeterías de 2015 cerró


def test_del_establecimiento(X):
    assert X["estrato"] == 0 and X["tiene_tel"] == 1 and X["tiene_web"] == 0
    assert X["subtipo"] == "cafe"
    assert X["multi_unidad"] == 1  # su razón social tiene otra unidad (X1)
    assert X["alcaldia"] == "015"


def test_250_metros_exactos_van_al_primer_anillo():
    vec = [(np.array([0, 1, 2]), np.array([250.0, 500.0, 500.1]))]
    assert variables._por_anillo(vec, np.ones(3, dtype=bool)).tolist() == [[1, 1, 1]]


def test_familias_por_prefijo():
    c = pd.Series(["611310", "611111", "722515", "722511", "931411", "513110"])
    assert variables.en_familia(c, *variables.FAMILIAS["educ"]).tolist() == [
        False,
        True,
        False,
        False,
        False,
        False,
    ]
    assert variables.en_familia(c, *variables.FAMILIAS["restaurantes"]).tolist() == [
        False,
        False,
        False,
        True,
        False,
        False,
    ]
    # Códigos del SCIAN 2023 de 05/2025 siguen en su familia
    assert variables.en_familia(c, *variables.FAMILIAS["oficinas"]).tolist() == [
        False,
        False,
        False,
        False,
        True,
        True,
    ]


def test_el_diccionario_cubre_todas_las_variables(X):
    assert set(variables.DICCIONARIO) == set(X.index) - {"id"}


def test_x_no_cambia_con_establecimientos_posteriores_a_t0():
    """PLAN.md §5.4: la X de un punto no cambia si aparecen establecimientos posteriores a t0."""
    ant = _anterior()
    y_hist = pd.Series([1, 0], index=ant.index[:2])
    base = variables.construir_variables(_puntos(), _t0(), ant, 5.75, y_hist)
    tarde = _t0()
    nuevos = pd.DataFrame([_est("N1", 0.0005, "722515"), _est("N2", 0.001, "541110", po=50.0)])
    nuevos["fecha_alta"] = pd.Period("2020-03", freq="M")  # entraron al directorio después de t0
    con_tardios = pd.concat([tarde, nuevos], ignore_index=True)
    filtrado = variables.hasta_t0(con_tardios, "2019-12-31")
    otra = variables.construir_variables(_puntos(), filtrado, ant, 5.75, y_hist)
    pd.testing.assert_frame_equal(base, otra)
    # Sin el filtro, sí cambiaría: la prueba detecta la fuga.
    sin_filtro = variables.construir_variables(_puntos(), con_tardios, ant, 5.75, y_hist)
    assert sin_filtro["comp_indep_a1"].iat[0] == base["comp_indep_a1"].iat[0] + 1


def test_personal_500_con_otro_valor_para_251_y_mas():
    t0 = _t0()
    grande = _est("G1", 0.0015, "541110", po=300.0)  # oficina de 251 y más a ~167 m
    t0 = pd.concat([t0, pd.DataFrame([grande])], ignore_index=True)
    ant = _anterior()
    y_hist = pd.Series([1, 0], index=ant.index[:2])
    X = variables.construir_variables(_puntos(), t0, ant, anios=5.75, y_hist=y_hist)
    base = variables.personal_500(_puntos(), t0, 300.0)
    alt = variables.personal_500(_puntos(), t0, 500.0)
    for c in ("oficinas_pd_500", "pob_diurna_500"):
        assert base[c].iloc[0] == X[c].iloc[0]  # con 300 da lo mismo que construir_variables
        assert alt[c].iloc[0] == base[c].iloc[0] + 200  # solo cambia la oficina grande
