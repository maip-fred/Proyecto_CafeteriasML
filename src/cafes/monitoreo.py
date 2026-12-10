"""Monitoreo (PLAN.md §13.5): el drift de las variables con el PSI.

PSI = Σ (a − e)·ln(a / e), con a la proporción de la comparación y e la de la referencia en cada
bin. Los bins son los deciles de la referencia (los valores vacíos van en un bin aparte) y cada
proporción se acota abajo en ε = 1e-4 para que el logaritmo no explote. En una categórica, cada
categoría es un bin.

**Umbrales** (los de la propuesta, §7.3): menos de 0.10, estable; de 0.10 a 0.25, alerta; 0.25 o
más, pide acción.

**La comparación principal** son las **entrantes** entre dos ediciones censales: las cafeterías
independientes fijas que están en el DENUE 05/2025 y no estaban en 11/2020, con sus variables en
t0 = 05/2025 (`entrantes()`). Es la población que el sistema calificaría hoy.
"""

import numpy as np
import pandas as pd

from cafes import cohortes, malla, matriz

EPSILON = 1e-4
ALERTA, ACCION = 0.10, 0.25
N_BINS = 10


def _psi(a: np.ndarray, e: np.ndarray) -> float:
    """PSI entre dos vectores de proporciones."""
    a, e = np.maximum(a, EPSILON), np.maximum(e, EPSILON)
    return float(((a - e) * np.log(a / e)).sum())


def psi(ref, comp, n_bins: int = N_BINS) -> float:
    """PSI de una variable numérica, con los deciles de la referencia como bins."""
    ref, comp = pd.Series(ref, dtype=float), pd.Series(comp, dtype=float)
    cortes = np.unique(ref.dropna().quantile(np.linspace(0, 1, n_bins + 1)[1:-1]).to_numpy())
    bordes = np.concatenate([[-np.inf], cortes, [np.inf]])

    def proporciones(x: pd.Series) -> np.ndarray:
        """La fracción de casos en cada bin, más la de vacíos al final."""
        conteo = np.histogram(x.dropna(), bins=bordes)[0]
        return np.append(conteo, x.isna().sum()) / len(x)

    return _psi(proporciones(comp), proporciones(ref))


def psi_categorica(ref, comp) -> float:
    """PSI de una variable categórica: cada categoría (y el vacío) es un bin."""
    ref, comp = pd.Series(ref).astype(object), pd.Series(comp).astype(object)
    cats = sorted(set(ref.fillna("∅")) | set(comp.fillna("∅")), key=str)
    e = ref.fillna("∅").value_counts(normalize=True).reindex(cats, fill_value=0).to_numpy()
    a = comp.fillna("∅").value_counts(normalize=True).reindex(cats, fill_value=0).to_numpy()
    return _psi(a, e)


def nivel(valor: float) -> str:
    """El nivel del PSI según los umbrales: estable, alerta o acción."""
    if valor >= ACCION:
        return "acción"
    return "alerta" if valor >= ALERTA else "estable"


def tabla_psi(X_ref: pd.DataFrame, X_comp: pd.DataFrame, variables: list[str]) -> pd.DataFrame:  # noqa: N803
    """El PSI de cada variable, ordenado de mayor a menor, con su nivel."""
    filas = []
    for v in variables:
        if pd.api.types.is_numeric_dtype(X_ref[v]):
            valor = psi(X_ref[v], X_comp[v])
        else:
            valor = psi_categorica(X_ref[v], X_comp[v])
        filas.append({"variable": v, "psi": valor, "nivel": nivel(valor)})
    return pd.DataFrame(filas).sort_values("psi", ascending=False, ignore_index=True)


def entrantes(ctx: matriz.Contexto, ids_anterior: set[str]) -> pd.DataFrame:
    """Las cafeterías independientes fijas de t0 que no estaban en la edición anterior, con su X.

    Args:
        ctx: el contexto del despliegue (`matriz.contexto_despliegue()`).
        ids_anterior: todos los `id` de la edición censal anterior (`cohortes.ids_edicion`).

    Returns:
        La X de ubicación (`solo_ubicacion=True`) de las entrantes.
    """
    t0 = ctx.t0
    c = t0[
        (t0["codigo_act"] == cohortes.CLASE)
        & (t0["tipo_unidad"] == "Fijo")
        & ~t0["es_cadena"].astype(bool)
        & ~t0["id"].isin(ids_anterior)
    ]
    puntos = c[["id", "lat", "lon"]].reset_index(drop=True)
    puntos["cve_mun"] = malla.alcaldias(puntos["lat"], puntos["lon"])
    return matriz.construir(puntos, ctx, solo_ubicacion=True)
