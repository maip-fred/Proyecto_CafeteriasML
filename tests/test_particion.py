"""Pruebas del sellado del test y de la CV con banda (PLAN.md §1.4 regla 2, §9.1 y §11.1).

Las propiedades clave se comprueban por fuerza bruta, par por par: ninguna cafetería de
entrenamiento queda a menos de la banda de una de test (o de validación), y el test no se puede
abrir sin el modelo congelado.
"""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from cafes import geo, particion


def _cohorte(n=3000, semilla=0):
    """Cafeterías de juguete repartidas en un rectángulo de la CDMX, con una etiqueta al azar."""
    rng = np.random.default_rng(semilla)
    return pd.DataFrame(
        {
            "id": [f"{i}" for i in range(n)],
            "lat": rng.uniform(19.30, 19.50, n),
            "lon": rng.uniform(-99.20, -99.00, n),
            "y": rng.integers(0, 2, n),
        }
    )


def _distancia_minima(a, b):
    """Distancia mínima (m) de cada punto de `a` a los de `b`, por fuerza bruta."""
    d = geo.haversine_m(
        a["lat"].to_numpy()[:, None],
        a["lon"].to_numpy()[:, None],
        b["lat"].to_numpy()[None, :],
        b["lon"].to_numpy()[None, :],
    )
    return d.min(axis=1)


def test_metros_coinciden_con_haversine():
    xy = particion.a_metros([19.40, 19.41], [-99.10, -99.10])
    d_proy = np.hypot(*(xy[1] - xy[0]))
    # Difieren menos de 1%: haversine usa una esfera (a 19° exagera el norte–sur en ~0.5%) y la
    # cónica de EPSG:6372 tiene una escala de ~0.998 a esta latitud. Para los bloques da igual.
    assert abs(d_proy - geo.haversine_m(19.40, -99.10, 19.41, -99.10)) / d_proy < 0.01


def test_bloques_deterministas():
    c = _cohorte()
    a = particion.crear_bloques(c["lat"], c["lon"])
    b = particion.crear_bloques(c["lat"], c["lon"])
    assert len(a) == particion.K_BLOQUES and np.allclose(a[["x", "y"]], b[["x", "y"]])


def test_eleccion_del_test_cumple_la_regla_y_anota_las_semillas():
    c = _cohorte()
    bloque = particion.asignar_bloques(
        c["lat"], c["lon"], particion.crear_bloques(c["lat"], c["lon"])
    )
    rng = np.random.default_rng(5)
    etiquetas = pd.DataFrame({"a": c["y"], "b": rng.integers(0, 2, len(c))})
    test, intentos = particion.elegir_test(bloque, etiquetas)
    assert len(test) == particion.N_BLOQUES_TEST
    assert intentos["cumple"].iloc[-1] and not intentos["cumple"].iloc[:-1].any()
    assert intentos["semilla"].iloc[0] == particion.config.SEMILLA
    ult = intentos.iloc[-1]
    assert 0.15 <= ult["fraccion_test"] <= 0.25
    for e in ("a", "b"):  # D22: la regla se cumple con todas las etiquetas a la vez
        assert abs(ult[f"cierre_test_{e}"] - ult[f"cierre_global_{e}"]) <= 0.05


def test_banda_por_fuerza_bruta_y_su_respaldo():
    c = _cohorte(1500)
    es_test = (c["lat"] > 19.45).to_numpy()
    quitar, radio = particion.aplicar_banda(c["lat"], c["lon"], es_test)
    train = c[~es_test & ~quitar]
    assert (_distancia_minima(train, c[es_test]) >= radio).all()
    assert not (quitar & es_test).any()
    # Un test salpicado por todo el mapa quitaría más del 25% con 1 km: se usa la de 500 m.
    salpicado = np.zeros(len(c), dtype=bool)
    salpicado[::7] = True
    _, radio2 = particion.aplicar_banda(c["lat"], c["lon"], salpicado)
    assert radio2 == particion.BANDA_RESPALDO_M


