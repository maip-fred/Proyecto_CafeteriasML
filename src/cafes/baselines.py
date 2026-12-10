"""Baselines de la Fase 4 (PLAN.md §11.2): B0, B1, B2a y B2b, con la misma interfaz que los modelos.

Cada baseline es un estimador de scikit-learn (`fit` / `predict_proba`), así que pasa por la misma
validación cruzada espacial que M1–M4 y se compara en log-loss:

- **B0:** la tasa de supervivencia del entrenamiento del fold (`DummyClassifier`).
- **B1:** la regla simple del inversionista, `pob_diurna_500`. Una logística de una sola variable,
  ajustada en cada fold, con el mismo preprocesamiento que esa variable tiene en M1 (log(1 + x) y
  estandarización). El logaritmo no cambia el orden, así que el AUC es el del score tal cual; solo
  hace que la comparación en log-loss sea justa.
- **B1b [Nv2]:** lo mismo con `afluencia_metro`, la afluencia de la estación de Metro más
  cercana. Es descriptivo: los criterios del preregistro comparan contra B1, B2a y B2b.
- **B2a:** el score AHP del paper: las cinco variables base estandarizadas **dentro de cada fold**,
  con los pesos recalculados de su Tabla I y los signos de la p. 170 (`PESOS_AHP`), y una logística
  sobre el score.
- **B2b:** "aquí hay una cadena". `score_cadena()` entrena un LightGBM de hiperparámetros fijos
  (`PARAMS_B2B`) para distinguir cadenas de independientes entre **todas** las cafeterías fijas de
  t0, solo con variables de ubicación, y da a cada cafetería de la cohorte su probabilidad fuera
  de fold. El estimador `b2b()` es una logística sobre esa columna. La etiqueta de ese LightGBM es
  "cadena o no" en t0, que es una variable de t0, no la supervivencia: no hay fuga.
"""

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from cafes import config, matriz, pipeline, variables

PESOS_AHP = {"poi": 41.9, "densidad": 26.3, "socioeconomico": 16.0, "cadenas": 9.7, "indep": 6.2}
"""Pesos (%) del vector propio de la Tabla I del paper, recalculado (propuesta v2, §3)."""

SIGNOS_AHP = {"poi": 1, "densidad": 1, "socioeconomico": -1, "cadenas": -1, "indep": -1}
"""p. 170: el precio entra inverso (aquí, −escolaridad) y la competencia como penalización."""

ANILLOS_1KM = ("_a1", "_a2", "_a3")

PARAMS_B2B = {
    "n_estimators": 300,
    "learning_rate": 0.05,
    "num_leaves": 31,
    "min_child_samples": 20,
    "subsample": 0.8,
    "subsample_freq": 1,
    "colsample_bytree": 0.8,
    "deterministic": True,
    "force_row_wise": True,
    "n_jobs": 4,
    "random_state": config.SEMILLA,
    "verbose": -1,
}
"""Hiperparámetros fijos del LightGBM de B2b (§11.2), fijados antes de verlo correr."""

EXCLUIDAS_B2B = (
    *matriz.PROPIAS,
    "dist_cadena",
    "cadena_250",
    "cadenas_a1",
    "cadenas_a2",
    "cadenas_a3",
)
"""B2b solo usa variables de ubicación: ni las del establecimiento ni las de cadenas (§11.2)."""


def _suma_1km(X: pd.DataFrame, prefijo: str) -> pd.Series:  # noqa: N803
    """La suma de los tres anillos (0 a 1,000 m) de una variable."""
    return sum(X[f"{prefijo}{a}"] for a in ANILLOS_1KM)


def variables_ahp(X: pd.DataFrame) -> pd.DataFrame:  # noqa: N803
    """Las cinco variables base del score AHP (§11.2), sin estandarizar.

    POI es la suma, a 1 km o menos, de todas las familias de demanda (`variables.FAMILIAS`).
    """
    poi = sum(_suma_1km(X, f"{fam}") for fam in variables.FAMILIAS)
    return pd.DataFrame(
        {
            "poi": poi,
            "densidad": X["pob_500"],
            "socioeconomico": X["escolaridad_500"],
            "cadenas": _suma_1km(X, "cadenas"),
            "indep": _suma_1km(X, "comp_indep"),
        },
        index=X.index,
    )


