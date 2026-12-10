"""Cohorte B y backtest B → A [Nv2] (PLAN.md §7.5, §10.7 y §13.6; preregistro §12; D27).

La cohorte B son las cafeterías independientes fijas que entraron al DENUE entre 2010-08 y 2014-12
(`cohortes.embudo_cohorte_b`), con t0 = 2014-12-31. Su etiqueta es `y_id` contra el DENUE 11/2019,
antes del COVID (contra 11/2020 se reporta como sensibilidad), y no se audita.

El backtest entrena con B **el mismo procedimiento** que la cohorte A: la selección de variables
(pasos 1 a 3, D23), los candidatos M1–M4b, la regla de selección y la calibración, y congela el
modelo antes de abrir el test. Después de abrirlo se evalúa en toda la cohorte A (notebook `06`).

Las variables son las comunes a A y B: todas menos `cierre_hist_500`, que no existe para B (el DENUE
2010 usa SCIAN 2007 y no tiene la clase 722515).
"""

from pathlib import Path

import numpy as np
import pandas as pd

from cafes import cohortes, config, denue, enlace, matriz, modelos, particion, seleccion, variables

EDICION_ETIQUETA = "2019_11"
"""Contra qué edición se mide si la cafetería de B sobrevivió (D27): antes del COVID."""

EDICION_SENSIBILIDAD = "2020_11"
"""La edición que decía el plan; su etiqueta se reporta como sensibilidad (D27)."""

SIN_B = ("cierre_hist_500",)
"""Las variables que no existen para B."""

RUTA_COHORTE = config.PROCESSED / "cohorte_b.parquet"
RUTA_X = config.PROCESSED / "X_b.parquet"
RUTA_MODELO = config.RAIZ / "models" / "modelo_b.joblib"


def construir_cohorte() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """La cohorte B con sus etiquetas y su bloque espacial.

    La razón social solo vive en memoria (para enlazar) y no sale de aquí.

    Returns:
        - La cohorte (sin razón social ni contacto) con `y_id` (contra 11/2019), `y_id_2020` (contra
          11/2020) y `bloque` (el de `bloques.csv` más cercano, como en A).
        - El embudo.
        - Una fila por etiqueta: edición, el radio r, la tasa de cierre y coincidencia con la principal.
    """
    t15 = denue.leer_edicion(matriz.EDICION_T0_B, con_pii=True)
    cb, embudo = cohortes.embudo_cohorte_b(t15)
    a = cb.merge(t15[["id", "raz_social"]], on="id", how="left")
    ids_t0 = set(t15["id"].dropna())
    del t15
    filas = []
    for edicion, col in ((EDICION_ETIQUETA, "y_id"), (EDICION_SENSIBILIDAD, "y_id_2020")):
        b = denue.leer_edicion(edicion, con_pii=True)
        et, r = enlace.etiquetar(a, b, ids_t0)
        cb[col] = et["y_id"].to_numpy().astype(int)
        filas.append(
            {
                "edicion": edicion,
                "etiqueta": col,
                "r_estrella": r,
                "tasa_cierre": 1 - cb[col].mean(),
            }
        )
        del b
    resumen = pd.DataFrame(filas)
    resumen["coincide_con_principal"] = [1.0, float((cb["y_id"] == cb["y_id_2020"]).mean())]
    bloques = pd.read_csv(particion.RUTA_BLOQUES)
    cb["bloque"] = particion.asignar_bloques(cb["lat"], cb["lon"], bloques)
    return cb, embudo, resumen


def variables_candidatas() -> list[str]:
    """Las variables del diccionario que existen para B, en su orden."""
    return [v for v in variables.diccionario()["variable"] if v not in SIN_B]


def datos(y: str = "y_id") -> modelos.Datos:
    """El entrenamiento del backtest: la cohorte B y su X, con las variables candidatas.

    Raises:
        ValueError: si la X y la cohorte no tienen los mismos `id` en el mismo orden.
    """
    cb = pd.read_parquet(RUTA_COHORTE)
    X = pd.read_parquet(RUTA_X)
    if X["id"].tolist() != cb["id"].tolist():
        raise ValueError("La X y la cohorte B no tienen los mismos id en orden")
    return modelos.Datos(
        X=X,
        y=cb[y].astype(int).to_numpy(),
        lat=cb["lat"].to_numpy(),
        lon=cb["lon"].to_numpy(),
        bloque=cb["bloque"].to_numpy(),
        vars_modelo=variables_candidatas(),
    )


