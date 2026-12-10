"""Pruebas del primer paso de la selección de variables (PLAN.md §10.4): pares con |r| > 0.9."""

import numpy as np
import pandas as pd

from cafes import seleccion


def _x():
    rng = np.random.default_rng(0)
    base = rng.normal(size=200)
    return pd.DataFrame(
        {
            "a": base,
            "b": base * 2 + 1,  # repetida de a (r = 1)
            "c": base**3,  # mismo orden que a: Spearman 1, Pearson menor
            "d": rng.normal(size=200),  # independiente
            "zona": "x",  # no numérica: no entra
        }
    )


def test_pares_por_rangos():
    p = seleccion.pares_correlacionados(_x())
    assert {frozenset(x) for x in zip(p["a"], p["b"], strict=True)} == {
        frozenset("ab"),
        frozenset("ac"),
        frozenset("bc"),
    }
    assert (p["r"].abs() > 0.9).all()


def test_se_queda_la_protegida_y_si_no_la_primera_del_diccionario():
    orden = ["a", "b", "c", "d", "zona"]
    quedan, t = seleccion.quitar_correlacionadas(_x(), orden, protegidas={"b": "H1"})
    assert quedan == ["b", "d", "zona"]  # b la usa H1; c sale contra b; d y zona no se tocan
    assert set(t["sale"]) - {""} == {"a", "c"}
    assert (t["motivo"] == "una de las dos ya salió").sum() == 1
    quedan, _ = seleccion.quitar_correlacionadas(_x(), orden, protegidas={})
    assert quedan == ["a", "d", "zona"]  # sin protegidas, gana la primera del diccionario


def test_las_protegidas_existen_en_el_diccionario():
    from cafes import variables

    assert set(seleccion.PROTEGIDAS) <= set(variables.diccionario()["variable"])


def test_pasos_2_y_3_encuentran_la_variable_con_senal():
    """Con la cohorte de juguete, solo `dist_metro` tiene señal: L1 y permutación la ven."""
    import test_modelos as tm

    from cafes import modelos

    d = tm.datos_de_juguete(500)
    cv, _ = modelos.folds(d)
    l1 = seleccion.ruta_l1(d.X, d.y, d.vars_modelo, cv, cs=6, n_jobs=1)
    assert l1["por_variable"].loc["dist_metro", "l1_la_conserva"]
    assert set(l1["por_variable"].index) == set(
        d.vars_modelo
    )  # one-hot e indicadores, a su variable
    assert l1["ruta"].shape[0] == 6
    perm = seleccion.permutacion_rf(d.X, d.y, d.vars_modelo, cv, n_jobs=1, arboles=50)
    assert (
        perm["importancia"].idxmax() == "dist_metro"
        and perm.loc["dist_metro", "folds_positiva"] == 5
    )


def test_tabla_final_sale_solo_si_las_dos_senales_coinciden():
    l1 = pd.DataFrame({"l1_la_conserva": [False, False, True, False]}, index=list("abcd"))
    perm = pd.DataFrame({"importancia": [-0.01, 0.02, -0.01, 0.0]}, index=list("abcd"))
    paso1 = pd.DataFrame(
        [{"a": "x", "b": "e", "r": 0.95, "se_queda": "e", "sale": "x", "motivo": ""}]
    )
    t = seleccion.tabla_final(
        list("abcd") + ["e"], l1, perm, paso1, protegidas={"d": "H1"}
    ).set_index("variable")
    assert not t.loc["a", "entra"]  # L1 en cero y permutación ≤ 0
    assert t.loc["b", "entra"] and t.loc["c", "entra"]  # basta una señal
    assert t.loc["d", "entra"] and t.loc["d", "motivo"] == "la usa H1"  # protegida
    assert not t.loc["x", "entra"] and t.loc["x", "motivo"].startswith("paso 1")


def test_columna_a_variable():
    vs = ["comp_indep_a1", "alcaldia", "dist_metro"]
    assert seleccion._variable_de_columna("conteo__comp_indep_a1", vs) == "comp_indep_a1"
    assert seleccion._variable_de_columna("categorica__alcaldia_015", vs) == "alcaldia"
    assert (
        seleccion._variable_de_columna("faltante__missingindicator_dist_metro", vs) == "dist_metro"
    )


def test_tabla_final_ignora_las_filas_del_paso_1_sin_variable_que_sale():
    salidas = pd.DataFrame(
        {
            "a": ["x", "y"],
            "b": ["z", "w"],
            "r": [0.95, 0.91],
            "se_queda": ["x", np.nan],
            "sale": ["z", np.nan],
        }
    )
    l1 = pd.DataFrame({"l1_la_conserva": [True]}, index=["x"])
    perm = pd.DataFrame({"importancia": [0.01]}, index=["x"])
    t = seleccion.tabla_final(["x"], l1, perm, salidas, protegidas={})
    assert t["variable"].tolist() == ["x", "z"]
