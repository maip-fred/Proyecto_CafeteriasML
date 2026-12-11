"""Selección de variables (PLAN.md §10.4). Este módulo tiene el primer paso, que no usa la etiqueta.

**Paso 1: variables casi repetidas.** Si dos variables tienen |r| > 0.9, se queda una sola.

- **Qué r.** El de Spearman (por rangos). No cambia con log(1 + x), así que mide lo mismo para la
  logística (que ve los conteos en logaritmo) y para los árboles (que los ven tal cual). Tampoco lo
  dominan los atípicos: con el de Pearson sin transformar, los mercados (donde el INEGI pone a
  todos los negocios en un mismo punto) hacen parecer repetidas a la competencia y al comercio a
  250 m. `04_variables` §10 muestra las tres medidas.
- **Cuál se queda.** La que usa una hipótesis o un baseline (`PROTEGIDAS`); si las dos o ninguna, la
  que va primero en el diccionario de datos. Las parejas se resuelven de la más correlacionada a la
  menos, y una pareja cuya variable ya salió no cuenta.
- La X guardada conserva todas las variables del diccionario (54): este paso solo decide cuáles entran al modelo. Los
  baselines y el EDA pueden seguir usando las que salen (por ejemplo, B2a suma los tres anillos de
  cadenas).

**Pasos 2 y 3** (`ruta_l1`, `permutacion_rf`), con la etiqueta y los folds espaciales del
entrenamiento, y la **tabla final** (`tabla_final`), con la regla escrita en su docstring. Solo
corren con la etiqueta congelada (`etiqueta.congelada()`); las pruebas usan etiquetas de juguete.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.pipeline import make_pipeline

from cafes import config, graficas, pipeline

UMBRAL_R = 0.9

PROTEGIDAS = {
    "cadena_250": "H1",
    "dist_cadena": "H1",
    "oficinas_pd_500": "H2",
    "tiene_tel": "H3",
    "tiene_correo": "H3",
    "tiene_web": "H3",
    "cierre_hist_500": "H4",
    "pob_diurna_500": "B1 y H6",
    "pob_500": "B2a",
    "escolaridad_500": "B2a",
}
"""Variable → la hipótesis (`bitacora/hipotesis.md`) o el baseline (PLAN.md §11.2) que la usa."""


def pares_correlacionados(
    X: pd.DataFrame,  # noqa: N803 (X es la notación del curso)
    umbral: float = UMBRAL_R,
    metodo: str = "spearman",
) -> pd.DataFrame:
    """Los pares de variables numéricas con |r| > `umbral`, del más correlacionado al menos.

    Returns:
        Columnas `a`, `b` (en el orden de las columnas de X) y `r`.
    """
    c = X.select_dtypes("number").corr(method=metodo)
    i, j = np.triu_indices_from(c, 1)
    p = pd.DataFrame({"a": c.index[i], "b": c.columns[j], "r": c.to_numpy()[i, j]})
    p = p[p["r"].abs() > umbral]
    return p.sort_values("r", key=np.abs, ascending=False, kind="stable").reset_index(drop=True)


def _se_queda(a: str, b: str, orden: list[str], protegidas: dict[str, str]) -> tuple[str, str]:
    """De un par, (la que se queda, por qué)."""
    pa, pb = a in protegidas, b in protegidas
    if pa != pb:
        g = a if pa else b
        return g, f"la usa {protegidas[g]}"
    g = a if orden.index(a) < orden.index(b) else b
    return g, "va primero en el diccionario" + (" (las dos están protegidas)" if pa else "")


def quitar_correlacionadas(
    X: pd.DataFrame,  # noqa: N803
    orden: list[str],
    protegidas: dict[str, str] = PROTEGIDAS,
    umbral: float = UMBRAL_R,
) -> tuple[list[str], pd.DataFrame]:
    """Aplica el paso 1: de cada par con |r| > `umbral`, deja una variable.

    Args:
        X: la matriz (las columnas no numéricas pasan sin tocarse).
        orden: las variables en el orden del diccionario (desempata).
        protegidas: variable → quién la usa.
        umbral: el |r| de Spearman a partir del cual se quita una.

    Returns:
        La lista de variables que quedan, en el orden de `orden`, y una tabla con una fila por par:
        `a`, `b`, `r`, `se_queda`, `sale` (vacío si el par ya estaba resuelto) y `motivo`.
    """
    fuera: set[str] = set()
    filas = []
    for _, p in pares_correlacionados(X, umbral).iterrows():
        a, b = p["a"], p["b"]
        if a in fuera or b in fuera:
            filas.append({**p, "se_queda": "", "sale": "", "motivo": "una de las dos ya salió"})
            continue
        g, motivo = _se_queda(a, b, orden, protegidas)
        s = b if g == a else a
        fuera.add(s)
        filas.append({**p, "se_queda": g, "sale": s, "motivo": motivo})
    tabla = pd.DataFrame(filas, columns=["a", "b", "r", "se_queda", "sale", "motivo"])
    return [v for v in orden if v not in fuera], tabla


# --- Pasos 2 y 3 (usan la etiqueta: solo corren con la etiqueta congelada) -----------------

CS_L1 = 20
"""Valores de C de la ruta L1 (§10.4), los mismos 20 de M1."""

ARBOLES_RF = 500
PARAMS_RF = {"max_features": "sqrt", "min_samples_leaf": 10}
"""El RF preliminar de la permutación: los valores del centro de la rejilla de M3 (§11.3)."""

REPETICIONES_PERMUTACION = 10


def _variable_de_columna(columna: str, vars_modelo: list[str]) -> str:
    """La variable original de una columna del `Pipeline` (`conteo__x`, `categorica__alcaldia_015`)."""
    nombre = columna.split("__", 1)[1].removeprefix("missingindicator_")
    for v in sorted(vars_modelo, key=len, reverse=True):
        if nombre == v or nombre.startswith(f"{v}_"):
            return v
    raise ValueError(f"No sé de qué variable es la columna {columna}")


def ruta_l1(X, y, vars_modelo: list[str], cv, cs: int = CS_L1, n_jobs: int = 8):  # noqa: N803
    """Paso 2: la ruta L1 de una logística, con C elegido por log-loss en la CV espacial.

    Args:
        X: el entrenamiento.
        y: su etiqueta (1 = sobrevivió).
        vars_modelo: las variables que quedan del paso 1.
        cv: los folds espaciales (`modelos.folds`).
        cs: cuántos valores de C (en escala logarítmica, los de scikit-learn).
        n_jobs: procesos en paralelo.

    Returns:
        `ruta`: el coeficiente de cada columna para cada C (para la figura de coeficientes contra la
        penalización) y `por_variable`: por variable, si su coeficiente queda distinto de cero en el
        C elegido, y el mayor |coeficiente| entre sus columnas.
    """
    pre = pipeline.preprocesador(vars_modelo, "lineal")
    lrcv = LogisticRegressionCV(
        Cs=cs,
        l1_ratios=(1,),
        solver="saga",
        scoring="neg_log_loss",
        max_iter=5000,
        cv=cv,
        n_jobs=n_jobs,
        random_state=config.SEMILLA,
        use_legacy_attributes=False,
    )
    modelo = make_pipeline(pre, lrcv).fit(X, y)
    Z = modelo[0].transform(X)
    filas = []
    for c in lrcv.Cs_:
        lr = LogisticRegression(
            C=c, l1_ratio=1, solver="saga", max_iter=5000, random_state=config.SEMILLA
        )
        lr.fit(Z, y)
        filas.append(pd.Series(lr.coef_[0], index=Z.columns, name=c))
    ruta = pd.DataFrame(filas).rename_axis("C")
    coef = pd.Series(lrcv.coef_[0], index=Z.columns)
    var = coef.index.map(lambda c: _variable_de_columna(c, vars_modelo))
    por_variable = coef.abs().groupby(var).max().rename("coef_max_abs").to_frame()
    por_variable["l1_la_conserva"] = por_variable["coef_max_abs"] > 0
    return {"ruta": ruta, "C_elegido": float(lrcv.C_), "por_variable": por_variable}


def permutacion_rf(X, y, vars_modelo: list[str], cv, n_jobs: int = 8, arboles: int = ARBOLES_RF):  # noqa: N803
    """Paso 3: importancia por permutación de un RF preliminar, **en los folds de validación**.

    En cada fold, el RF se entrena con el entrenamiento del fold y se mide cuánto empeora el
    log-loss de su validación al barajar cada variable (10 repeticiones). Nunca toca el test.

    Returns:
        Por variable: la importancia media entre folds (aumento del log-loss), su error estándar
        entre folds y en cuántos folds fue positiva.
    """
    por_fold = []
    for k, (tr, va) in enumerate(cv):
        rf = make_pipeline(
            pipeline.preprocesador(vars_modelo, "arboles"),
            RandomForestClassifier(
                n_estimators=arboles, random_state=config.SEMILLA, n_jobs=n_jobs, **PARAMS_RF
            ),
        ).fit(X.iloc[tr][vars_modelo], y[tr])
        r = permutation_importance(
            rf,
            X.iloc[va][vars_modelo],
            y[va],
            scoring="neg_log_loss",
            n_repeats=REPETICIONES_PERMUTACION,
            random_state=config.SEMILLA + k,
        )
        por_fold.append(pd.Series(r.importances_mean, index=vars_modelo, name=k))
    m = pd.DataFrame(por_fold)
    return pd.DataFrame(
        {
            "importancia": m.mean(),
            "importancia_ee": m.std(ddof=1) / np.sqrt(len(m)),
            "folds_positiva": (m > 0).sum(),
        }
    )


def tabla_final(
    vars_paso1: list[str],
    l1: pd.DataFrame,
    perm: pd.DataFrame,
    salidas_paso1: pd.DataFrame,
    protegidas: dict[str, str] = PROTEGIDAS,
) -> pd.DataFrame:
    """La tabla final de la §10.4: variable, entra o no y por qué.

    **Regla (fijada antes de correrla con la etiqueta):** una variable del paso 1 sale solo si las
    dos señales coinciden en que no aporta: la L1 la deja en cero **y** su importancia por
    permutación media es ≤ 0. Las que usa una hipótesis o un baseline se quedan siempre. Así no
    se tira una variable que sirve de forma no lineal (la ve el RF) ni una que la logística
    necesita (la ve la L1). Las que salieron en el paso 1 se anotan con su par.
    """
    filas = []
    for v in vars_paso1:
        conserva = bool(l1.loc[v, "l1_la_conserva"]) if v in l1.index else True
        imp = float(perm.loc[v, "importancia"]) if v in perm.index else np.nan
        if v in protegidas:
            entra, motivo = True, f"la usa {protegidas[v]}"
        elif not conserva and not imp > 0:
            entra, motivo = False, "la L1 la deja en cero y su permutación no mejora el log-loss"
        else:
            partes = [
                p
                for p, ok in (
                    ("la L1 la conserva", conserva),
                    ("su permutación mejora el log-loss", imp > 0),
                )
                if ok
            ]
            entra, motivo = True, " y ".join(partes)
        filas.append(
            {
                "variable": v,
                "entra": entra,
                "motivo": motivo,
                "l1_la_conserva": conserva,
                "importancia": imp,
            }
        )
    for _, r in salidas_paso1[salidas_paso1["sale"].fillna("") != ""].iterrows():
        filas.append(
            {
                "variable": r["sale"],
                "entra": False,
                "motivo": f"paso 1: |r| = {abs(r['r']):.3f} con {r['se_queda']}",
                "l1_la_conserva": np.nan,
                "importancia": np.nan,
            }
        )
    return pd.DataFrame(filas)


def pasos_2_y_3(d, vars_paso1: list[str], salidas_paso1: pd.DataFrame, n_jobs: int = 8) -> dict:
    """Los pasos 2 y 3 de la selección y la tabla final (D23) en el entrenamiento `d`.

    Lo usan el notebook `04` §14 (con todo el entrenamiento) y la CV anidada (dentro de cada fold
    externo, para que la selección de variables tampoco vea ese fold).

    Args:
        d: un `modelos.Datos` (X, etiqueta, coordenadas y bloques).
        vars_paso1: las variables que dejó el paso 1 (sin la etiqueta).
        salidas_paso1: la tabla del paso 1 (`quitar_correlacionadas`).
        n_jobs: procesos en paralelo.

    Returns:
        `tabla` (la de `tabla_final`), `vars` (las que entran), `l1` y `perm`.
    """
    from cafes import modelos  # aquí, porque `modelos` no depende de este módulo

    cv, _ = modelos.folds(d)
    l1 = ruta_l1(d.X, d.y, vars_paso1, cv, n_jobs=n_jobs)
    perm = permutacion_rf(d.X, d.y, vars_paso1, cv, n_jobs=n_jobs)
    tabla = tabla_final(vars_paso1, l1["por_variable"], perm, salidas_paso1)
    return {
        "tabla": tabla,
        "vars": tabla.loc[tabla["entra"], "variable"].tolist(),
        "l1": l1,
        "perm": perm,
    }


def figura_ruta_l1(res: dict, top: int = 12) -> plt.Figure:
    """Coeficientes contra la penalización (§10.4): las `top` columnas de mayor |coeficiente| en el C elegido.

    El eje x es C (más a la derecha, menos penalización); la línea vertical, el C que eligió la CV.
    """
    ruta, c = res["ruta"], res["C_elegido"]
    fila = ruta.loc[min(ruta.index, key=lambda x: abs(x - c))]
    cols = fila.abs().sort_values(ascending=False).index[:top]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for col in ruta.columns:
        ax.plot(
            ruta.index,
            ruta[col],
            color=graficas.REJILLA if col not in cols else graficas.SERIE,
            lw=1 if col not in cols else 1.6,
        )
    # los nombres, separados de abajo hacia arriba para que no se encimen
    bajo, alto = ax.get_ylim()
    minimo, anterior = (alto - bajo) * 0.035, -np.inf
    for col in sorted(cols, key=lambda c: ruta[c].iloc[-1]):
        y_fin = ruta[col].iloc[-1]
        y_texto = max(y_fin, anterior + minimo)
        anterior = y_texto
        ax.annotate(
            col.split("__", 1)[1],
            (ruta.index[-1], y_fin),
            xytext=(ruta.index[-1] * 2.2, y_texto),
            fontsize=7,
            color=graficas.TEXTO_2,
            va="center",
            arrowprops={"arrowstyle": "-", "color": graficas.REJILLA, "lw": 0.6, "shrinkB": 0},
            annotation_clip=False,
        )
    ax.axvline(c, color=graficas.TEXTO, lw=1, ls="--")
    ax.set_xscale("log")
    ax.set_xlabel("C (inverso de la penalización L1)")
    ax.set_ylabel("coeficiente (variables estandarizadas)")
    return fig
