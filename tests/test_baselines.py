"""Pruebas de los baselines (PLAN.md §11.2), con la cohorte de juguete de `test_modelos`."""

import numpy as np
import pandas as pd
import pytest
import test_modelos as tm

from cafes import baselines, variables


def test_b0_es_la_tasa_del_entrenamiento():
    d = tm.datos_de_juguete(200)
    p = baselines.b0().fit(d.X, d.y).predict_proba(d.X)[:, 1]
    assert np.allclose(p, d.y.mean())


def test_poi_suma_todas_las_familias_a_1_km():
    d = tm.datos_de_juguete(50)
    v = baselines.variables_ahp(d.X)
    esperado = sum(d.X[f"{f}_a{k}"] for f in variables.FAMILIAS for k in (1, 2, 3))
    assert np.allclose(v["poi"], esperado)
    assert np.allclose(v["indep"], d.X[["comp_indep_a1", "comp_indep_a2", "comp_indep_a3"]].sum(1))


def test_score_ahp_pesos_signos_y_estandarizacion_del_entrenamiento():
    d = tm.datos_de_juguete(300)
    s = baselines.ScoreAHP().fit(d.X)
    base = d.X.iloc[[10]].copy()
    mas_poi, mas_escol = base.copy(), base.copy()
    mas_poi["oficinas_a1"] += 100  # más generadores de demanda: sube
    mas_escol["escolaridad_500"] += 100  # más "precio": baja (entra inverso)
    b, p, e = (s.transform(x)[0, 0] for x in (base, mas_poi, mas_escol))
    assert p > b > e
    # La pendiente de POI es su peso entre la desviación del entrenamiento.
    sd = baselines.variables_ahp(d.X)["poi"].std(ddof=0)
    assert p - b == pytest.approx(0.419 * 100 / sd)


def test_b1_y_b2a_dan_probabilidades():
    d = tm.datos_de_juguete(300)
    for f in (baselines.b1, baselines.b2a):
        p = f().fit(d.X, d.y).predict_proba(d.X)[:, 1]
        assert ((p > 0) & (p < 1)).all()


def _cafes(n=600, semilla=0):
    """Cafeterías fijas de t0 de juguete: las cadenas están donde `oficinas_a1` es alto."""
    d = tm.datos_de_juguete(n, semilla=semilla)
    cad = (d.X["oficinas_a1"] + np.random.default_rng(1).normal(0, 1, n) > 6).astype(int)
    return d.X, cad.to_numpy(), d.bloque


def test_b2b_fuera_de_fold_no_ve_la_zona_que_califica():
    X, cad, bloque = _cafes()
    cohorte = X.iloc[:200].assign(bloque=bloque[:200])
    bloques = set(np.unique(bloque))
    por_fold = [set(list(bloques)[k::5]) for k in range(5)]
    oof = baselines.score_cadena_oof(X, cad, bloque, cohorte, por_fold, bloques)
    assert np.isfinite(oof).all() and ((oof > 0) & (oof < 1)).all()
    # La de una cafetería del fold 0 es la del modelo entrenado sin los bloques del fold 0.
    m = baselines.entrenar_cadena(X, cad, bloque, bloques - por_fold[0])
    fila = np.flatnonzero(cohorte["bloque"].isin(por_fold[0]))[0]
    cols = baselines.vars_b2b(list(X.columns))
    assert oof[fila] == pytest.approx(m.predict_proba(cohorte.iloc[[fila]][cols])[0, 1])
    # Las variables de cadenas y del establecimiento no entran.
    assert not set(cols) & set(baselines.EXCLUIDAS_B2B)


def test_b2b_es_una_logistica_sobre_su_score():
    d = tm.datos_de_juguete(200)
    X = d.X.assign(score_b2b=np.linspace(0, 1, 200))
    y = (X["score_b2b"] > 0.5).astype(int)
    p = baselines.b2b().fit(X, y).predict_proba(X)[:, 1]
    assert pd.Series(p).is_monotonic_increasing