class ScoreAHP(TransformerMixin, BaseEstimator):
    """El score AHP: z-scores con la media y la desviación del entrenamiento, por pesos y signos.

    Los vacíos (escolaridad sin AGEB) se llenan con la mediana del entrenamiento.
    """

    def fit(self, X, y=None):  # noqa: N803 (firma de scikit-learn)
        """Aprende la mediana, la media y la desviación de cada variable base en el entrenamiento."""
        v = variables_ahp(X)
        self.mediana_ = v.median()
        v = v.fillna(self.mediana_)
        self.media_, self.desv_ = v.mean(), v.std(ddof=0).replace(0, 1.0)
        return self

    def transform(self, X):  # noqa: N803
        """Una columna: Σ peso · signo · z."""
        z = (variables_ahp(X).fillna(self.mediana_) - self.media_) / self.desv_
        s = sum(PESOS_AHP[k] / 100 * SIGNOS_AHP[k] * z[k] for k in PESOS_AHP)
        return s.to_numpy().reshape(-1, 1)

    def get_feature_names_out(self, input_features=None):
        """El nombre de la única columna de salida."""
        return np.array(["score_ahp"], dtype=object)


def _logistica() -> LogisticRegression:
    """La logística sin penalización que convierte un score en probabilidad."""
    return LogisticRegression(C=np.inf, max_iter=1000)


def b0() -> DummyClassifier:
    """B0: la tasa de supervivencia del entrenamiento del fold."""
    return DummyClassifier(strategy="prior")


def b1():
    """B1: logística sobre `pob_diurna_500`, con su preprocesamiento de M1."""
    return make_pipeline(pipeline.preprocesador(["pob_diurna_500"], "lineal"), _logistica())


def b1b():
    """B1b [Nv2]: logística sobre `afluencia_metro`, con su preprocesamiento de M1."""
    return make_pipeline(pipeline.preprocesador(["afluencia_metro"], "lineal"), _logistica())


def b2a():
    """B2a: logística sobre el score AHP del paper."""
    return make_pipeline(ScoreAHP(), _logistica())


def b2b():
    """B2b: logística sobre la columna `score_b2b` (de `score_cadena`), estandarizada en el fold."""
    sel = ColumnTransformer([("score", StandardScaler(), ["score_b2b"])])
    return make_pipeline(sel, _logistica())


BASELINES = {"B0": b0, "B1": b1, "B1b": b1b, "B2a": b2a, "B2b": b2b}
"""Clave → función que crea el estimador."""


def vars_b2b(columnas: list[str]) -> list[str]:
    """Las variables de ubicación del LightGBM de B2b, de entre `columnas`."""
    return [c for c in columnas if c not in EXCLUIDAS_B2B and c not in ("id", "bloque")]


def entrenar_cadena(cafes: pd.DataFrame, es_cadena, bloque_cafes, bloques: set):
    """El LightGBM de B2b, entrenado con las cafeterías fijas de t0 que caen en `bloques`.

    Args:
        cafes: X de ubicación de todas las cafeterías fijas de t0 (cadenas e independientes).
        es_cadena: 1 si la cafetería es de cadena.
        bloque_cafes: el bloque espacial de cada fila de `cafes`.
        bloques: los bloques con los que se entrena (nunca los de test).
    """
    cols = vars_b2b(list(cafes.columns))
    m = np.isin(np.asarray(bloque_cafes), list(bloques))
    modelo = make_pipeline(pipeline.preprocesador(cols, "arboles"), LGBMClassifier(**PARAMS_B2B))
    return modelo.fit(cafes.loc[m, cols], np.asarray(es_cadena)[m])


def score_cadena_oof(
    cafes: pd.DataFrame,
    es_cadena,
    bloque_cafes,
    cohorte: pd.DataFrame,
    bloques_por_fold: list[set],
    bloques_entrenamiento: set,
) -> np.ndarray:
    """La probabilidad de "aquí hay una cadena" de cada cafetería de la cohorte, fuera de fold.

    La de un fold sale de un LightGBM entrenado con los bloques de entrenamiento de los **otros**
    folds, así que ninguna cafetería se califica con un modelo que vio su zona. Para el test, el
    modelo se entrena con todos los bloques de entrenamiento (`entrenar_cadena`).

    Args:
        cafes: X de ubicación de todas las cafeterías fijas de t0.
        es_cadena: 1 si la cafetería es de cadena.
        bloque_cafes: el bloque espacial de cada fila de `cafes`.
        cohorte: X de la cohorte, con su `bloque`.
        bloques_por_fold: los bloques de validación de cada fold de la CV.
        bloques_entrenamiento: todos los bloques de entrenamiento (sin los de test).
    """
    cols = vars_b2b(list(cafes.columns))
    oof = np.full(len(cohorte), np.nan)
    for val in bloques_por_fold:
        modelo = entrenar_cadena(cafes, es_cadena, bloque_cafes, bloques_entrenamiento - val)
        filas = np.isin(cohorte["bloque"].to_numpy(), list(val))
        oof[filas] = modelo.predict_proba(cohorte.loc[filas, cols])[:, 1]
    return oof
