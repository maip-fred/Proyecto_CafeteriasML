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
