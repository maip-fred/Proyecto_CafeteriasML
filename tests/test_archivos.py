"""Pruebas de `archivos`: lo publicado no cambia en silencio, y el redondeo no es un cambio."""

import pandas as pd
import pytest

from cafes import archivos


@pytest.fixture
def publicada(tmp_path):
    """Una tabla como la de la selección de variables, ya publicada."""
    ruta = tmp_path / "tabla.csv"
    df = pd.DataFrame({"variable": ["a", "b"], "entra": [True, False], "importancia": [0.1, -0.2]})
    assert archivos.escribir_o_verificar(df, ruta) == "escrito"
    return df, ruta


def test_acepta_la_misma_tabla_y_no_la_reescribe(publicada):
    df, ruta = publicada
    antes = ruta.read_bytes()
    assert archivos.escribir_o_verificar(df, ruta) == "coincide"
    otra = df.assign(importancia=df["importancia"] + 1e-15)
    assert archivos.escribir_o_verificar(otra, ruta, tolerancia=1e-6) == "coincide"
    assert ruta.read_bytes() == antes


def test_sin_tolerancia_el_ultimo_decimal_es_un_error(publicada):
    df, ruta = publicada
    with pytest.raises(ValueError, match="no coincide"):
        archivos.escribir_o_verificar(df.assign(importancia=df["importancia"] + 1e-15), ruta)


@pytest.mark.parametrize(
    "cambio",
    [
        {"entra": [False, False]},  # una decisión distinta
        {"variable": ["a", "c"]},
        {"importancia": [0.1, -0.201]},  # más que el redondeo
        {"importancia": [0.1, None]},
        {"nueva": [1, 2]},
    ],
)
def test_con_tolerancia_un_cambio_de_verdad_sigue_siendo_error(publicada, cambio):
    df, ruta = publicada
    with pytest.raises(ValueError, match="no coincide"):
        archivos.escribir_o_verificar(df.assign(**cambio), ruta, tolerancia=1e-6)
