"""Robustez del modelo con la cohorte completa (PLAN.md §12.5, exploratorio; corre en el `06`).

La cohorte A solo tiene cafeterías nuevas. Aquí se agregan las que ya existían en t0 (abiertas hasta
2019-11, muchas desde antes de 2010), con su antigüedad como variable, para ver cuánto cambia la
historia al mezclar negocios viejos y nuevos. Se entrena con las del entrenamiento (fuera de los
bloques de test y de la banda) y se mide en las de los bloques de test, **después de abrir el test**.
"""

import numpy as np
import pandas as pd

from cafes import cohortes, denue, enlace, matriz, particion, variables

VARIABLES_EDAD = ("antiguedad_meses", "alta_censurada")
EDICION_ETIQUETA = "2025_05"


def datos_cohorte_completa(
    ctx: matriz.Contexto, etiqueta: str = "y_id"
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """La cohorte completa con su etiqueta, su bloque, su papel en la partición y su X.

    Returns:
        La cohorte (con `etiqueta`, `bloque`, `es_test`, `en_banda` y `es_cohorte_a`) y su X (las
        columnas de `matriz.construir` más la antigüedad).

    Raises:
        RuntimeError: si el test no se ha abierto. La etiqueta se recalcula desde el DENUE, también
            la de los bloques de test, así que hacerlo antes sería abrir el test por otra puerta.
    """
    if len(particion.aperturas()) == 0:
        raise RuntimeError(
            "La cohorte completa solo se arma después de abrir el test (just evaluar-test)"
        )
    t20 = denue.leer_edicion(matriz.EDICION_T0_A, con_pii=True)
    cc = cohortes.cohorte_completa(t20)
    a = cc.merge(t20[["id", "raz_social"]], on="id", how="left")
    ids_t0 = set(t20["id"].dropna())
    del t20
    b = denue.leer_edicion(EDICION_ETIQUETA, con_pii=True)
    et, _ = enlace.etiquetar(a, b, ids_t0)
    del b
    cc[etiqueta] = et[etiqueta].to_numpy().astype(int)  # ETIQUETA_REAL (el ensayo la cambia)
    bloques = pd.read_csv(particion.RUTA_BLOQUES)
    cc["bloque"] = particion.asignar_bloques(cc["lat"], cc["lon"], bloques)
    es_test = cc["bloque"].isin(set(bloques.loc[bloques["es_test"], "bloque"])).to_numpy()
    lat, lon = cc["lat"].to_numpy(), cc["lon"].to_numpy()
    cc["es_test"] = es_test
    cc["en_banda"] = ~es_test & particion.cerca_de(
        lat, lon, lat[es_test], lon[es_test], particion.BANDA_M
    )
    ids_2015 = cohortes.ids_edicion(matriz.EDICION_ANTERIOR_A)
    cc["es_cohorte_a"] = ~cc["id"].isin(ids_2015) & cc["fecha_alta"].between(
        cohortes.ALTA_MIN, cohortes.ALTA_MAX
    )
    X = matriz.construir(cc, ctx)
    for v in VARIABLES_EDAD:
        X[v] = cc[v].to_numpy()
    return cc, X


def diccionario_con_edad() -> pd.DataFrame:
    """El diccionario de variables más las dos de antigüedad (para armar su preprocesamiento)."""
    extra = pd.DataFrame(
        {
            "variable": list(VARIABLES_EDAD),
            "descripcion": [
                "Meses entre la fecha de alta en el DENUE y 2019-12 (cota inferior si está censurada)",
                "1 si la fecha de alta es la censura de 2010-07 (ya existía en 2010)",
            ],
            "unidad": ["meses", "0/1"],
        }
    )
    return pd.concat([variables.diccionario(), extra], ignore_index=True)


def resumen_por_grupo(cc: pd.DataFrame, p: np.ndarray, etiqueta: str, auc) -> pd.DataFrame:
    """El AUC del modelo de la cohorte completa en los bloques de test: todas, nuevas y viejas.

    Args:
        cc: la cohorte completa, con `es_test` y `es_cohorte_a`.
        p: la probabilidad de sobrevivir de las cafeterías de test (en el orden de `cc[cc.es_test]`).
        etiqueta: la columna de la etiqueta.
        auc: una función `auc(y, p)`.
    """
    te = cc[cc["es_test"]].reset_index(drop=True)
    y = te[etiqueta].to_numpy()
    filas = []
    for nombre, m in (
        ("todas las de los bloques de test", np.ones(len(te), dtype=bool)),
        ("solo las nuevas (la cohorte A)", te["es_cohorte_a"].to_numpy()),
        ("solo las que ya existían", ~te["es_cohorte_a"].to_numpy()),
    ):
        filas.append(
            {
                "grupo": nombre,
                "n": int(m.sum()),
                "cierre": float(1 - y[m].mean()),
                "auc": float(auc(y[m], p[m])) if len(np.unique(y[m])) == 2 else np.nan,
            }
        )
    return pd.DataFrame(filas)
