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
