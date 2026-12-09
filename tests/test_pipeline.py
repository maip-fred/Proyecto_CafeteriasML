"""Pruebas del preprocesamiento (PLAN.md §10.1 y §10.5): todo se aprende en el entrenamiento.

Un diccionario de juguete con un conteo, una continua con vacíos, una binaria rara y una categórica.
"""

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_validate
from sklearn.pipeline import make_pipeline

from cafes import particion, pipeline

DIC = pd.DataFrame(
    {
        "variable": ["n", "dist", "rara", "zona"],
        "unidad": ["conteo", "metros", "0/1", "categoría"],
    }
)
VARS = ["n", "dist", "rara", "zona"]


def _datos(n=200, semilla=0):
    rng = np.random.default_rng(semilla)
    d = pd.DataFrame(
        {
            "n": rng.poisson(5, n).astype(float),
            "dist": rng.exponential(300, n),
            "rara": np.r_[1, np.zeros(n - 1)].astype(int),  # un solo 1: menos de 1%
            "zona": rng.choice(["a", "b", "c"], n),
        }
    )
    d.loc[:9, "dist"] = np.nan
    return d


def test_tipos_salen_del_diccionario():
    assert pipeline.tipos(VARS, DIC) == {
        "conteo": ["n"],
        "continua": ["dist"],
        "binaria": ["rara"],
        "categorica": ["zona"],
    }
    with pytest.raises(ValueError, match="fuera del diccionario"):
        pipeline.tipos(["no_existe"], DIC)


def test_winsorizador_usa_los_percentiles_del_entrenamiento():
    w = pipeline.Winsorizador().fit(pd.DataFrame({"x": np.arange(101.0)}))
    assert (w.bajo_[0], w.alto_[0]) == (1.0, 99.0)
    nuevo = w.transform(pd.DataFrame({"x": [-50.0, 50.0, 1000.0, np.nan]}))[:, 0]
    assert nuevo[:3].tolist() == [1.0, 50.0, 99.0] and np.isnan(nuevo[3])


def test_lineal_imputa_recorta_y_transforma_con_el_entrenamiento():
    tr, va = _datos(), _datos(semilla=1)
    va.loc[0, "n"] = 10_000.0  # atípico en validación
    va.loc[1, "zona"] = "nueva"  # categoría que no vio el entrenamiento
    pre = pipeline.preprocesador(VARS, "lineal", DIC).fit(tr)
    Z = pre.transform(va)
    assert not Z.isna().any().any()
    # El conteo: mediana, recorte a p99 del entrenamiento, log(1 + x) y escala del entrenamiento.
    p99 = np.nanpercentile(tr["n"], 99)
    esc = np.log1p(tr["n"].clip(upper=p99, lower=np.nanpercentile(tr["n"], 1)))
    esperado = (np.log1p(p99) - esc.mean()) / esc.std(ddof=0)
    assert Z.loc[0, "conteo__n"] == pytest.approx(esperado)
    # La binaria rara no se recorta: sigue teniendo dos valores.
    assert pre.fit_transform(tr)["binaria__rara"].nunique() == 2
    # Categoría nueva: ceros en todas sus columnas, sin error.
    zona = [c for c in Z.columns if c.startswith("categorica__zona")]
    assert (Z.loc[1, zona] == 0).all()
    # Indicador de faltante solo para la variable que tuvo vacíos en el entrenamiento.
    assert [c for c in Z.columns if c.startswith("faltante")] == ["faltante__missingindicator_dist"]


def test_arboles_no_recortan_ni_transforman():
    tr, va = _datos(), _datos(semilla=1)
    va.loc[0, "n"] = 10_000.0
    va.loc[2, "dist"] = np.nan
    Z = pipeline.preprocesador(VARS, "arboles", DIC).fit(tr).transform(va)
    assert Z.loc[0, "conteo__n"] == 10_000.0
    assert Z.loc[2, "continua__dist"] == pytest.approx(
        np.nanmedian(tr["dist"])
    )  # del entrenamiento
    assert Z.loc[2, "faltante__missingindicator_dist"] == 1


def test_se_ajusta_dentro_de_cada_fold():
    """Con la CV espacial del proyecto, cada fold aprende sus propios percentiles."""
    rng = np.random.default_rng(2)
    d = _datos(400)
    lat, lon = rng.uniform(19.3, 19.5, 400), rng.uniform(-99.2, -99.0, 400)
    bloque = particion.asignar_bloques(lat, lon, particion.crear_bloques(lat, lon, k=20))
    y = rng.integers(0, 2, 400)
    modelo = make_pipeline(
        pipeline.preprocesador(VARS, "lineal", DIC), LogisticRegression(max_iter=1000)
    )
    cv = particion.GroupKFoldConBanda(lat, lon, n_splits=4, banda_m=500)
    r = cross_validate(
        modelo,
        d,
        y,
        groups=bloque,
        cv=cv,
        scoring="neg_log_loss",
        return_indices=True,
        return_estimator=True,
    )
    limites = []
    for est, tr in zip(r["estimator"], r["indices"]["train"], strict=True):
        w = est[0].named_transformers_["continua"][1]  # el winsorizador de la rama continua
        x = d["dist"].to_numpy()[tr]
        x = np.where(np.isnan(x), np.nanmedian(x), x)  # el recorte va después de imputar
        assert w.alto_[0] == pytest.approx(np.percentile(x, 99))
        limites.append(w.alto_[0])
    assert len(set(limites)) == 4  # cada fold aprendió los suyos


def test_atipicos():
    d = pd.DataFrame({"n": np.r_[np.arange(99.0), 1000.0], "dist": np.arange(100.0), "zona": "a"})
    a = pipeline.atipicos(d, ["n", "dist", "zona"], DIC)
    assert list(a.index) == ["n", "dist"]  # las categóricas no entran
    assert a.loc["n", "n_arriba_p99"] == 1 and a.loc["n", "max"] == 1000
    assert a.loc["dist", "n_arriba_p99"] == 1 and a.loc["dist", "n_abajo_p1"] == 1