def test_sellar_escribe_y_vuelve_a_dar_el_mismo_test(tmp_path):
    c = _cohorte()
    rutas = {
        "ruta_bloques": tmp_path / "bloques.csv",
        "ruta_semillas": tmp_path / "semillas.csv",
        "ruta_train": tmp_path / "train.parquet",
        "ruta_test": tmp_path / "test.parquet",
    }
    r = particion.sellar(c, ["y"], **rutas)
    train, test = pd.read_parquet(rutas["ruta_train"]), pd.read_parquet(rutas["ruta_test"])
    assert set(train["id"]).isdisjoint(test["id"])
    assert r["n_train"] + r["n_test"] + r["n_banda"] == len(c)
    assert (_distancia_minima(train, test) >= r["radio_banda_m"]).all()
    # Con bloques.csv ya escrito, aunque cambie el orden de las filas, el test es el mismo.
    r2 = particion.sellar(c.sample(frac=1, random_state=1), ["y"], **rutas)
    assert set(pd.read_parquet(rutas["ruta_test"])["id"]) == set(test["id"])
    assert r2["bloques_test"] == r["bloques_test"]


def test_el_test_no_se_abre_sin_el_modelo_congelado(tmp_path, monkeypatch):
    ruta_test = tmp_path / "test.parquet"
    _cohorte(10).to_parquet(ruta_test)
    modelo = tmp_path / "modelo.joblib"
    modelo.write_bytes(b"modelo de juguete")
    prereg = tmp_path / "preregistro.md"
    prereg.write_text(
        "**SHA-256 de `models/modelo_final.joblib`:** _(pendiente)_", encoding="utf-8"
    )
    kw = {
        "ruta": ruta_test,
        "ruta_modelo": modelo,
        "ruta_preregistro": prereg,
        "ruta_registro": tmp_path / "registro_test.csv",
    }
    monkeypatch.setattr(particion, "_tag_existe", lambda tag: False)
    with pytest.raises(PermissionError):
        particion.cargar_test(**kw)
    monkeypatch.setattr(particion, "_tag_existe", lambda tag: True)
    with pytest.raises(PermissionError):  # sin hash registrado
        particion.cargar_test(**kw)
    prereg.write_text(
        f"**SHA-256 de `models/modelo_final.joblib`:** `{'0' * 64}`", encoding="utf-8"
    )
    with pytest.raises(PermissionError):  # otro modelo
        particion.cargar_test(**kw)
    h = hashlib.sha256(modelo.read_bytes()).hexdigest()
    prereg.write_text(f"**SHA-256 de `models/modelo_final.joblib`:** `{h}`", encoding="utf-8")
    with pytest.raises(PermissionError, match="apertura"):  # falta registrar la apertura
        particion.cargar_test(**kw)
    particion.registrar_apertura(
        ruta=kw["ruta_registro"], ruta_modelo=modelo, ruta_preregistro=prereg
    )
    assert len(particion.cargar_test(**kw)) == 10


def test_la_apertura_del_test_se_registra_una_vez(tmp_path, monkeypatch):
    modelo = tmp_path / "modelo.joblib"
    modelo.write_bytes(b"modelo de juguete")
    prereg = tmp_path / "preregistro.md"
    h = hashlib.sha256(modelo.read_bytes()).hexdigest()
    prereg.write_text(f"**SHA-256 de `models/modelo_final.joblib`:** `{h}`", encoding="utf-8")
    registro = tmp_path / "registro_test.csv"
    kw = {"ruta": registro, "ruta_modelo": modelo, "ruta_preregistro": prereg}
    monkeypatch.setattr(particion, "_tag_existe", lambda tag: False)
    with pytest.raises(PermissionError):  # sin el tag no se registra nada
        particion.registrar_apertura(**kw)
    assert len(particion.aperturas(registro)) == 0
    monkeypatch.setattr(particion, "_tag_existe", lambda tag: True)
    r = particion.registrar_apertura(**kw)
    assert len(r) == 1 and r["sha256_modelo"].iloc[0] == h
    with pytest.raises(PermissionError, match="ya se abrió"):
        particion.registrar_apertura(**kw)
    r = particion.registrar_apertura(forzar=True, **kw)
    assert len(r) == 2 and r["motivo"].iloc[1].startswith("forzada")


