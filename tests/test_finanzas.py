"""Pruebas del modelo financiero (PLAN.md §5.4, `test_finanzas.py`).

Fórmulas de t*, VE, FA y ΔVE; cifras por unidad contra un censo de juguete calculado a mano;
el deflactor no cambia t*; los umbrales de N2 y la malla descriptiva (D18); el efecto mínimo detectable
contra un cálculo a mano; la simulación de poder de T0 y N1 (D21), que sin señal se equivoca alfa de las veces.
La última prueba usa el CE 2019 de `data/raw` si existe.
"""

import numpy as np
import pandas as pd
import pytest

from cafes import config, finanzas


def test_factor_de_anualidad():
    assert round(finanzas.factor_anualidad(0.10, 5), 4) == 3.7908
    assert round(finanzas.factor_anualidad(0.08, 5), 4) == 3.9927


def test_umbral_y_ve_en_el_umbral_vale_cero():
    s = finanzas.Supuestos(pi=182_103, inversion=364_787, recuperacion=10_000, residual=5_000)
    t = finanzas.umbral(s)
    assert np.isclose(t, (s.inversion - s.recuperacion) / (s.g + s.residual - s.recuperacion))
    assert np.isclose(finanzas.ve(t, s), 0)


def test_cifras_preliminares():
    assert round(finanzas.PRELIMINARES_CE2019.g) == 690_314
    assert round(finanzas.umbral(), 3) == 0.528


def _ce_de_juguete() -> pd.DataFrame:
    """Una fila del censo con dos unidades; montos en millones de pesos, como en el original."""
    return pd.DataFrame(
        {
            "municipio": ["total"],
            "estrato": ["1"],
            "UE": [2],
            "M000A": [2.0],
            "K000A": [1.0],
            "J000A": [0.2],
            "H001A": [6],
            "H010A": [4],
            "H020A": [2],
            "Q000A": [0.6],
            "Q000B": [0.06],
        }
    )


def test_cifras_por_unidad_contra_un_calculo_a_mano():
    c = finanzas.cifras_ce(_ce_de_juguete())
    assert c.unidades == 2
    assert np.isclose(c.ingresos, 1_000_000)
    assert np.isclose(c.salario_medio, 50_000)  # 0.2 millones / 4 remunerados
    assert np.isclose(c.excedente, 400_000)  # 1,000,000 − 500,000 − 100,000
    assert np.isclose(c.trabajo_no_pagado, 50_000)  # 1 no remunerado por unidad × 50,000
    assert np.isclose(c.pi, 350_000)
    assert np.isclose(c.inversion, 300_000 + 500_000 * 2 / 12)
    assert np.isclose(c.residual_max, 300_000 - 5 * 30_000)


def test_cifras_ce_exige_una_sola_fila():
    with pytest.raises(ValueError):
        finanzas.cifras_ce(_ce_de_juguete(), municipio="015")


def test_supuestos_aplica_el_deflactor_a_pi_y_a_i_y_no_cambia_el_umbral():
    c = finanzas.cifras_ce(_ce_de_juguete())
    s1, s2 = finanzas.supuestos(c), finanzas.supuestos(c, deflactor=1.3)
    assert np.isclose(s2.pi, 1.3 * s1.pi) and np.isclose(s2.inversion, 1.3 * s1.inversion)
    assert np.isclose(finanzas.umbral(s1), finanzas.umbral(s2))


def test_deflactor_con_promedios_anuales():
    meses = pd.period_range("2018-01", "2024-12", freq="M")
    inpc = pd.Series(np.where(meses.year == 2024, 130.0, 100.0), index=meses)
    assert np.isclose(finanzas.deflactor(inpc), 1.3)
    with pytest.raises(ValueError):
        finanzas.deflactor(inpc.iloc[1:])  # falta enero de 2018


