"""Pruebas de las zonas con K-Means [Nv2], con datos sintéticos."""

import numpy as np
import pandas as pd

from cafes import zonas


def _X(n_por_grupo=60, semilla=0):
    """Tres grupos claros: oficinas, residencial denso y periferia."""
    rng = np.random.default_rng(semilla)
    base = {c: rng.lognormal(2, 0.2, 3 * n_por_grupo) for c in zonas.columnas()}
    X = pd.DataFrame(base)
    g = np.repeat([0, 1, 2], n_por_grupo)
    X.loc[g == 0, "oficinas_pd_500"] *= 50
    X.loc[g == 1, "pob_500"] = rng.normal(25_000, 500, n_por_grupo)
    X.loc[g != 1, "pob_500"] = rng.normal(8_000, 500, 2 * n_por_grupo)
    X.loc[g == 2, "dist_metro"] *= 40
    X.loc[3, "afluencia_metro"] = np.nan  # un faltante se imputa
    return X, g


def test_elegir_k_respeta_el_rango():
    X, _ = _X()
    t = zonas.elegir_k(X, ks=range(2, 7))
    assert t["elegida"].sum() == 1
    assert zonas.K_REGLA[0] <= int(t.loc[t["elegida"], "k"].iloc[0]) <= zonas.K_REGLA[1]
    assert {"inercia", "silueta", "davies_bouldin"} <= set(t.columns)


def test_ajustar_asignar_y_nombrar():
    X, g = _X()
    m = zonas.ajustar(X, 3)
    z = zonas.asignar(m, X)
    # cada grupo cae entero en una zona
    assert all(len(set(z[g == k])) == 1 for k in range(3))
    c = zonas.centroides(m)
    n = zonas.nombres(c)
    assert n[z[g == 0][0]] == "Corredor de oficinas"
    assert n[z[g == 2][0]].startswith("Periferia")
    assert n.is_unique


def test_nombres_repetidos_se_numeran():
    c = pd.DataFrame(0.0, index=[0, 1], columns=zonas.columnas())
    assert zonas.nombres(c).tolist() == ["Mixta de nivel medio 1", "Mixta de nivel medio 2"]


def test_cierre_por_zona():
    zona = np.repeat([0, 1], 100)
    y = np.r_[np.zeros(50), np.ones(50), np.ones(100)].astype(int)  # la zona 0 cierra 50%
    t = zonas.cierre_por_zona(zona, y, np.tile(np.arange(20), 10), n=200).set_index("zona")
    assert t.loc[0, "cierre"] == 0.5
    assert t.loc[1, "cierre"] == 0.0
    assert t.loc[0, "ic_inf"] < 0.5 < t.loc[0, "ic_sup"]
