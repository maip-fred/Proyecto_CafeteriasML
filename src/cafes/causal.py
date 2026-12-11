"""Extra causal [Nv3]: ¿una cadena cercana causa más o menos supervivencia? (PLAN.md §14).

Es el `dml()` del capítulo 9 de las notas (Double ML con *score* tipo IV, modelo parcialmente
lineal), con tres cambios que pide el plan:

- **Folds por bloque espacial** en el *cross-fitting* (`GroupKFold`), en lugar de `KFold`: dos
  cafeterías vecinas no pueden quedar una en el ajuste y otra en la predicción.
- **Error estándar agrupado por bloque** en lugar del HC0 de `iv()`:
  se = √(Σ_b (Σ_{i∈b} z_i·e_i)²) / |Σ_i z_i·d_i|.
- **E[D|X] con un clasificador** (`predict_proba`), porque D es binaria, y **recorte por traslape**:
  se quitan las cafeterías con E[D|X] fuera de [0.05, 0.95] y se dice cuántas.

El planteamiento: D = `cadena_250` (una cadena a 250 m o menos), Y = sobrevivió, X = controles
**previos al tratamiento** (Censo, movilidad, demanda, alcaldía e historia de la zona). La
competencia independiente puede ser consecuencia de la cadena, así que solo entra como
sensibilidad. Es un resultado "bajo selección en observables".
"""

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, LGBMRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import GroupKFold, cross_val_predict

from cafes import config, variables

RECORTE = (0.05, 0.95)
"""El traslape: se quitan las cafeterías con E[D|X] fuera de este intervalo (§14)."""

RECORTE_AMPLIO = (0.01, 0.99)
"""Sensibilidad del recorte, fijada en la etapa de diseño (sin la etiqueta): en el entrenamiento, el
recorte principal quita cerca de 70% de las cafeterías, casi todas lejos de cualquier cadena."""

FOLDS = 5
"""Folds del *cross-fitting*, por bloque espacial."""

PREFIJOS_CONTROLES = (
    "oficinas",
    "educ",
    "univ",
    "salud",
    "gimnasios",
    "comercio",
    "restaurantes",
    "hoteles",
)
"""Las familias de demanda (todos sus anillos)."""

CONTROLES_FIJOS = (
    "oficinas_pd_500",
    "pob_diurna_500",
    "pob_500",
    "p18a24_500",
    "escolaridad_500",
    "internet_500",
    "auto_500",
    "dist_metro",
    "dist_mb",
    "n_est_800",
    "afluencia_metro",
    "delta_estab_500",
    "cierre_hist_500",
)
"""Censo, movilidad e historia de la zona: todas previas al tratamiento."""

COMPETENCIA = ("comp_indep_a1", "comp_indep_a2", "comp_indep_a3", "dist_indep", "semifijos_500")
"""La competencia independiente: puede ser consecuencia de la cadena (solo en la sensibilidad)."""

RADIO = 250
"""El radio del tratamiento principal, en metros (`cadena_250`)."""

PLACEBO = (1000, 2000)
"""El placebo: una cadena a entre 1 y 2 km, entre las que no tienen ninguna a 1 km o menos."""


def controles(X: pd.DataFrame, con_competencia: bool = False) -> pd.DataFrame:  # noqa: N803
    """La matriz de controles: demanda, Censo, movilidad, historia y la alcaldía (indicadoras).

    Nunca entran las variables de cadenas (son el tratamiento) ni las del registro de la propia
    cafetería. Con `con_competencia`, se agrega la competencia independiente (sensibilidad).
    """
    dic = set(variables.diccionario()["variable"])
    cols = [
        c
        for c in X.columns
        if c in dic and (c in CONTROLES_FIJOS or c.split("_a")[0] in PREFIJOS_CONTROLES)
    ]
    cols = [c for c in cols if c not in ("cierre_hist_500",) or X[c].notna().any()]
    if con_competencia:
        cols += [c for c in COMPETENCIA if c in X.columns]
    out = X[cols].astype(float)
    if "alcaldia" in X.columns:
        out = out.join(pd.get_dummies(X["alcaldia"], prefix="alc", dtype=float))
    return out


def tratamiento(dist_cadena, radio: float = RADIO) -> np.ndarray:
    """D = 1 si hay una cadena a `radio` metros o menos."""
    return (np.asarray(dist_cadena, dtype=float) <= radio).astype(int)


def placebo(dist_cadena) -> tuple[np.ndarray, np.ndarray]:
    """El placebo del §14: la muestra sin cadena a 1 km y su D (una cadena a 1–2 km).

    Returns:
        La máscara de la muestra y D dentro de ella.
    """
    dist = np.asarray(dist_cadena, dtype=float)
    muestra = dist > PLACEBO[0]
    return muestra, (dist[muestra] <= PLACEBO[1]).astype(int)