def test_umbral_en_p5_con_otro_horizonte():
    base = finanzas.PRELIMINARES_CE2019
    assert np.isclose(finanzas.umbral_en_p5(base), finanzas.umbral(base))
    s3 = finanzas.Supuestos(pi=base.pi, inversion=base.inversion, horizonte=3)
    assert np.isclose(finanzas.umbral_en_p5(s3), finanzas.umbral(s3) ** (5 / 3))


def test_delta_ve_y_valor_de_la_politica():
    s = finanzas.Supuestos(pi=100_000, inversion=200_000, tasa=0.10, horizonte=5)
    g = s.g
    assert np.isclose(finanzas.delta_ve(0.6, 0.5, s), 0.1 * g)
    # Si al azar el VE es negativo, la política vale el VE del top (no abrir vale 0).
    p_azar = 0.5 * finanzas.umbral(s)
    assert np.isclose(finanzas.valor_politica(0.9, p_azar, s), finanzas.ve(0.9, s))


def test_umbrales_de_n2_salen_de_los_escenarios_desfavorables():
    base = finanzas.PRELIMINARES_CE2019
    u = finanzas.umbrales_n2(base)
    # r = 15%: t* = I / (π · FA(15%, 5)); n = 3: t*_3 elevado a 5/3.
    assert np.isclose(u["minimo"], base.inversion / (base.pi * finanzas.factor_anualidad(0.15, 5)))
    t3 = base.inversion / (base.pi * finanzas.factor_anualidad(0.10, 3))
    assert np.isclose(u["meta"], t3 ** (5 / 3))
    assert finanzas.umbral(base) < u["minimo"] < u["meta"] < 1
    assert round(u["minimo"], 3) == 0.598 and round(u["meta"], 3) == 0.697


def test_ni_un_modelo_perfecto_cumplia_la_malla_como_criterio():
    # Por esto la malla dejó de ser criterio (D18): con p̄_top 10 = 1 solo pasa 79.6%.
    m = finanzas.malla_ve(1.0, finanzas.PRELIMINARES_CE2019)
    assert np.isclose((m > 0).to_numpy().mean(), 39 / 49)


def test_malla_simetrica_y_su_centro_es_el_escenario_base():
    assert len(finanzas.ESCALAS_MALLA) == 7
    assert np.isclose(finanzas.ESCALAS_MALLA[0] * finanzas.ESCALAS_MALLA[-1], 1)
    base = finanzas.PRELIMINARES_CE2019
    m = finanzas.malla_ve(0.6, base)
    assert m.shape == (7, 7)
    assert np.isclose(m.iloc[3, 3], finanzas.ve(0.6, base))


def test_sensibilidad_r_y_v5_bajan_el_umbral():
    c = finanzas.cifras_ce(_ce_de_juguete())
    base = finanzas.supuestos(c)
    tabla = finanzas.sensibilidad(c, base).set_index("supuesto")
    assert np.allclose(tabla["t_base"], finanzas.umbral(base))
    for fila in ("R, recuperación al cerrar", "V5, valor residual", "Trabajo no pagado"):
        assert tabla.loc[fila, "t_extremo_alto"] < tabla.loc[fila, "t_base"]


def test_efecto_minimo_detectable_contra_un_calculo_a_mano():
    # n = 1,000, k = 10%, p = 0.5: Var = 0.81 · 0.25 · (10 + 1/0.9) / 1,000 = 0.00225.
    assert np.isclose(finanzas.error_estandar_top(1000), np.sqrt(0.00225))
    mde = finanzas.efecto_minimo_detectable(1000)
    assert np.isclose(mde, (1.959964 + 0.841621) * np.sqrt(0.00225), atol=1e-5)
    assert np.isclose(finanzas.poder_para(mde, 1000), 0.80, atol=1e-3)


