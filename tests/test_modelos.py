"""Pruebas de la Fase 4 (PLAN.md §11) con datos de juguete: nunca con la etiqueta real.

`datos_de_juguete()` arma una cohorte con todas las variables del diccionario. Con `senal=True`, la
supervivencia depende de `dist_metro`, así que un modelo que aprende debe superar a B0; con
`senal=False` la etiqueta es al azar y ningún modelo debe encender la alarma de fuga.
"""

import joblib
import numpy as np
import pandas as pd
import pytest

from cafes import modelos, particion, variables

RAPIDO = modelos.Ajustes(
    n_trials=3,
    arboles_rf=20,
    max_arboles=60,
    parada=5,
    cs=4,
    n_jobs=1,
    alphas=4,
    rejilla_m3=(("max_features", ("sqrt",)), ("min_samples_leaf", (5, 20))),
)
"""Valores chicos para que las pruebas tarden segundos; los del plan son los de `Ajustes()`."""
VARS = ["comp_indep_a1", "oficinas_a2", "dist_metro", "pob_500", "tiene_tel", "alcaldia"]


def datos_de_juguete(n=500, senal=True, semilla=0) -> modelos.Datos:
    """Una cohorte de juguete en un rectángulo de la CDMX, con bloques K-Means."""
    rng = np.random.default_rng(semilla)
    dic = variables.diccionario()
    X = {}
    for _, v in dic.iterrows():
        u = v["unidad"]
        if u == "conteo":
            X[v["variable"]] = rng.poisson(5, n).astype(float)
        elif u == "personas":
            X[v["variable"]] = rng.poisson(1000, n).astype(float)
        elif u == "0/1":
            X[v["variable"]] = rng.binomial(1, 0.3, n)
        elif u == "categoría":
            X[v["variable"]] = rng.choice(["a", "b", "c"], n)
        else:
            X[v["variable"]] = rng.normal(500, 150, n)
    X = pd.DataFrame(X)
    X.loc[:4, "escolaridad_500"] = np.nan
    lat, lon = rng.uniform(19.3, 19.5, n), rng.uniform(-99.2, -99.0, n)
    bloque = particion.asignar_bloques(lat, lon, particion.crear_bloques(lat, lon, k=25))
    z = (X["dist_metro"] - 500) / 150
    p = 1 / (1 + np.exp(1.5 * z)) if senal else np.full(n, 0.5)
    y = rng.binomial(1, p)
    return modelos.Datos(X, y, lat, lon, bloque, VARS)


def test_los_folds_son_siempre_los_mismos():
    d = datos_de_juguete()
    a, _ = modelos.folds(d)
    b, _ = modelos.folds(d)
    assert all((x[0] == z[0]).all() and (x[1] == z[1]).all() for x, z in zip(a, b, strict=True))
    assert (modelos.fold_de(len(d.y), a) >= 0).all()  # todas se validan una vez


def test_partir_para_parada_aparta_bloques_completos():
    bloque = np.repeat(np.arange(20), 10)
    fit, es = modelos.partir_para_parada(bloque, semilla=1)
    assert len(np.unique(bloque[es])) == 3  # 15% de 20 bloques
    assert set(bloque[fit]).isdisjoint(bloque[es])


def test_regla_de_un_error_estandar():
    t = pd.DataFrame(
        {"log_loss": [0.650, 0.640, 0.620], "log_loss_ee": [0.01, 0.01, 0.02]},
        index=["M1", "M3", "M4a"],
    )
    assert modelos.regla_seleccion(t)[0] == "M3"  # 0.640 ≤ 0.620 + 0.02 y es más simple
    t.loc["M4a", "log_loss_ee"] = 0.005
    assert modelos.regla_seleccion(t)[0] == "M4a"  # nadie más simple queda dentro


