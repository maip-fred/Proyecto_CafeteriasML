"""Pruebas de las métricas (PLAN.md §11.6): el ECE contra un valor calculado a mano."""

import numpy as np
import pandas as pd
import pytest

from cafes import evaluacion


def test_ece_a_mano():
    # Cuatro casos, cada uno en su bin: |1 − 0.9|, |0 − 0.1|, |1 − 0.8| y |1 − 0.3|, con peso 1/4.
    y, p = [1, 0, 1, 1], [0.9, 0.1, 0.8, 0.3]
    assert evaluacion.ece(y, p) == pytest.approx((0.1 + 0.1 + 0.2 + 0.7) / 4)
    assert evaluacion.ece([1, 1], [1.0, 1.0]) == 0  # p = 1 cae en el último bin
    assert evaluacion.ece([0, 1, 0, 1], [0.5] * 4) == 0  # perfectamente calibrado


def test_metricas_y_pr_auc_de_cierre():
    y = np.array([1, 1, 0, 0])
    m = evaluacion.metricas(y, [0.9, 0.8, 0.2, 0.1])
    assert set(m) == set(evaluacion.METRICAS)
    assert m["auc"] == 1 and m["pr_auc_cierre"] == 1  # "cierra" es la clase positiva
    al_reves = evaluacion.metricas(y, [0.1, 0.2, 0.8, 0.9])
    # Al revés, los dos cierres quedan en los lugares 3 y 4: AP = (1/3 + 2/4) / 2.
    assert al_reves["auc"] == 0 and al_reves["pr_auc_cierre"] == pytest.approx((1 / 3 + 2 / 4) / 2)


def test_resumen_por_fold():
    pf = pd.DataFrame({"log_loss": [0.6, 0.7, 0.8]})
    r = evaluacion.resumen(pf)
    assert r["log_loss"] == pytest.approx(0.7)
    assert r["log_loss_ee"] == pytest.approx(0.1 / np.sqrt(3))


def test_top_toma_el_k_con_mayor_p_y_desempata_en_orden():
    p = np.array([0.2, 0.9, 0.9, 0.1, 0.5])
    assert evaluacion.top(p, 0.4).tolist() == [False, True, True, False, False]
    assert evaluacion.top(p, 0.01).sum() == 1  # al menos uno


def test_deciles_lift_y_captura():
    y = np.array([1] * 10 + [0] * 10 + [1] * 5 + [0] * 75)
    p = np.linspace(1, 0, 100)
    d = evaluacion.deciles(y, p)
    assert d["n"].tolist() == [10] * 10
    assert d.loc[0, "supervivencia"] == 1.0 and d.loc[0, "lift"] == pytest.approx(1 / 0.15)
    assert d["captura_acumulada"].iloc[-1] == pytest.approx(1.0)


def test_confusion_y_reporte_en_un_umbral():
    y = np.array([1, 0, 1, 0])
    p = np.array([0.9, 0.8, 0.2, 0.1])
    assert evaluacion.confusion(y, p, 0.5) == {"TP": 1, "FP": 1, "FN": 1, "TN": 1}
    r = evaluacion.reporte_clasificacion(y, p >= 0.5)
    assert r.loc["sobrevive", "precision"] == 0.5 and r.loc["cierra", "recall"] == 0.5


def test_intervalo_unilateral_es_el_percentil_5():
    r = np.arange(1, 101)
    assert evaluacion.intervalo(r, unilateral=True)[0] == pytest.approx(np.quantile(r, 0.05))
    a, b = evaluacion.intervalo(r)
    assert a == pytest.approx(np.quantile(r, 0.025)) and b == pytest.approx(np.quantile(r, 0.975))


def test_media_top_no_depende_del_orden_en_los_empates():
    y = np.array([1, 0, 1, 0, 0, 1, 0, 0, 0, 0])
    p = np.array([0.9, 0.5, 0.5, 0.5, 0.5, 0.1, 0.1, 0.1, 0.1, 0.1])
    # top 30%: entra el 0.9 y 2 de los 4 empatados en 0.5 (media 1/4): (1 + 2 × 0.25) / 3
    assert evaluacion.media_top(y, p, 0.3) == pytest.approx(0.5)
    orden = np.random.default_rng(0).permutation(10)
    assert evaluacion.media_top(y[orden], p[orden], 0.3) == pytest.approx(0.5)
    # sin empates, es la media de los mejores
    q = np.linspace(1, 0, 10)
    assert evaluacion.media_top(y, q, 0.3) == pytest.approx(y[:3].mean())
