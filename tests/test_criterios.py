"""Pruebas de los criterios del preregistro (§1) con predicciones de juguete."""

import numpy as np
import pandas as pd
import pytest

from cafes import criterios, evaluacion, finanzas

S = finanzas.PRELIMINARES_CE2019


def _muestra(n=600, senal=1.5, semilla=0):
    rng = np.random.default_rng(semilla)
    z = rng.normal(size=n)
    y = rng.binomial(1, 1 / (1 + np.exp(-senal * z)))
    bloque = np.repeat(np.arange(12), n // 12)
    probs = {
        "modelo": 1 / (1 + np.exp(-senal * z)),
        "B0": np.full(n, y.mean()),
        "B1": 1 / (1 + np.exp(-0.3 * (z + rng.normal(size=n)))),
        "B2a": rng.uniform(0.3, 0.7, n),
        "B2b": rng.uniform(0.3, 0.7, n),
    }
    return y, probs, bloque


def test_cifras_contra_un_calculo_a_mano():
    y = np.array([1, 1, 0, 0, 1, 0, 1, 0, 0, 1])
    p = np.linspace(0.9, 0.1, 10)  # ya ordenadas: el top 10% es el primero
    c = criterios.cifras(y, {"modelo": p}, S)
    assert c["supervivencia"] == 0.5
    assert c["p_top10_modelo"] == 1.0
    margen = S.g + S.residual - S.recuperacion
    assert c["delta_ve10_modelo"] == pytest.approx(0.5 * margen)
    assert c["ve_top10_modelo"] == pytest.approx(finanzas.ve(1.0, S))


def test_con_senal_se_cumplen_t0_n1_y_t2_y_sin_senal_no():
    y, probs, bloque = _muestra()
    puntual, rep = criterios.evaluar(y, probs, bloque, S, n=200)
    t = criterios.tabla(puntual, rep, finanzas.umbrales_n2(S)).set_index("criterio")
    assert (
        t.loc["T0", "minimo"] == "✔"
        and t.loc["N1", "minimo"] == "✔"
        and t.loc["T2", "minimo"] == "✔"
    )
    assert t.loc["T1", "minimo"] == "✔"
    assert t.loc["T4", "minimo"] == "—"  # pendiente del Gate 0
    y0, probs0, _ = _muestra(senal=0.0, semilla=3)
    probs0["modelo"] = np.random.default_rng(9).uniform(0.3, 0.7, len(y0))
    p0, rep0 = criterios.evaluar(y0, probs0, bloque, S, n=200)
    t0 = criterios.tabla(p0, rep0, finanzas.umbrales_n2(S)).set_index("criterio")
    assert t0.loc["T0", "minimo"] == "✘"


def test_sin_un_baseline_n3_y_t2_quedan_sin_decidir():
    y, probs, bloque = _muestra()
    del probs["B2b"]
    puntual, rep = criterios.evaluar(y, probs, bloque, S, n=50)
    t = criterios.tabla(puntual, rep, finanzas.umbrales_n2(S)).set_index("criterio")
    assert t.loc["N3", "minimo"] == "—" and "B2b" in t.loc["N3", "nota"]
    assert t.loc["T2", "minimo"] == "—"


def test_la_lectura_es_la_del_preregistro():
    assert criterios.lectura(False, True, True).startswith("No concluyente")
    assert criterios.lectura(True, True, None).startswith("Concluyente")
    assert "sugerente" in criterios.lectura(True, False, True)
    assert "no se pudo medir" in criterios.lectura(True, False, False)


def test_el_bootstrap_remuestrea_bloques_completos():
    bloque = np.repeat(np.arange(5), [1, 2, 3, 4, 5])
    rep = evaluacion.bootstrap_bloques(
        bloque, lambda i: {"n": len(i), "unicos": len(set(bloque[i]))}, n=100
    )
    # cada réplica junta 5 bloques completos: su tamaño es una suma de 5 tamaños de bloque
    assert (rep["unicos"] <= 5).all() and (rep["n"] >= 5).all() and (rep["n"] <= 25).all()
    assert rep["n"].nunique() > 1


def test_h5_compara_al_paper_con_la_regla_simple():
    y, probs, bloque = _muestra()
    puntual, rep = criterios.evaluar(y, probs, bloque, S, n=200)
    assert puntual["h5_dif_auc_B2a"] == pytest.approx(puntual["auc_B2a"] - puntual["auc_B1"])
    t = criterios.tabla(puntual, rep, finanzas.umbrales_n2(S)).set_index("criterio")
    assert "H5" in t.index and t.loc["H5", "minimo"] in ("✔", "✘")
    # si el "paper" fuera el modelo con señal, le ganaría a B1 y H5 no se sostendría
    probs2 = {**probs, "B2a": probs["modelo"], "B2b": probs["modelo"]}
    p2, r2 = criterios.evaluar(y, probs2, bloque, S, n=200)
    assert (
        criterios.tabla(p2, r2, finanzas.umbrales_n2(S)).set_index("criterio").loc["H5", "minimo"]
        == "✘"
    )


def test_pesos_sin_menos_cero():
    assert criterios.pesos(-0.4) == "$0" and criterios.pesos(-1234.6) == "−$1,235"


def test_auc_rangos_es_el_auc_de_scikit_learn_con_empates():
    from sklearn.metrics import roc_auc_score

    rng = np.random.default_rng(4)
    for _ in range(50):
        y = rng.binomial(1, 0.4, 80)
        p = rng.integers(0, 6, 80) / 6
        assert criterios.auc_rangos(y, p) == pytest.approx(roc_auc_score(y, p))
    assert np.isnan(criterios.auc_rangos(np.ones(5), np.arange(5)))


def test_calibracion_sin_senal_da_pocos_falsos_positivos():
    rng = np.random.default_rng(5)
    bloque = np.repeat(np.arange(30), 40)
    y = rng.binomial(1, 0.5, len(bloque))
    sims = criterios.calibrar_bootstrap(y, bloque, S, n_sim=40, n_boot=150, bloques_test=10)
    assert len(sims) == 80 and set(sims["score"]) == set(criterios.TIPOS_SCORE_NULO)
    res = criterios.resumen_calibracion(sims)
    assert set(res["metodo"]) == {"percentil", "t"} and set(res["prueba"]) == {"T0", "N1"}
    assert (res["tasa"] < 0.25).all()  # sin señal, lejos de "siempre"


def test_el_score_nulo_no_usa_la_etiqueta_y_se_parece_dentro_del_bloque():
    bloque = np.repeat(np.arange(20), 30)
    a = criterios.score_nulo("por bloque", bloque, np.random.default_rng(1))
    b = criterios.score_nulo("por bloque", bloque, np.random.default_rng(1))
    assert np.allclose(a, b) and len(np.unique(a)) > 20
    dentro = pd.Series(a).groupby(bloque).std().mean()
    assert dentro < pd.Series(a).std()  # dentro de un bloque varía menos que entre bloques


def test_t0_y_n1_usan_el_limite_t():
    y, probs, bloque = _muestra()
    puntual, rep = criterios.evaluar(y, probs, bloque, S, n=200)
    assert rep.attrs["n_bloques"] == 12
    lim = criterios.limite_t(puntual["auc_modelo"], rep["auc_modelo"], 12)
    from scipy.stats import t as student_t

    assert lim == pytest.approx(
        puntual["auc_modelo"] - student_t.ppf(0.95, 11) * rep["auc_modelo"].std(ddof=1)
    )
    assert criterios.excluye(puntual, rep, "auc_modelo", 0.5) == (lim > 0.5)
    res = criterios.resumen(puntual, rep).set_index("cifra")
    assert res.loc["auc_modelo", "limite_t"] == pytest.approx(lim)
    t = criterios.tabla(puntual, rep, finanzas.umbrales_n2(S)).set_index("criterio")
    assert t.loc["T0", "ic"].startswith("límite t")
    import pandas as pd

    with pytest.raises(ValueError, match="bloques"):
        criterios.excluye(puntual, pd.DataFrame(rep.to_dict()), "auc_modelo", 0.5)


def test_los_ic_que_deciden_son_t():
    from scipy.stats import t as student_t

    y, probs, bloque = _muestra()
    puntual, rep = criterios.evaluar(y, probs, bloque, S, n=200)
    a, b = criterios.intervalo_t(puntual["dif_auc_B1"], rep["dif_auc_B1"], 12)
    h = student_t.ppf(0.975, 11) * rep["dif_auc_B1"].std(ddof=1)
    assert (a, b) == pytest.approx((puntual["dif_auc_B1"] - h, puntual["dif_auc_B1"] + h))
    res = criterios.resumen(puntual, rep).set_index("cifra")
    assert res.loc["dif_auc_B1", ["ic_t_inf", "ic_t_sup"]].tolist() == pytest.approx([a, b])
    t = criterios.tabla(puntual, rep, finanzas.umbrales_n2(S)).set_index("criterio")
    assert f"B1: [{a:.3f}, {b:.3f}]" in t.loc["T2", "ic"]


def test_estabilidad_con_senal_fuerte_y_sin_senal():
    rng = np.random.default_rng(3)
    y = rng.integers(0, 2, 600)
    bloque = np.repeat(np.arange(12), 50)
    s = finanzas.supuestos()
    fuerte, sin = criterios.estabilidad(
        y, y + rng.normal(0, 0.5, 600), bloque, s, semillas=3, n_boot=80
    )
    assert fuerte["pasa"].eq(1).all()
    assert (fuerte["minimo"] <= fuerte["maximo"]).all()
    assert (fuerte["maximo"] < fuerte["valor"]).all()
    assert len(sin) == 12 and sin["n"].sum() == 600 and (sin["auc"] > 0.5).all()
    nada, _ = criterios.estabilidad(y, np.full(600, 0.5), bloque, s, semillas=3, n_boot=80)
    assert nada["pasa"].eq(0).all()