def test_el_calibrador_corrige_una_probabilidad_exagerada():
    rng = np.random.default_rng(0)
    z = rng.normal(size=3000)
    y = rng.binomial(1, 1 / (1 + np.exp(-z)))
    exagerada = 1 / (1 + np.exp(-3 * z))  # ordena bien, pero es demasiado segura
    fold = np.arange(3000) % 5
    metodo, pc, perdidas = modelos.elegir_calibrador(exagerada, y, fold)
    assert metodo in ("platt", "isotonica")
    assert perdidas[metodo] < perdidas["sin calibrar"]
    assert ((pc >= modelos.LIMITE_P) & (pc <= 1 - modelos.LIMITE_P)).all()


def test_seleccion_de_punta_a_punta():
    d = datos_de_juguete(400)
    s = modelos.seleccionar(d, RAPIDO, comparar_con=("B0", "B1", "B2a"))
    assert list(s.tabla.index) == ["B0", "B1", "B2a", *modelos.ORDEN_SIMPLICIDAD]
    assert s.elegido in modelos.ORDEN_SIMPLICIDAD
    assert not s.oof.drop(columns="fold").isna().any().any()
    assert s.tabla.loc["M1", "auc"] > s.tabla.loc["B0", "auc"] + 0.1  # aprende la señal
    assert not s.tabla["alarma_fuga"].any()
    p = s.final.predict_proba(d.X)
    assert p.shape == (len(d.y), 2) and np.allclose(p.sum(axis=1), 1)
    assert set(s.calibradores) == set(modelos.ORDEN_SIMPLICIDAD)


def test_con_etiqueta_al_azar_ningun_modelo_parece_bueno():
    d = datos_de_juguete(senal=False)
    s = modelos.seleccionar(d, RAPIDO, modelos=("M1", "M4a"), comparar_con=("B0",))
    assert (s.tabla["auc"].astype(float) < 0.65).all()


def test_el_estudio_se_carga_y_no_se_vuelve_a_optimizar(tmp_path):
    d = datos_de_juguete(300)
    splits, _ = modelos.folds(d)
    ruta = tmp_path / "M4a.db"
    a = modelos.estudio("M4a", d, splits, RAPIDO, ruta)
    b = modelos.estudio("M4a", d, splits, RAPIDO, ruta)
    assert len(b.trials) == len(a.trials) == RAPIDO.n_trials
    assert b.best_value == a.best_value


def test_el_modelo_final_se_guarda_y_predice_igual(tmp_path):
    d = datos_de_juguete(300)
    s = modelos.seleccionar(d, RAPIDO, modelos=("M1", "M2"), comparar_con=())
    joblib.dump(s.final, tmp_path / "m.joblib")
    otra = joblib.load(tmp_path / "m.joblib")
    assert np.array_equal(otra.predict_proba(d.X), s.final.predict_proba(d.X))


def test_cv_anidada():
    d = datos_de_juguete(300)
    r = modelos.cv_anidada(d, RAPIDO, modelos=("M1", "M4a"))
    assert len(r) == len(d.y) and sorted(r["fold"].unique()) == [0, 1, 2, 3, 4]
    assert r["p"].between(0, 1).all() and set(r["elegido"]) <= {"M1", "M4a"}


@pytest.mark.parametrize("clave", ["M4a", "M4b"])
def test_boosting_con_y_sin_early_stopping(clave):
    d = datos_de_juguete(300)
    params = {"learning_rate": 0.1, "subsample": 0.8, "colsample_bytree": 0.8, "reg_lambda": 1.0}
    params |= {"num_leaves": 8, "min_child_samples": 10} if clave == "M4a" else {"max_depth": 3}
    m, n = modelos.ajustar_boosting(clave, params, d, RAPIDO, semilla=1)
    assert 1 <= n <= RAPIDO.max_arboles
    m2, n2 = modelos.ajustar_boosting(clave, params, d, RAPIDO, semilla=1, n_arboles=7)
    assert n2 == 7 and m2.predict_proba(d.X).shape == (300, 2)


def test_los_ajustes_por_defecto_son_los_del_plan():
    a = modelos.Ajustes()
    assert (a.n_trials, a.arboles_rf, a.max_arboles, a.parada, a.cs) == (100, 500, 2000, 50, 20)
    assert np.prod([len(v) for _, v in a.rejilla_m3]) == 12