def seleccionar_variables(d: modelos.Datos, n_jobs: int = 8) -> dict:
    """Los pasos 1 a 3 de la selección (D23) en B, con el mismo código que en A.

    Returns:
        `vars` (las que entran), `tabla` (la tabla final), `correlacion` (el paso 1) y `l1` (la
        ruta L1, para su figura).
    """
    orden = variables_candidatas()
    vars_paso1, tabla_corr = seleccion.quitar_correlacionadas(d.X[orden], orden)
    cv, _ = modelos.folds(modelos.Datos(d.X, d.y, d.lat, d.lon, d.bloque, vars_paso1))
    l1 = seleccion.ruta_l1(d.X, d.y, vars_paso1, cv, n_jobs=n_jobs)
    perm = seleccion.permutacion_rf(d.X, d.y, vars_paso1, cv, n_jobs=n_jobs)
    tabla = seleccion.tabla_final(vars_paso1, l1["por_variable"], perm, tabla_corr)
    return {
        "vars": tabla.loc[tabla["entra"].astype(bool), "variable"].tolist(),
        "tabla": tabla,
        "correlacion": tabla_corr,
        "l1": l1,
    }


def cierre_por_quintil(X: pd.DataFrame, y, variable: str = "oficinas_pd_500") -> pd.DataFrame:  # noqa: N803
    """H2, la parte descriptiva: la tasa de cierre por quintil de una variable (PLAN.md §9.5).

    Returns:
        Una fila por quintil: sus límites, n y la tasa de cierre.
    """
    q = pd.qcut(X[variable].rank(method="first"), 5, labels=[1, 2, 3, 4, 5])
    t = pd.DataFrame({"quintil": q, "valor": X[variable].to_numpy(), "cierre": 1 - np.asarray(y)})
    return (
        t.groupby("quintil", observed=True)
        .agg(
            desde=("valor", "min"),
            hasta=("valor", "max"),
            n=("cierre", "size"),
            cierre=("cierre", "mean"),
        )
        .reset_index()
    )


def guardar_modelo(final: modelos.ModeloFinal, ruta: Path = RUTA_MODELO) -> dict:
    """Guarda el modelo B con la misma lógica que el principal (`modelado.guardar_modelo`).

    - Sin SHA-256 en el preregistro §12: escribe `ruta` (antes de congelarlo).
    - Con SHA-256 y el archivo en disco: no lo toca.
    - Con SHA-256 y sin el archivo (un clon limpio): guarda el reentrenado solo si tiene ese SHA-256.

    Raises:
        FileNotFoundError: si falta el modelo congelado y el reentrenado no tiene su SHA-256.
    """
    import joblib

    from cafes import preregistro

    registrado = preregistro.hash_modelo_b()
    if registrado is not None and ruta.exists():
        return {"guardado": False, "sha256": preregistro.sha256(ruta), "congelado": True}
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if registrado is None:
        joblib.dump(final, ruta)
        return {"guardado": True, "sha256": preregistro.sha256(ruta), "congelado": False}
    temporal = ruta.with_suffix(".reentrenado.joblib")
    joblib.dump(final, temporal)
    if preregistro.sha256(temporal) != registrado:
        temporal.unlink()
        raise FileNotFoundError(
            "Falta models/modelo_b.joblib y el reentrenado no tiene el SHA-256 congelado (§12)"
        )
    temporal.replace(ruta)
    return {"guardado": True, "sha256": registrado, "congelado": True}


BASELINES_B = ("B0", "B1", "B1b", "B2a")
"""Los baselines de referencia del backtest (preregistro §12), ajustados en B."""


