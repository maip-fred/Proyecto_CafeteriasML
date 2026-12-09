import numpy as np

from cafes import finanzas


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
