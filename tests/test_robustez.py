"""Pruebas de la robustez con la cohorte completa (sin datos reales)."""

import numpy as np
import pandas as pd
import pytest

from cafes import particion, pipeline, robustez


def test_no_se_arma_sin_abrir_el_test(monkeypatch):
    monkeypatch.setattr(particion, "aperturas", lambda *a, **k: pd.DataFrame())
    with pytest.raises(RuntimeError, match="abrir el test"):
        robustez.datos_cohorte_completa(ctx=None)


def test_diccionario_con_edad_da_tipos():
    t = pipeline.tipos(["comp_indep_a1", *robustez.VARIABLES_EDAD], robustez.diccionario_con_edad())
    assert "antiguedad_meses" in t["continua"]
    assert "alta_censurada" in t["binaria"]


def test_resumen_por_grupo():
    cc = pd.DataFrame(
        {
            "es_test": [True] * 6 + [False] * 2,
            "es_cohorte_a": [True, True, True, False, False, False, True, False],
            "y_id": [1, 0, 1, 0, 1, 0, 1, 1],
        }
    )
    p = np.array([0.9, 0.1, 0.8, 0.2, 0.7, 0.3])  # ordena perfecto en las dos mitades

    def auc(y, q):
        from sklearn.metrics import roc_auc_score

        return roc_auc_score(y, q)

    t = robustez.resumen_por_grupo(cc, p, "y_id", auc).set_index("grupo")
    assert t["n"].tolist() == [6, 3, 3]
    assert (t["auc"] == 1.0).all()
