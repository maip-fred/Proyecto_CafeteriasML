"""Zonas con K-Means [Nv2] (PLAN.md §12.8): tipos de zona con nombre de negocio, para el mapa y la ficha.

- **Ajuste** sobre las cafeterías de **entrenamiento** de la cohorte A, con variables de zona
  (demanda, residentes, competencia y movilidad): los conteos van en log(1 + x), los faltantes se
  imputan con la mediana y todo se estandariza (`preprocesador()`).
- **K:** se calculan el codo (inercia), la silueta y Davies-Bouldin para K = 3 a 10. La regla
  propuesta es la K con la **mayor silueta entre 4 y 8** (menos de 4 zonas no ayuda a elegir; más
  de 8 ya no se pueden nombrar), y el equipo valida que las zonas se puedan interpretar.
- **Nombres:** salen de reglas sobre el centroide estandarizado (`nombrar()`); el equipo puede
  cambiarlos en el notebook `07`.
- **Asignación a la malla:** cada hexágono recibe el centroide más cercano en el mismo espacio
  estandarizado (`asignar()`).

No usa la etiqueta para ajustar: la tasa de cierre por zona se calcula después, como descripción.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from cafes import config, evaluacion

VARIABLES = {
    "demanda": [
        "oficinas_pd_500",
        "pob_diurna_500",
        "educ_a3",
        "univ_a3",
        "comercio_a3",
        "restaurantes_a3",
        "hoteles_a3",
    ],
    "residentes": ["pob_500", "escolaridad_500", "p18a24_500"],
    "competencia": ["comp_indep_a3", "cadenas_a3"],
    "movilidad": ["dist_metro", "afluencia_metro", "n_est_800"],
}
"""Las variables de zona, por familia (§12.8). No entran las de la propia cafetería."""

CONTINUAS = ("pob_500", "escolaridad_500", "p18a24_500")
"""Las que no son conteos ni distancias: van sin logaritmo."""

K_CANDIDATAS = range(3, 11)
K_REGLA = (4, 8)
"""La K se elige con la mayor silueta dentro de este rango (inclusive)."""

INICIOS = 20
"""Inicios de K-Means (`n_init`)."""


def columnas() -> list[str]:
    """Todas las variables de zona, en orden."""
    return [v for fam in VARIABLES.values() for v in fam]


def preprocesador() -> ColumnTransformer:
    """log(1 + x) en conteos y distancias, mediana en faltantes y estandarización."""
    logs = [c for c in columnas() if c not in CONTINUAS]
    return ColumnTransformer(
        [
            (
                "log",
                make_pipeline(
                    SimpleImputer(strategy="median"),
                    FunctionTransformer(np.log1p, feature_names_out="one-to-one"),
                    StandardScaler(),
                ),
                logs,
            ),
            (
                "lineal",
                make_pipeline(SimpleImputer(strategy="median"), StandardScaler()),
                list(CONTINUAS),
            ),
        ],
        verbose_feature_names_out=False,
    )


def elegir_k(X: pd.DataFrame, ks=K_CANDIDATAS) -> pd.DataFrame:  # noqa: N803
    """El codo, la silueta y Davies-Bouldin para cada K, y la K de la regla (`elegida`)."""
    Z = preprocesador().fit_transform(X[columnas()])
    filas = []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=INICIOS, random_state=config.SEMILLA).fit(Z)
        filas.append(
            {
                "k": k,
                "inercia": km.inertia_,
                "silueta": silhouette_score(Z, km.labels_, random_state=config.SEMILLA),
                "davies_bouldin": davies_bouldin_score(Z, km.labels_),
            }
        )
    t = pd.DataFrame(filas)
    en_rango = t[t["k"].between(*K_REGLA)]
    t["elegida"] = t["k"] == en_rango.loc[en_rango["silueta"].idxmax(), "k"]
    return t


def ajustar(X: pd.DataFrame, k: int) -> Pipeline:  # noqa: N803
    """El preprocesador y el K-Means, ajustados con las cafeterías de entrenamiento."""
    return Pipeline(
        [
            ("prep", preprocesador()),
            ("kmeans", KMeans(n_clusters=k, n_init=INICIOS, random_state=config.SEMILLA)),
        ]
    ).fit(X[columnas()])


def centroides(modelo: Pipeline) -> pd.DataFrame:
    """Los centroides en el espacio estandarizado (z): una fila por zona, una columna por variable."""
    nombres = modelo.named_steps["prep"].get_feature_names_out()
    c = pd.DataFrame(modelo.named_steps["kmeans"].cluster_centers_, columns=nombres)
    return c[columnas()].rename_axis("zona")


def nombrar(z: pd.Series) -> str:
    """Un nombre de negocio a partir del centroide estandarizado (reglas en orden; la primera gana)."""
    if z["oficinas_pd_500"] > 1:
        return "Corredor de oficinas"
    if z["univ_a3"] > 1:
        return "Barrio universitario"
    if max(z["restaurantes_a3"], z["hoteles_a3"]) > 1:
        return "Zona de restaurantes y hoteles"
    if z["dist_metro"] > 1 and z["pob_500"] < 0:
        return "Periferia poco poblada, lejos del Metro"
    if z["dist_metro"] > 1:
        return "Periferia lejos del Metro"
    if z["pob_500"] > 0.5 and z["escolaridad_500"] > 0.5:
        return "Residencial denso de escolaridad alta"
    if z["pob_500"] > 0.5:
        return "Residencial de alta densidad"
    if z["escolaridad_500"] > 0.5:
        return "Residencial de escolaridad alta"
    if z["comp_indep_a3"] > 0.5:
        return "Comercial con mucha competencia"
    return "Mixta de nivel medio"


def nombres(c: pd.DataFrame) -> pd.Series:
    """El nombre de cada zona; si dos se llaman igual, se numeran ("… 1", "… 2")."""
    n = c.apply(nombrar, axis=1)
    repetidos = n[n.duplicated(keep=False)]
    for nombre in repetidos.unique():
        for i, zona in enumerate(n.index[n == nombre], start=1):
            n[zona] = f"{nombre} {i}"
    return n.rename("nombre")


def asignar(modelo: Pipeline, X: pd.DataFrame) -> np.ndarray:  # noqa: N803
    """La zona de cada fila (cafeterías o celdas de la malla): el centroide más cercano."""
    return modelo.predict(X[columnas()])


def cierre_por_zona(zona, y, bloque, n: int = evaluacion.N_BOOTSTRAP) -> pd.DataFrame:
    """La tasa de cierre por zona con su IC al 95% por bootstrap de bloques (§12.8).

    Returns:
        Una fila por zona: n, la tasa de cierre y su intervalo percentil.
    """
    zona, y = np.asarray(zona), np.asarray(y, dtype=int)
    zonas_ = np.unique(zona)

    def tasas(i):
        z, c = zona[i], 1 - y[i]
        return {k: float(c[z == k].mean()) if (z == k).any() else np.nan for k in zonas_}

    rep = evaluacion.bootstrap_bloques(bloque, tasas, n=n)
    filas = []
    for k in zonas_:
        inf, sup = evaluacion.intervalo(rep[k])
        filas.append(
            {
                "zona": k,
                "n": int((zona == k).sum()),
                "cierre": float((1 - y[zona == k]).mean()),
                "ic_inf": inf,
                "ic_sup": sup,
            }
        )
    return pd.DataFrame(filas)
