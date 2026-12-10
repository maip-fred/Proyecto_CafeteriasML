"""Pruebas de las herramientas del EDA guiado por hipótesis."""

import numpy as np
import pandas as pd
import pytest

from cafes import eda


def test_wilson_conocido():
    lo, hi = eda.wilson(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-4)
    assert hi == pytest.approx(0.7634, abs=1e-4)
    assert eda.wilson(0, 20)[0] == pytest.approx(0, abs=1e-12)


def test_tasa_por_grupo():
    t = eda.tasa_por_grupo(["a", "a", "b", "b"], [1, 0, 1, 1]).set_index("grupo")
    assert t.loc["a", "cierre"] == 0.5 and t.loc["b", "cierre"] == 1.0
    assert t.loc["a", "n"] == 2


def test_diferencia_y_pendiente():
    rng = np.random.default_rng(0)
    n = 2000
    x = rng.random(n)
    cerro = (rng.random(n) < 0.3 + 0.4 * x).astype(int)
    bloque = rng.integers(0, 50, n)
    d = eda.diferencia(x > 0.5, cerro, bloque, n=300)
    assert d["excluye_0"] and d["ic_inf"] > 0
    p = eda.pendiente(x, cerro, bloque, n=300)
    assert p["ic_inf"] < 0.4 < p["ic_sup"]
    nula = eda.diferencia(rng.random(n) > 0.5, cerro, bloque, n=300)
    assert nula["ic_inf"] < 0 < nula["ic_sup"]


def test_simpson_cambia_de_signo():
    # dentro de cada estrato, más x = más cierre; entre estratos, el de más x cierra menos
    rng = np.random.default_rng(1)
    estrato = np.repeat(["bajo", "alto"], 1000)
    x = np.r_[rng.random(1000), rng.random(1000) + 5]
    base = np.where(estrato == "bajo", 0.7, 0.2)
    cerro = (rng.random(2000) < base + 0.2 * (x - np.floor(x))).astype(int)
    t = eda.simpson(x, cerro, estrato, rng.integers(0, 40, 2000), n=200).set_index("grupo")
    assert t.loc["Todas", "signo"] == -1
    assert t.loc["bajo", "signo"] == 1 and t.loc["alto", "signo"] == 1


def test_por_clase():
    X = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0], "b": [5.0, 5.0, 5.0, 5.0], "c": list("xyzw")})
    t = eda.por_clase(X, [1, 1, 0, 0])
    assert t.loc["a", "dif_estandarizada"] < 0
    assert np.isnan(t.loc["b", "dif_estandarizada"])
    assert "c" not in t.index
