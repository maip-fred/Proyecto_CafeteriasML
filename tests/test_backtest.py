"""Pruebas del backtest B → A [Nv2] (preregistro §12), con datos sintéticos."""

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from cafes import backtest, finanzas, modelado, modelos, preregistro


def _datos(n=600, senal=1.0, semilla=0):
    """Una cohorte sintética: `pob_diurna_500` y `afluencia_metro` empujan la supervivencia."""
    rng = np.random.default_rng(semilla)
    X = pd.DataFrame(
        {
            "pob_diurna_500": rng.lognormal(8, 1, n),
            "afluencia_metro": rng.lognormal(10, 1, n),
            "ruido": rng.normal(size=n),
        }
    )
    z = senal * (np.log(X["pob_diurna_500"]) - 8)
    y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    bloque = np.repeat(np.arange(30), n // 30)
    return X, y, bloque


class _Final:
    """Un modelo congelado mínimo, con la interfaz de `modelos.ModeloFinal`."""

    def __init__(self, X, y, vars_modelo):  # noqa: N803
        self.vars_modelo = vars_modelo
        self.estimador = make_pipeline(StandardScaler(), LogisticRegression()).fit(
            X[vars_modelo], y
        )

    def predict_proba(self, X):  # noqa: N803
        return self.estimador.predict_proba(X[self.vars_modelo])


def _s():
    return finanzas.Supuestos(pi=100_000, inversion=300_000)


def test_cierre_por_quintil():
    X = pd.DataFrame({"oficinas_pd_500": np.arange(100, dtype=float)})
    y = np.r_[np.zeros(20), np.ones(80)].astype(int)  # el primer quintil cierra entero
    q = backtest.cierre_por_quintil(X, y)
    assert q["n"].tolist() == [20] * 5
    assert q["cierre"].tolist() == [1.0, 0.0, 0.0, 0.0, 0.0]
    assert q.loc[0, "hasta"] == 19


@pytest.mark.parametrize("senal, ordena", [(2.0, True), (0.0, False)])
def test_evaluar_en_a_lee_el_limite_t(monkeypatch, senal, ordena):
    monkeypatch.setattr(backtest, "BASELINES_B", ("B0", "B1"))
    Xb, yb, bb = _datos(senal=senal, semilla=1)
    Xa, ya, ba = _datos(senal=senal, semilla=2)
    final = _Final(Xb, yb, ["pob_diurna_500", "ruido"])
    d_b = modelos.Datos(Xb, yb, np.zeros(len(yb)), np.zeros(len(yb)), bb, final.vars_modelo)
    r = backtest.evaluar_en_a(final, d_b, Xa, ya, ba, _s(), n=200)
    t = r["tabla"].set_index("clave")
    assert {"auc_modelo", "log_loss_modelo", "log_loss_B0", "ece_modelo", "deriva"} <= set(t.index)
    assert (t.loc["auc_modelo", "limite_t"] > 0.5) == ordena
    assert ("ordena mejor que el azar" in r["lectura"]) == ordena
    assert r["lectura"].startswith("El modelo" if ordena else "No hay evidencia")


def test_cambio_importancia(monkeypatch):
    Xb, yb, bb = _datos(senal=2.0, semilla=3)
    Xa, ya, _ = _datos(senal=2.0, semilla=4)
    vars_m = ["pob_diurna_500", "ruido"]
    final = _Final(Xb, yb, vars_m)
    d_b = modelos.Datos(Xb, yb, np.zeros(len(yb)), np.zeros(len(yb)), bb, vars_m)
    monkeypatch.setattr(
        modelado,
        "importancia_cv",
        lambda *a, **k: pd.DataFrame({"variable": vars_m, "importancia": [0.05, 0.0]}),
    )
    monkeypatch.setattr(modelos, "folds", lambda d: ([], None))
    t = backtest.cambio_importancia(final, d_b, Xa, ya, repeticiones=3).set_index("variable")
    assert t.loc["pob_diurna_500", "importancia_a"] > t.loc["ruido", "importancia_a"]
    assert t.loc["pob_diurna_500", "rango_a"] == 1
    assert t["cambio"].equals(t["importancia_a"] - t["importancia_b"])


def test_guardar_modelo_respeta_el_hash(monkeypatch, tmp_path):
    ruta = tmp_path / "modelo_b.joblib"
    monkeypatch.setattr(preregistro, "hash_modelo_b", lambda *a, **k: None)
    info = backtest.guardar_modelo({"m": 1}, ruta)
    assert info == {"guardado": True, "sha256": preregistro.sha256(ruta), "congelado": False}
    h = info["sha256"]
    monkeypatch.setattr(preregistro, "hash_modelo_b", lambda *a, **k: h)
    assert backtest.guardar_modelo({"m": 2}, ruta)["guardado"] is False  # ya congelado: no lo toca
    ruta.unlink()
    with pytest.raises(FileNotFoundError, match="modelo_b"):
        backtest.guardar_modelo({"m": 2}, ruta)  # otro modelo: no tiene el SHA-256
    assert backtest.guardar_modelo({"m": 1}, ruta) == {
        "guardado": True,
        "sha256": h,
        "congelado": True,
    }


def test_variables_candidatas_sin_cierre_hist():
    v = backtest.variables_candidatas()
    assert "cierre_hist_500" not in v
    assert "afluencia_metro" in v