def evaluar_en_a(
    final_b, d_b: modelos.Datos, X_a: pd.DataFrame, y_a, bloque_a, s, n: int | None = None
) -> dict:  # noqa: N803
    """El backtest del preregistro §12: el modelo B, congelado, en toda la cohorte A.

    Args:
        final_b: el modelo B congelado (`models/modelo_b.joblib`).
        d_b: los datos de B (para ajustar los baselines de referencia en B).
        X_a: la X de toda la cohorte A (entrenamiento, test y banda).
        y_a: su etiqueta congelada.
        bloque_a: su bloque, para el bootstrap.
        s: el escenario financiero base (`finanzas.Supuestos`).
        n: réplicas del bootstrap; si falta, las de `criterios.evaluar` (1,000).

    Returns:
        `puntual` y `replicas` (de `criterios.evaluar`, bootstrap por bloques de A), `tabla` (las
        cifras del §12 con su IC y su límite t) y `lectura`.
    """
    from cafes import baselines, criterios

    y_a = np.asarray(y_a, dtype=int)
    probs = {"modelo": final_b.predict_proba(X_a)[:, 1]}
    for b in BASELINES_B:
        probs[b] = baselines.BASELINES[b]().fit(d_b.X, d_b.y).predict_proba(X_a)[:, 1]
    puntual, rep = criterios.evaluar(y_a, probs, bloque_a, s, **({} if n is None else {"n": n}))
    res = criterios.resumen(puntual, rep).set_index("cifra")
    filas = [
        ("AUC del modelo B en A (principal)", "auc_modelo"),
        ("Log-loss del modelo B", "log_loss_modelo"),
        ("Log-loss de la tasa base de B (B0)", "log_loss_B0"),
        ("Diferencia de log-loss contra B0", "dif_log_loss_B0"),
        ("ECE", "ece_modelo"),
        ("ΔVE_10 (pesos)", "delta_ve10_modelo"),
        *((f"AUC de {b} (ajustado en B)", f"auc_{b}") for b in BASELINES_B if b != "B0"),
    ]
    tabla = pd.DataFrame(
        [
            {
                "cifra": nombre,
                "clave": c,
                "valor": res.loc[c, "valor"],
                "ic_inf": res.loc[c, "ic_t_inf"],
                "ic_sup": res.loc[c, "ic_t_sup"],
                "limite_t": res.loc[c, "limite_t"],
            }
            for nombre, c in filas
            if c in res.index
        ]
    )
    deriva = float(probs["modelo"].mean() - y_a.mean())
    tabla.loc[len(tabla)] = {
        "cifra": "Supervivencia media predicha − observada (drift)",
        "clave": "deriva",
        "valor": deriva,
        "ic_inf": np.nan,
        "ic_sup": np.nan,
        "limite_t": np.nan,
    }
    ordena = bool(res.loc["auc_modelo", "limite_t"] > 0.5)
    lectura = (
        "El modelo entrenado con la cohorte B (2014 → 2019) ordena mejor que el azar a la cohorte A "
        "(2019 → 2024): el límite t del AUC queda arriba de 0.5."
        if ordena
        else "No hay evidencia de que el modelo entrenado con la cohorte B ordene mejor que el azar a "
        "la cohorte A: el límite t del AUC no queda arriba de 0.5."
    )
    return {"puntual": puntual, "replicas": rep, "tabla": tabla, "lectura": lectura}


def cambio_importancia(
    final_b, d_b: modelos.Datos, X_a: pd.DataFrame, y_a, repeticiones: int = 10
) -> pd.DataFrame:  # noqa: N803
    """H2 con el modelo: la importancia por permutación del modelo B en la CV de B y en toda A.

    En B se mide en los folds de validación (`modelado.importancia_cv`); en A, con el estimador del
    modelo B congelado (toda A está fuera de su muestra), sin el calibrador, como en el `06`. Una variable que pierde o gana mucha importancia
    entre épocas es un cambio de la ciudad (o de la fuente) que el modelo no anticipó.
    """
    from sklearn.inspection import permutation_importance

    from cafes import modelado

    splits, _ = modelos.folds(d_b)
    en_b = modelado.importancia_cv(final_b, d_b, splits, repeticiones).set_index("variable")
    r = permutation_importance(
        final_b.estimador,
        X_a[d_b.vars_modelo],
        np.asarray(y_a, dtype=int),
        scoring="neg_log_loss",
        n_repeats=repeticiones,
        random_state=config.SEMILLA,
    )
    en_a = pd.Series(r.importances_mean, index=d_b.vars_modelo, name="importancia_a")
    out = en_b[["importancia"]].rename(columns={"importancia": "importancia_b"}).join(en_a)
    out["rango_b"] = out["importancia_b"].rank(ascending=False).astype(int)
    out["rango_a"] = out["importancia_a"].rank(ascending=False).astype(int)
    out["cambio"] = out["importancia_a"] - out["importancia_b"]
    return out.sort_values("importancia_b", ascending=False).rename_axis("variable").reset_index()
