"""Preprocesamiento dentro del `Pipeline` (PLAN.md §10.1 y §10.5): todo se ajusta en el entrenamiento.

`preprocesador(variables, modelo)` arma un `ColumnTransformer`. El tipo de cada variable sale de su
unidad en el diccionario de datos (`tipos()`), así que no hay una segunda lista que mantener:

| Tipo | Unidad en el diccionario | Lineal (M1) | Árboles (M2–M4) |
|---|---|---|---|
| conteo | conteo, personas | mediana, winsorizar p1–p99, log(1 + x), estandarizar | mediana |
| continua | metros, %, años, proporción, ordinal, log por año | mediana, winsorizar, estandarizar | mediana |
| binaria | 0/1 | moda, estandarizar | moda |
| categórica | categoría | one-hot | one-hot |

En cada rama se imputa primero, así que el winsorizador aprende sus percentiles con los vacíos ya
imputados. Además, una rama de indicadores de faltante (`MissingIndicator`) para las variables numéricas que
tuvieron vacíos en el entrenamiento. Va aparte para que el winsorizador y el logaritmo no la toquen.

**Por qué dentro del `Pipeline`:** la mediana, los percentiles y la media del escalador se aprenden
en el entrenamiento de cada fold y se aplican tal cual a la validación (y, al final, al test). Si
se calcularan con todos los datos, la validación filtraría información al entrenamiento.

Las binarias no se winsorizan: si una tiene menos de 1% de unos, su p99 es 0 y el recorte la
borraría. Las variables de los árboles no se recortan ni se transforman (§10.1): un árbol solo usa
el orden.
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, OneToOneFeatureMixin, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import MissingIndicator, SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from sklearn.utils.validation import check_is_fitted, validate_data

from cafes import variables

PERCENTILES = (1.0, 99.0)
"""Los límites del winsorizador (§10.1)."""

UNIDAD_A_TIPO = {
    "conteo": "conteo",
    "personas": "conteo",
    "personas/día": "conteo",  # afluencia_metro: sesgada como un conteo, entra con log(1 + x)
    "0/1": "binaria",
    "categoría": "categorica",
}
"""Unidad del diccionario → tipo; las demás unidades son `continua`."""

MODELOS = ("lineal", "arboles")


class Winsorizador(OneToOneFeatureMixin, TransformerMixin, BaseEstimator):
    """Recorta cada columna a sus percentiles del entrenamiento (por defecto, p1 y p99).

    Attributes:
        bajo_, alto_: los límites aprendidos en `fit`, uno por columna.
    """

    def __init__(self, percentiles: tuple[float, float] = PERCENTILES):
        """Guarda los percentiles (bajo, alto), entre 0 y 100."""
        self.percentiles = percentiles

    def fit(self, X, y=None):  # noqa: N803 (firma de scikit-learn)
        """Aprende los límites con los datos de entrenamiento (sin contar los vacíos)."""
        a = validate_data(self, X, dtype=float, ensure_all_finite="allow-nan")
        self.bajo_ = np.nanpercentile(a, self.percentiles[0], axis=0)
        self.alto_ = np.nanpercentile(a, self.percentiles[1], axis=0)
        return self

    def transform(self, X):  # noqa: N803
        """Recorta con los límites del entrenamiento; los vacíos siguen vacíos."""
        check_is_fitted(self)
        a = validate_data(self, X, dtype=float, ensure_all_finite="allow-nan", reset=False)
        return np.clip(a, self.bajo_, self.alto_)


def tipos(vars_modelo: list[str], dic: pd.DataFrame | None = None) -> dict[str, list[str]]:
    """Reparte las variables en conteo, continua, binaria y categorica según su unidad.

    Args:
        vars_modelo: las variables que entran al modelo (por ejemplo, las que deja
            `seleccion.quitar_correlacionadas`).
        dic: el diccionario de datos; por defecto, `variables.diccionario()`.

    Returns:
        Tipo → variables, en el orden de `vars_modelo`.
    """
    dic = variables.diccionario() if dic is None else dic
    unidad = dic.set_index("variable")["unidad"]
    faltan = [v for v in vars_modelo if v not in unidad.index]
    if faltan:
        raise ValueError(f"Variables fuera del diccionario: {faltan}")
    out = {t: [] for t in ("conteo", "continua", "binaria", "categorica")}
    for v in vars_modelo:
        out[UNIDAD_A_TIPO.get(unidad[v], "continua")].append(v)
    return out


def preprocesador(vars_modelo: list[str], modelo: str, dic: pd.DataFrame | None = None):
    """El `ColumnTransformer` de la tabla del módulo, para `modelo` = "lineal" o "arboles".

    Devuelve un DataFrame de pandas (`set_output`), con nombres como `conteo__comp_indep_a1` o
    `categorica__alcaldia_015`, para poder leer los coeficientes y las importancias.
    """
    if modelo not in MODELOS:
        raise ValueError(f"modelo debe ser uno de {MODELOS}")
    t = tipos(vars_modelo, dic)
    lineal = modelo == "lineal"
    mediana = SimpleImputer(strategy="median")
    ramas = {
        "conteo": make_pipeline(
            mediana,
            Winsorizador(),
            FunctionTransformer(np.log1p, feature_names_out="one-to-one"),
            StandardScaler(),
        )
        if lineal
        else SimpleImputer(strategy="median"),
        "continua": make_pipeline(
            SimpleImputer(strategy="median"), Winsorizador(), StandardScaler()
        )
        if lineal
        else SimpleImputer(strategy="median"),
        "binaria": make_pipeline(SimpleImputer(strategy="most_frequent"), StandardScaler())
        if lineal
        else SimpleImputer(strategy="most_frequent"),
        "categorica": OneHotEncoder(handle_unknown="ignore", sparse_output=False),
    }
    transformadores = [(k, ramas[k], t[k]) for k in ramas if t[k]]
    numericas = t["conteo"] + t["continua"] + t["binaria"]
    if numericas:
        transformadores.append(
            ("faltante", MissingIndicator(features="missing-only", error_on_new=False), numericas)
        )
    return ColumnTransformer(transformadores, remainder="drop").set_output(transform="pandas")


def atipicos(
    X: pd.DataFrame,  # noqa: N803
    vars_modelo: list[str],
    dic: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Reporte de valores atípicos (§10.1) de las variables de conteo y continuas.

    `dic` es el diccionario de datos (por defecto, el del proyecto), como en `tipos`.

    Returns:
        Por variable: p1, mediana, p99, máximo, cuántos puntos quedan arriba del p99 y abajo del p1
        (los que el winsorizador de M1 recortaría), y el máximo entre el p99.
    """
    t = tipos(vars_modelo, dic)
    filas = {}
    for v in t["conteo"] + t["continua"]:
        s = X[v].astype(float)
        p1, p50, p99 = np.nanpercentile(s, [PERCENTILES[0], 50, PERCENTILES[1]])
        filas[v] = {
            "tipo": "conteo" if v in t["conteo"] else "continua",
            "p1": p1,
            "mediana": p50,
            "p99": p99,
            "max": s.max(),
            "n_arriba_p99": int((s > p99).sum()),
            "n_abajo_p1": int((s < p1).sum()),
            "max_entre_p99": s.max() / p99 if p99 > 0 else np.nan,
        }
    return pd.DataFrame(filas).T.rename_axis("variable")
