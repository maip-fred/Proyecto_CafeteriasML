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
