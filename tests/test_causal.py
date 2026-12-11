"""Pruebas del Double ML [Nv3] con datos simulados de efecto conocido."""

import numpy as np
import pandas as pd
import pytest

from cafes import causal


def _simular(theta=0.10, n=3000, semilla=0):
    """Y = θ·D + g(X) + ruido, con D confundida por X (la cadena elige dónde ponerse)."""
    rng = np.random.default_rng(semilla)
    X = pd.DataFrame({"oficinas_pd_500": rng.normal(size=n), "pob_500": rng.normal(size=n)})
    p_d = 1 / (1 + np.exp(-(1.2 * X["oficinas_pd_500"] - 0.3)))
    d = (rng.random(n) < p_d).astype(int)
    y = theta * d + 0.15 * X["oficinas_pd_500"] + 0.1 * np.sin(X["pob_500"]) + rng.normal(0, 0.3, n)
    bloque = rng.integers(0, 60, n)
    return y.to_numpy(), d, X, bloque


def test_iv_agrupado_es_mco_con_z_igual_a_d():
    rng = np.random.default_rng(1)
    d = rng.normal(size=500)
    y = 2 * d + rng.normal(size=500)
    theta, se = causal.iv_agrupado(y, d, d, np.arange(500))  # un bloque por observación: HC0
    b = np.polyfit(d, y, 1)[0]
    assert theta == pytest.approx(b)
    assert 0 < se < 0.1


def test_dml_recupera_el_efecto_y_mco_no():
    y, d, X, bloque = _simular(theta=0.10)
    r = causal.dml_plr(y, d, X, bloque, n_jobs=2)
    assert r["ic_inf"] < 0.10 < r["ic_sup"]
    ingenuo = y[d == 1].mean() - y[d == 0].mean()
    assert ingenuo > r["ic_sup"]  # la confusión infla la diferencia de medias; el DML la quita
    assert 0 <= r["recortadas"] < 0.2
    assert len(r["e_d"]) == len(y)


def test_dml_sin_efecto():
    y, d, X, bloque = _simular(theta=0.0, semilla=2)
    r = causal.dml_plr(y, d, X, bloque, tipo="rf", n_jobs=2)
    assert r["ic_inf"] < 0 < r["ic_sup"]


def test_el_ultimo_decimal_de_theta_inicial_no_cambia_el_objetivo(monkeypatch):
    """Un bosque suma en paralelo; el decimal 17 de θ₀ no debe llegar al modelo de g(X)."""
    y, d, X, bloque = _simular(n=400)
    iv, cv = causal.iv_agrupado, causal.cross_val_predict
    objetivos = []

    def cv_espia(modelo, X, objetivo, **kw):  # noqa: N803
        objetivos.append(np.asarray(objetivo, dtype=float))
        return cv(modelo, X, objetivo, **kw)

    def iv_con_ruido(*args):
        theta, se = iv(*args)
        return np.nextafter(theta, 1), se

    monkeypatch.setattr(causal, "cross_val_predict", cv_espia)
    causal.dml_plr(y, d, X, bloque, n_jobs=2)
    monkeypatch.setattr(causal, "iv_agrupado", iv_con_ruido)
    causal.dml_plr(y, d, X, bloque, n_jobs=2)
    assert len(objetivos) == 6
    np.testing.assert_array_equal(objetivos[2], objetivos[5])


def test_tratamiento_y_placebo():
    dist = np.array([100, 250, 251, 900, 1500, 2500])
    assert causal.tratamiento(dist).tolist() == [1, 1, 0, 0, 0, 0]
    muestra, d = causal.placebo(dist)
    assert muestra.tolist() == [False, False, False, False, True, True]
    assert d.tolist() == [1, 0]


def test_controles_no_usan_cadenas_ni_propias():
    X = pd.DataFrame(
        {
            "oficinas_a1": [1.0, 2.0],
            "pob_500": [3.0, 4.0],
            "cadenas_a1": [0.0, 1.0],
            "dist_cadena": [10.0, 20.0],
            "cadena_250": [1, 0],
            "comp_indep_a1": [5.0, 6.0],
            "estrato": [1.0, 2.0],
            "alcaldia": ["Coyoacán", "Tlalpan"],
        }
    )
    c = causal.controles(X)
    assert set(c.columns) == {"oficinas_a1", "pob_500", "alc_Coyoacán", "alc_Tlalpan"}
    assert "comp_indep_a1" in causal.controles(X, con_competencia=True).columns
