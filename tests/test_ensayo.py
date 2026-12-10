"""Pruebas del ensayo: sus reemplazos deben encontrar el texto exacto en el código del proyecto."""

import pytest

from cafes import config, ensayo


@pytest.mark.parametrize("tabla", [ensayo.SIN_ETIQUETAS_REALES, ensayo.RAPIDOS])
def test_cada_reemplazo_del_ensayo_aparece_una_vez(tabla):
    for ruta, pares in tabla.items():
        texto = (config.RAIZ / ruta).read_text(encoding="utf-8")
        for viejo, _ in pares:
            assert texto.count(viejo) == 1, (ruta, viejo)


def test_la_cohorte_completa_no_usa_la_etiqueta_real_en_el_ensayo():
    ((viejo, nuevo),) = ensayo.SIN_ETIQUETAS_REALES["src/cafes/robustez.py"]
    assert "et[etiqueta]" in viejo and "et[etiqueta]" not in nuevo
