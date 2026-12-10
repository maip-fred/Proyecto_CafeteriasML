"""Pruebas de la validación externa con el EDN [Nv2]."""

import numpy as np
import pandas as pd
import pytest

from cafes import edn


def test_anualizar():
    assert edn.anualizar(0.36, 12) == pytest.approx(0.36)
    # 2 años con 19% anual: sobrevive 0.81² = 0.6561
    assert edn.anualizar(1 - 0.6561, 24) == pytest.approx(0.19)
    assert edn.anualizar(0.0, 49) == 0


def test_meses_entre():
    assert edn.meses_entre("2020_11", "2025_05") == 54
    assert edn.meses_entre("2015", "2019_11") == 57


def test_tabla_y_rango():
    cohortes = pd.DataFrame(
        [
            {"referencia": "A", "periodo": "x", "meses": 54, "cierre": 0.56, "n": 100},
            {"referencia": "rara", "periodo": "x", "meses": 54, "cierre": 0.05, "n": 100},
        ]
    )
    t = edn.tabla(cohortes)
    assert t.loc[t["cita"] == "inegi_edn2023", "veces_edn2023"].iloc[0] == pytest.approx(1)
    assert np.isclose(t.loc[0, "cierre_anual"], 1 - 0.44 ** (12 / 54))
    r = edn.dentro_del_rango(t)
    assert r["A"] and not r["rara"]