def modelos_ml(tipo: str = "lightgbm", n_jobs: int = 8):
    """El regresor (para E[Y|X] y g(X)) y el clasificador (para E[D|X]) del *cross-fitting*."""
    if tipo == "lightgbm":
        comun = {
            "n_estimators": 300,
            "learning_rate": 0.03,
            "num_leaves": 15,
            "min_child_samples": 30,
            "subsample": 0.8,
            "subsample_freq": 1,
            "colsample_bytree": 0.8,
            "random_state": config.SEMILLA,
            "n_jobs": n_jobs,
            "verbose": -1,
        }
        return LGBMRegressor(**comun), LGBMClassifier(**comun)
    if tipo == "rf":
        comun = {
            "n_estimators": 500,
            "min_samples_leaf": 10,
            "max_features": 0.3,
            "random_state": config.SEMILLA,
            "n_jobs": n_jobs,
        }
        return RandomForestRegressor(**comun), RandomForestClassifier(**comun)
    raise ValueError(f"Tipo desconocido: {tipo}")


def iv_agrupado(y, d, z, grupo) -> tuple[float, float]:
    """El `iv()` del capítulo 9 con el error estándar agrupado por bloque (§14).

    θ = Σ z·y / Σ z·d (con las variables centradas, como en las notas); el residuo usa la D real.
    """
    y, d, z = (np.asarray(v, dtype=float) - np.mean(v) for v in (y, d, z))
    theta = (z @ y) / (z @ d)
    e = y - theta * d
    por_bloque = pd.Series(z * e).groupby(np.asarray(grupo)).sum().to_numpy()
    se = np.sqrt(np.sum(por_bloque**2)) / abs(z @ d)
    return float(theta), float(se)


def dml_plr(
    y,
    d,
    X: pd.DataFrame,  # noqa: N803
    bloque,
    tipo: str = "lightgbm",
    recorte: tuple[float, float] = RECORTE,
    folds: int = FOLDS,
    n_jobs: int = 8,
) -> dict:
    """Double ML, modelo parcialmente lineal, con el *score* tipo IV del capítulo 9 (§14).

    1. E[D|X] fuera de fold con el clasificador, y el instrumento z = D − E[D|X].
    2. Estimación inicial con residuos: θ₀ = iv(Y − E[Y|X], D − E[D|X], z).
    3. g(X) = E[Y − θ₀·D | X] fuera de fold, y θ = iv(Y − g(X), D, z) con la D real.

    El recorte por traslape se aplica al final: θ y su error estándar se calculan solo con las
    cafeterías con E[D|X] dentro de `recorte`.

    Returns:
        `theta`, `se` (agrupado por bloque), `ic_inf` y `ic_sup` (al 95%, normal), `n`,
        `recortadas` (fracción), `tratadas` (fracción de D = 1 tras el recorte) y `e_d` (las
        E[D|X] fuera de fold de todas, para la figura de traslape).
    """
    y = np.asarray(y, dtype=float)
    d = np.asarray(d, dtype=int)
    bloque = np.asarray(bloque)
    splits = list(GroupKFold(n_splits=folds).split(X, y, bloque))
    reg, clf = modelos_ml(tipo, n_jobs)
    Xf = X if tipo == "lightgbm" else X.fillna(X.median(numeric_only=True))

    def fuera_de_fold(modelo, objetivo, metodo="predict"):
        p = cross_val_predict(modelo, Xf, objetivo, cv=splits, method=metodo)
        return p[:, 1] if metodo == "predict_proba" else p

    e_d = fuera_de_fold(clf, d, "predict_proba")
    e_y = fuera_de_fold(reg, y)
    z = d - e_d
    # Un bosque suma en paralelo y θ₀ cambia en el decimal 17 entre corridas. Sin redondear, eso
    # bastaba para que un árbol resolviera distinto un empate entre cortes y θ se moviera 0.0001.
    theta0 = round(iv_agrupado(y - e_y, d - e_d, z, bloque)[0], 12)
    g = fuera_de_fold(reg, y - theta0 * d)
    dentro = (e_d >= recorte[0]) & (e_d <= recorte[1])
    theta, se = iv_agrupado((y - g)[dentro], d[dentro], z[dentro], bloque[dentro])
    return {
        "theta": theta,
        "se": se,
        "ic_inf": theta - 1.96 * se,
        "ic_sup": theta + 1.96 * se,
        "theta_inicial": float(theta0),
        "n": int(dentro.sum()),
        "recortadas": float(1 - dentro.mean()),
        "tratadas": float(d[dentro].mean()),
        "e_d": e_d,
    }


def fila(nombre: str, r: dict) -> dict:
    """Una fila de las tablas `dml_*.csv` (sin las E[D|X])."""
    return {"analisis": nombre, **{k: v for k, v in r.items() if k != "e_d"}}