def test_n1_unilateral_detecta_efectos_menores():
    bilateral = finanzas.efecto_minimo_detectable(669)
    unilateral = finanzas.efecto_minimo_detectable(669, unilateral=True)
    assert np.isclose(unilateral / bilateral, (1.644854 + 0.841621) / (1.959964 + 0.841621))
    assert np.isclose(finanzas.poder_para(unilateral, 669, unilateral=True), 0.80, atol=1e-3)


def test_el_modelo_probit_reproduce_el_auc_pedido():
    for auc in (0.55, 0.60, 0.70):
        assert np.isclose(finanzas.auc_probit(finanzas.b_para_auc(auc)), auc, atol=1e-6)
    assert finanzas.b_para_auc(0.5) == 0.0
    mejoras = [finanzas.mejora_top(a) for a in (0.55, 0.60, 0.70)]
    assert 0 < mejoras[0] < mejoras[1] < mejoras[2]


def test_sin_senal_las_pruebas_unilaterales_se_equivocan_alfa_de_las_veces():
    r = finanzas.simular_poder(0.5, 669, reps=4000)
    assert abs(r["n1_unilateral"] - 0.05) < 0.015
    assert abs(r["t0_orden"] - 0.05) < 0.015


def test_t0_tiene_mas_poder_que_n1_y_el_poder_sube_con_n():
    chica, grande = finanzas.simular_poder(0.58, 669), finanzas.simular_poder(0.58, 2500)
    assert chica["n1_bilateral"] < chica["n1_unilateral"] < chica["t0_orden"]
    assert grande["n1_unilateral"] > chica["n1_unilateral"]
    assert finanzas.simular_poder(0.58, 669) == chica  # misma semilla, mismo resultado


@pytest.mark.datos
def test_ce2019_reproduce_las_cifras_del_plan():
    if not (config.RAW / "ce2019" / "ce2019_cdmx_csv.zip").exists():
        pytest.skip("Falta el CE 2019 (just datos)")
    ce = finanzas.leer_ce2019()
    c = finanzas.cifras_ce(ce)
    assert c.unidades == 8_323
    assert round(c.pi) == 182_103
    assert round(c.inversion) == 364_787
    assert round(c.residual_max) == 155_799
    unidades = ce[(ce["municipio"] == "total") & (ce["estrato"] != "total")]["UE"].sum()
    assert unidades == 8_605


def test_estado_resultados_no_cuenta_dos_veces_los_no_abiertos():
    s = finanzas.PRELIMINARES_CE2019
    y = np.array([1, 0, 1, 0])
    p = np.array([0.9, 0.8, 0.2, 0.1])
    er = finanzas.estado_resultados(y, p, 0.5, s).set_index("celda")
    assert er.loc["TP", "total"] == pytest.approx(s.g - s.inversion)
    assert er.loc["FP", "total"] == pytest.approx(-s.inversion)
    suma = er.loc[er["cuenta"] == "suma", "total"].sum()
    assert suma == pytest.approx(s.g - 2 * s.inversion)


def test_curva_de_beneficio_acumula_en_orden_de_p():
    s = finanzas.PRELIMINARES_CE2019
    c = finanzas.curva_beneficio(np.array([0, 1]), np.array([0.2, 0.8]), s)
    assert c["beneficio"].iloc[0] == pytest.approx(s.g - s.inversion)  # primero la de p = 0.8
    assert c["beneficio"].iloc[1] == pytest.approx(s.g - 2 * s.inversion)


def test_tornado_en_el_escenario_base_da_el_ve_base():
    s = finanzas.PRELIMINARES_CE2019
    cifras = finanzas.CifrasCE(1, 1e6, 4e5, 2e5, 2, 1, 1, 3e5, 3e4)
    t = finanzas.tornado_ve(0.6, cifras, s)
    assert np.allclose(t["ve_base"], finanzas.ve(0.6, s))
    r = t.set_index("supuesto").loc["R, recuperación al cerrar"]
    assert r["ve_extremo_bajo"] == pytest.approx(finanzas.ve(0.6, s))