def test_la_banda_es_lo_que_no_es_entrenamiento_ni_test_y_tiene_el_candado(tmp_path, monkeypatch):
    c = _cohorte(30)
    rutas = {k: tmp_path / f"{k}.parquet" for k in ("ruta", "ruta_train", "ruta_test")}
    c.to_parquet(rutas["ruta"])
    c.iloc[:20].to_parquet(rutas["ruta_train"])
    c.iloc[20:25].to_parquet(rutas["ruta_test"])
    bloques = particion.crear_bloques(c["lat"], c["lon"], k=3)
    rutas["ruta_bloques"] = tmp_path / "bloques.csv"
    bloques.to_csv(rutas["ruta_bloques"], index=False)
    modelo = tmp_path / "modelo.joblib"
    modelo.write_bytes(b"modelo de juguete")
    prereg = tmp_path / "preregistro.md"
    h = hashlib.sha256(modelo.read_bytes()).hexdigest()
    prereg.write_text(f"**SHA-256 de `models/modelo_final.joblib`:** `{h}`", encoding="utf-8")
    kw = {
        **rutas,
        "ruta_modelo": modelo,
        "ruta_preregistro": prereg,
        "ruta_registro": tmp_path / "r.csv",
    }
    monkeypatch.setattr(particion, "_tag_existe", lambda tag: True)
    with pytest.raises(PermissionError):  # sin la apertura registrada
        particion.cargar_banda(**kw)
    particion.registrar_apertura(
        ruta=kw["ruta_registro"], ruta_modelo=modelo, ruta_preregistro=prereg
    )
    banda = particion.cargar_banda(**kw)
    assert banda["id"].tolist() == c["id"].iloc[25:].tolist()
    assert banda["bloque"].isin(bloques["bloque"]).all()


def test_cv_con_banda_por_fuerza_bruta():
    c = _cohorte(2000)
    bloque = particion.asignar_bloques(
        c["lat"], c["lon"], particion.crear_bloques(c["lat"], c["lon"])
    )
    cv = particion.GroupKFoldConBanda(c["lat"], c["lon"])
    folds = list(cv.split(c, c["y"], groups=bloque))
    assert len(folds) == 5 and len(cv.tamanos_) == 5
    for (tr, va), t in zip(folds, cv.tamanos_, strict=True):
        assert set(bloque[tr]).isdisjoint(bloque[va])
        assert (_distancia_minima(c.iloc[tr], c.iloc[va]) >= t["radio_m"]).all()
    assert list(cv.split(c, c["y"], groups=bloque))[0][1].tolist() == folds[0][1].tolist()


def test_ningun_notebook_salvo_02_y_06_toca_los_archivos_sellados():
    raiz = Path(__file__).resolve().parents[1] / "notebooks"
    for nb in raiz.glob("*.ipynb"):
        texto = nb.read_text(encoding="utf-8")
        if nb.name[:2] != "06":  # la X del test solo la abre la evaluación final
            assert "X_a_test" not in texto and "cargar_x_test" not in texto, nb.name
        if nb.name[:2] in ("02", "06"):
            continue
        assert "test_sellado" not in texto and "cohorte_a_completa" not in texto, nb.name


def test_sellar_variables_escribe_la_x_del_test_sin_devolverla(tmp_path, monkeypatch):
    import test_fugas
    import test_variables

    from cafes import matriz

    ruta_test = tmp_path / "test.parquet"
    test_variables._puntos().to_parquet(ruta_test)
    rutas = {
        "ruta_test": ruta_test,
        "ruta_x": tmp_path / "X_test.parquet",
        "ruta_resumen": tmp_path / "resumen.json",
    }
    r = particion.sellar_variables(**rutas, ctx=test_fugas.contexto_de_juguete())
    assert set(r) == {"filas", "columnas", "sha256_x_test"}  # ni un valor de X
    assert r["filas"] == 1 and r["columnas"] == matriz.columnas()
    assert hashlib.sha256(rutas["ruta_x"].read_bytes()).hexdigest() == r["sha256_x_test"]
    assert rutas["ruta_resumen"].exists()
    # Se abre solo con el modelo congelado, igual que el test.
    monkeypatch.setattr(particion, "_tag_existe", lambda tag: False)
    with pytest.raises(PermissionError):
        particion.cargar_x_test(rutas["ruta_x"], tmp_path / "modelo.joblib", tmp_path / "p.md")
