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


def test_punto_compartido():
    # 30 comparten el punto (20 en una plaza) y sobreviven 2 de cada 3; las otras 70, 2 de cada 7
    dist = np.r_[np.zeros(30), np.full(70, 100.0)]
    plaza = np.r_[np.ones(20), np.zeros(80)].astype(bool)
    sobrevivio = np.r_[np.tile([1, 1, 0], 10), np.tile([1, 1, 0, 0, 0, 0, 0], 10)]
    t = eda.punto_compartido(dist, plaza, sobrevivio, np.arange(100) % 20, n=200).set_index("grupo")
    assert t.loc["todas", "n"] == 100
    assert t.loc["comparte", "n"] == 30 and t.loc["comparte", "fraccion"] == 0.3
    assert t.loc["comparte", "en_plaza"] == 20 / 30
    assert t.loc["no comparte", "en_plaza"] == 0
    assert abs(t.loc["comparte", "supervivencia"] - 2 / 3) < 1e-12
    assert t.loc["comparte", "ic_inf"] < 2 / 3 < t.loc["comparte", "ic_sup"]
    assert t.loc["comparte, sin plaza ni mercado", "n"] == 10
    assert t.loc["no comparte, en plaza o mercado", "n"] == 0
    assert np.isnan(t.loc["no comparte, en plaza o mercado", "supervivencia"])
    dif = t.loc["comparte - no comparte"]
    assert abs(dif["supervivencia"] - (2 / 3 - 2 / 7)) < 1e-12
    assert dif["ic_inf"] < dif["supervivencia"] < dif["ic_sup"]


def test_punto_compartido_distancia_vacia_no_comparte():
    t = eda.punto_compartido([np.nan, 0.0, 10.0], [False, True, False], [1, 0, 1], [0, 1, 2], n=50)
    assert t.set_index("grupo").loc["comparte", "n"] == 1
