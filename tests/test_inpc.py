"""Pruebas del INPC de la API del INEGI, sin red (PLAN.md §8.2).

La respuesta de juguete tiene la forma real de la API (verificada el 2026-12-08 con la serie 910392).
"""

import json

import pandas as pd
import pytest

from cafes import archivos, config, finanzas, inpc


def _respuesta(meses, valor=100.0, **cambios):
    """JSON como el de la API: observaciones de la más reciente a la más antigua."""
    serie = {
        "INDICADOR": inpc.INDICADOR,
        "FREQ": inpc.FRECUENCIA_MENSUAL,
        "UNIT": inpc.UNIDAD_BASE_2018,
        "OBSERVATIONS": [
            {"TIME_PERIOD": p.strftime("%Y/%m"), "OBS_VALUE": f"{valor + i:.20f}"}
            for i, p in enumerate(pd.period_range(*meses, freq="M"))
        ][::-1],
        **cambios,
    }
    return json.dumps({"Series": [serie]}).encode()


def test_parsea_y_ordena_los_meses():
    t = inpc.parsear_serie(_respuesta(("2017-11", "2018-02")))
    assert t["periodo"].tolist() == ["2017-11", "2017-12", "2018-01", "2018-02"]
    assert t["indice"].tolist() == [100.0, 101.0, 102.0, 103.0]


def test_rechaza_otra_serie():
    with pytest.raises(ValueError):
        inpc.parsear_serie(_respuesta(("2018-01", "2018-02"), FREQ="9"))
    with pytest.raises(ValueError):
        inpc.parsear_serie(_respuesta(("2018-01", "2018-02"), INDICADOR="628194"))


def test_recorta_y_exige_todos_los_meses():
    t = inpc.parsear_serie(_respuesta(("2017-01", "2025-06")))
    r = inpc.recortar(t)
    assert len(r) == 84 and r["periodo"].iat[0] == "2018-01" and r["periodo"].iat[-1] == "2024-12"
    with pytest.raises(ValueError):
        inpc.recortar(t.drop(index=30))


def test_la_clave_nunca_aparece_en_un_mensaje():
    assert inpc._sin_clave("https://x/abc-123?type=json", "abc-123") == "https://x/***?type=json"


def test_el_csv_publicado_se_lee_y_da_el_deflactor(tmp_path):
    t = inpc.recortar(inpc.parsear_serie(_respuesta(("2018-01", "2024-12"))))
    ruta = tmp_path / "inpc_mensual.csv"
    assert archivos.escribir_o_verificar(t, ruta, float_format=inpc.FORMATO) == "escrito"
    assert archivos.escribir_o_verificar(t, ruta, float_format=inpc.FORMATO) == "coincide"
    serie = finanzas.leer_inpc(ruta)
    # 2018: 100 a 111 (promedio 105.5); 2024: 172 a 183 (promedio 177.5).
    assert finanzas.deflactor(serie) == pytest.approx(177.5 / 105.5)


@pytest.mark.datos
def test_inpc_publicado_coincide_con_los_boletines():
    ruta = config.MANUAL / "inpc_mensual.csv"
    if not ruta.exists():
        pytest.skip("Falta data/manual/inpc_mensual.csv (just inpc)")
    s = finanzas.leer_inpc(ruta)
    # INEGI, boletín 7/25: diciembre de 2024 = 137.949, +0.38% mensual, 4.21% anual.
    assert round(s[pd.Period("2024-12", "M")], 3) == 137.949
    assert round(100 * (s[pd.Period("2024-12", "M")] / s[pd.Period("2024-11", "M")] - 1), 2) == 0.38
    assert round(100 * (s[pd.Period("2024-12", "M")] / s[pd.Period("2023-12", "M")] - 1), 2) == 4.21
    # INEGI, comunicado 004/19: diciembre de 2018, +0.70% mensual.
    assert round(100 * (s[pd.Period("2018-12", "M")] / s[pd.Period("2018-11", "M")] - 1), 2) == 0.70
