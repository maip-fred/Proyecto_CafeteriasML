"""Pruebas del flujo del notebook 05 (PLAN.md §11) con datos de juguete."""

import numpy as np
import pandas as pd
import pytest
from test_modelos import RAPIDO, datos_de_juguete

from cafes import modelado, modelos, particion, preregistro


@pytest.fixture(scope="module")
def seleccion_juguete():
    d = datos_de_juguete(400)
    return d, modelos.seleccionar(
        d, RAPIDO, modelos=("M1", "M2", "M3", "M4a"), comparar_con=("B0",)
    )


@pytest.mark.parametrize("clave", ["M1", "M2", "M3", "M4a", "M4b"])
def test_estimador_fijo_reproduce_al_modelo_final(clave):
    d = datos_de_juguete(300)
    s = modelos.seleccionar(d, RAPIDO, modelos=(clave,), comparar_con=())
    fijo = modelado.estimador_fijo(s.final).fit(d.X[d.vars_modelo], d.y)
    crudo = s.final.estimador.predict_proba(d.X)[:, 1]
    # saga converge con tolerancia (tol = 1e-4): en M1 las p coinciden a la milésima, no al bit
    assert np.allclose(fijo.predict_proba(d.X[d.vars_modelo])[:, 1], crudo, atol=1e-3)
    assert modelado.hiperparametros(s.final)


def test_importancia_cv_encuentra_la_variable_con_senal(seleccion_juguete):
    d, s = seleccion_juguete
    splits, _ = modelos.folds(d)
    imp = modelado.importancia_cv(s.final, d, splits, repeticiones=3)
    assert imp["variable"].iloc[0] == "dist_metro"
    assert set(imp["variable"]) == set(d.vars_modelo)


def test_guardar_modelo_no_reemplaza_uno_congelado(seleccion_juguete, tmp_path):
    _, s = seleccion_juguete
    prereg = tmp_path / "preregistro.md"
    prereg.write_text(preregistro.PENDIENTE_HASH_MODELO + "\n", encoding="utf-8")
    ruta = tmp_path / "modelo_final.joblib"
    r = modelado.guardar_modelo(s.final, ruta, prereg)
    assert r["guardado"] and r["sha256"] == preregistro.sha256(ruta)
    preregistro.escribir_hash_modelo(ruta, prereg)
    antes = ruta.read_bytes()
    r2 = modelado.guardar_modelo(s.final, ruta, prereg)
    assert not r2["guardado"] and ruta.read_bytes() == antes
    assert particion.hash_registrado(prereg) == r2["sha256"]
    assert modelado.cargar_modelo(ruta).clave == s.final.clave


def test_la_cache_solo_calcula_una_vez(tmp_path):
    llamadas = []

    def calcular():
        llamadas.append(1)
        return pd.DataFrame({"a": [1, 2]})

    a, de_cache_a = modelado.en_cache("x", "clave1", calcular, tmp_path)
    b, de_cache_b = modelado.en_cache("x", "clave1", calcular, tmp_path)
    assert not de_cache_a and de_cache_b and len(llamadas) == 1 and a.equals(b)
    modelado.en_cache("x", "clave2", calcular, tmp_path)
    assert len(llamadas) == 2


def test_la_clave_de_la_cv_anidada_cambia_con_la_etiqueta_y_los_ajustes():
    d = datos_de_juguete(200)
    k = modelado.clave_experimento(d, "y_enlace_rs", RAPIDO)
    assert k == modelado.clave_experimento(d, "y_enlace_rs", RAPIDO)
    assert k != modelado.clave_experimento(d, "y_id", RAPIDO)
    d2 = modelos.Datos(d.X, 1 - d.y, d.lat, d.lon, d.bloque, d.vars_modelo)
    assert k != modelado.clave_experimento(d2, "y_enlace_rs", RAPIDO)


def test_el_codigo_que_decide_el_modelo_sigue_como_al_congelarlo(monkeypatch):
    """Si falla, los estudios de `reports/optuna/` ya no corresponden al código que los generó."""
    assert modelado.codigo_decisivo() == modelado.CODIGO_DECISIVO
    d = datos_de_juguete(200)
    k = modelado.clave_experimento(d, "y_id", RAPIDO)
    monkeypatch.setattr(modelado, "codigo_decisivo", lambda: "otro código")
    assert modelado.clave_experimento(d, "y_id", RAPIDO) != k


def test_guardar_modelo_en_un_clon_limpio_exige_el_mismo_sha(seleccion_juguete, tmp_path):
    _, s = seleccion_juguete
    prereg = tmp_path / "preregistro.md"
    prereg.write_text(preregistro.PENDIENTE_HASH_MODELO + "\n", encoding="utf-8")
    ruta = tmp_path / "modelo_final.joblib"
    modelado.guardar_modelo(s.final, ruta, prereg)
    preregistro.escribir_hash_modelo(ruta, prereg)
    ruta.unlink()  # el clon limpio no trae el modelo (va como release)
    r = modelado.guardar_modelo(s.final, ruta, prereg)  # el mismo modelo: mismo SHA
    assert r["guardado"] and r["sha256"] == particion.hash_registrado(prereg)
    ruta.unlink()
    otro = modelos.ModeloFinal("M1", None, s.final.calibrador, ["x"])
    with pytest.raises(FileNotFoundError, match="release"):
        modelado.guardar_modelo(otro, ruta, prereg)
    assert not ruta.exists()


def test_la_cv_anidada_repite_la_seleccion_de_variables_en_cada_fold():
    d = datos_de_juguete(300)
    vistos = []

    def elegir(d_tr):
        vistos.append(len(d_tr.y))
        return ["dist_metro", "alcaldia"]

    r = modelos.cv_anidada(d, RAPIDO, modelos=("M1",), elegir_variables=elegir)
    assert len(vistos) == RAPIDO.n_splits and max(vistos) < len(d.y)
    assert (r["n_variables"] == 2).all() and r["p"].notna().all()
