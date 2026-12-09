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
- La X guardada conserva las 53 variables: este paso solo decide cuáles entran al modelo. Los
  baselines y el EDA pueden seguir usando las que salen (por ejemplo, B2a suma los tres anillos de
  cadenas).

Los pasos 2 y 3 (la ruta L1 y la permutación de un RF preliminar) usan la etiqueta y esperan al
Gate 0.
"""

import numpy as np
import pandas as pd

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
