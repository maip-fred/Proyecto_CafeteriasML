"""Pruebas del enlace y las etiquetas (PLAN.md §5.4, `test_enlace.py`).

Un `id` que reaparece sobrevive; un cambio de `id` con el mismo nombre a r* o menos sobrevive;
una mudanza a más de r* cuenta como cierre; los posibles reemplazos y sus dos reglas; r* solo usa
los pares confiables. Las coordenadas se construyen en metros con `M`.
"""

import numpy as np
import pandas as pd

from cafes import enlace

M = 1 / 111_195  # grados de latitud por metro, aproximadamente


def _df(filas):
    """Edición de juguete: cada fila completa las columnas que no se indican con valores base."""
    base = {"raz_social": None, "codigo_act": "722515", "tipo_unidad": "Fijo", "lon": -99.1}
    return pd.DataFrame([{**base, **f} for f in filas])


def test_reaparece_cambia_de_id_o_se_muda():
    a = _df(
        [
            {"id": "1", "nom_estab": "Cafe Luna", "lat": 19.40},
            {"id": "2", "nom_estab": "Cafe Sol", "lat": 19.41},
            {"id": "3", "nom_estab": "Cafe Mar", "lat": 19.42},
            {"id": "4", "nom_estab": "Cafe Rio", "lat": 19.43},
        ]
    )
    b = _df(
        [
            {"id": "1", "nom_estab": "Cafe Luna", "lat": 19.40 + 20 * M},  # reaparece a 20 m
            {
                "id": "9",
                "nom_estab": "Cafe Sol",
                "lat": 19.41 + 50 * M,
            },  # otro id, mismo nombre, 50 m
            {"id": "3", "nom_estab": "Cafe Mar", "lat": 19.42 + 900 * M},  # mismo id, a 900 m
            {
                "id": "8",
                "nom_estab": "Tortas Pepe",
                "lat": 19.43 + 10 * M,
            },  # otro negocio en el sitio
        ]
    )
    out, r = enlace.etiquetar(a, b, ids_t0={"1", "2", "3", "4"}, r=100)
    assert r == 100
    assert list(out["y_id"]) == [1, 0, 0, 0]
    assert list(out["y_enlace_rs"]) == [1, 1, 0, 0]  # el 2 se rescata; el 3 se mudó a más de r
    assert list(out["estrato"].astype(str)) == ["E1", "E3", "E1", "E4"]
    assert list(out["y_sitio"]) == [1, 1, 0, 1]  # el 4 tiene otra cafetería a 10 m


def test_posible_reemplazo_y_sus_dos_reglas():
    a = _df([{"id": "1", "nom_estab": "Cafe Luna", "lat": 19.4}])
    b = _df([{"id": "1", "nom_estab": "Tlapaleria Hernandez", "lat": 19.4, "codigo_act": "467111"}])
    out, _ = enlace.etiquetar(a, b, ids_t0={"1"}, r=100)
    assert out["posible_reemplazo"].iat[0] and out["estrato"].iat[0] == "E2a"
    assert out["y_enlace_rs"].iat[0] == 1 and out["y_enlace_rc"].iat[0] == 0
    assert out["y_sitio"].iat[0] == 0  # la unidad de b no es cafetería


def test_misma_razon_social_rescata_aunque_cambie_el_nombre():
    a = _df(
        [{"id": "1", "nom_estab": "Cafe Luna", "raz_social": "LUNA CAFE SA DE CV", "lat": 19.4}]
    )
    b = _df(
        [
            {
                "id": "7",
                "nom_estab": "Moon Coffee",
                "raz_social": "Luna Cafe, S.A. de C.V.",
                "lat": 19.4 + 30 * M,
            }
        ]
    )
    out, _ = enlace.etiquetar(a, b, ids_t0={"1"}, r=100)
    assert out["rescatado"].iat[0] and out["y_enlace_rs"].iat[0] == 1


def test_radio_empirico_usa_solo_pares_confiables():
    pares = pd.DataFrame(
        {
            "enlazado_id": [True] * 4 + [True],
            "dist_m": [10.0, 20.0, 30.0, 40.0, 5000.0],
            "sim": [100, 90, 85, 100, 10],
            "mismo_rs": [False] * 5,
        }
    )
    assert enlace.radio_empirico(pares, q=1.0) == 40.0
    assert np.isclose(enlace.radio_empirico(pares, q=0.5), 25.0)
