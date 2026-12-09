"""Pruebas de las utilidades geográficas (PLAN.md §5.4, `test_geo.py`).

Haversine contra un valor calculado a mano y búsqueda de vecinos en un radio.
"""

import numpy as np

from cafes import geo


def test_haversine_contra_valor_a_mano():
    # 0.001 grados de latitud = 2·π·R/360/1000 m, en cualquier longitud.
    esperado = 2 * np.pi * geo.RADIO_TIERRA_M / 360 / 1000
    assert np.isclose(geo.haversine_m(19.4, -99.1, 19.401, -99.1), esperado)
    # Un grado de longitud en el ecuador.
    assert np.isclose(geo.haversine_m(0, 0, 0, 1), 2 * np.pi * geo.RADIO_TIERRA_M / 360)


def test_vecinos_en_radio():
    lat = np.array([19.4, 19.4009, 19.41])  # a 0 m, ~100 m y ~1.1 km del primero
    lon = np.array([-99.1, -99.1, -99.1])
    ind, dist = geo.vecinos_en_radio(geo.arbol(lat, lon), [19.4], [-99.1], 150)
    assert sorted(ind[0]) == [0, 1]
