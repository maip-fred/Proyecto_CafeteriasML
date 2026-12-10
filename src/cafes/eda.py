"""Herramientas del EDA guiado por hipótesis (PLAN.md §9.5), con el entrenamiento de la cohorte A.

- `wilson()` y `tasa_por_grupo()`: la tasa de cierre de cada grupo con su intervalo de Wilson, el
  que pide el plan para las barras.
- `diferencia()`: la diferencia de cierre entre dos grupos con su IC al 95% por **bootstrap de
  bloques**. Las cafeterías vecinas se parecen, así que el intervalo de Wilson de cada barra es
  demasiado angosto para juzgar una diferencia; el bootstrap por bloques lo corrige.
- `pendiente()`: la pendiente de una recta del cierre contra una variable, con el mismo bootstrap (H4).
- `simpson()`: la diferencia de cierre entre mucha y poca competencia, global y dentro de cada
  estrato (H6).
- `por_clase()`: la estadística descriptiva de cada variable para las que sobrevivieron y las que
  cerraron.
- `punto_compartido()`: qué mide `dist_indep`, la variable que más pesa en el modelo: compartir el
  punto con otra independiente y estar en un mercado o plaza (`06_evaluacion` §6.1).

Todo es descriptivo: son asociaciones, no causas (la causa de H1 se busca en la Fase 7).
"""

import numpy as np
import pandas as pd
from scipy.stats import norm

from cafes import evaluacion


def wilson(k, n, nivel: float = 0.95) -> tuple[float, float]:
    """El intervalo de Wilson de una proporción k/n."""
    if n == 0:
        return float("nan"), float("nan")
    z = norm.ppf(1 - (1 - nivel) / 2)
    p = k / n
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    medio = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return float(centro - medio), float(centro + medio)


def tasa_por_grupo(grupo, cerro) -> pd.DataFrame:
    """La tasa de cierre de cada grupo, con n y su intervalo de Wilson (en el orden de los grupos)."""
    g = pd.Series(np.asarray(grupo))
    c = np.asarray(cerro, dtype=int)
    filas = []
    for k in pd.unique(g.dropna()):
        m = (g == k).to_numpy()
        lo, hi = wilson(int(c[m].sum()), int(m.sum()))
        filas.append(
            {
                "grupo": k,
                "n": int(m.sum()),
                "cierre": float(c[m].mean()),
                "ic_inf": lo,
                "ic_sup": hi,
            }
        )
    return pd.DataFrame(filas)


def diferencia(mascara, cerro, bloque, n: int = evaluacion.N_BOOTSTRAP) -> dict:
    """Cierre de `mascara` menos el del resto, con su IC al 95% por bootstrap de bloques."""
    m = np.asarray(mascara, dtype=bool)
    c = np.asarray(cerro, dtype=float)

    def dif(i):
        mi, ci = m[i], c[i]
        if mi.all() or not mi.any():
            return {"dif": np.nan}
        return {"dif": ci[mi].mean() - ci[~mi].mean()}

    rep = evaluacion.bootstrap_bloques(bloque, dif, n=n)
    lo, hi = evaluacion.intervalo(rep["dif"])
    return {
        "dif": float(c[m].mean() - c[~m].mean()),
        "ic_inf": lo,
        "ic_sup": hi,
        "n_si": int(m.sum()),
        "n_no": int((~m).sum()),
        "excluye_0": bool(lo > 0 or hi < 0),
    }


def pendiente(x, cerro, bloque, n: int = evaluacion.N_BOOTSTRAP) -> dict:
    """La pendiente de la recta de mínimos cuadrados del cierre contra `x`, con IC por bloques.

    Los casos con `x` vacío no cuentan.
    """
    x = np.asarray(x, dtype=float)
    ok = np.isfinite(x)
    x, c, b = x[ok], np.asarray(cerro, dtype=float)[ok], np.asarray(bloque)[ok]

    def pend(i):
        if np.ptp(x[i]) == 0:
            return {"b": np.nan}
        return {"b": float(np.polyfit(x[i], c[i], 1)[0])}

    rep = evaluacion.bootstrap_bloques(b, pend, n=n)
    lo, hi = evaluacion.intervalo(rep["b"])
    return {
        "pendiente": pend(np.arange(len(x)))["b"],
        "ic_inf": lo,
        "ic_sup": hi,
        "n": int(ok.sum()),
    }


def simpson(x, cerro, estrato, bloque, n: int = evaluacion.N_BOOTSTRAP) -> pd.DataFrame:
    """H6: cierre con `x` arriba de su mediana menos con `x` abajo, global y dentro de cada estrato.

    En cada estrato, la mediana es la del propio estrato.

    Returns:
        Una fila global y una por estrato, con la diferencia, su IC por bloques y su signo.
    """
    x, c = np.asarray(x, dtype=float), np.asarray(cerro, dtype=int)
    estrato, bloque = np.asarray(estrato), np.asarray(bloque)
    filas = [{"grupo": "Todas", **diferencia(x > np.median(x), c, bloque, n)}]
    for e in pd.unique(estrato):
        m = estrato == e
        filas.append({"grupo": e, **diferencia(x[m] > np.median(x[m]), c[m], bloque[m], n)})
    t = pd.DataFrame(filas)
    t["signo"] = np.sign(t["dif"]).astype(int)
    return t


def por_clase(X: pd.DataFrame, y) -> pd.DataFrame:  # noqa: N803
    """Media y mediana de cada variable numérica entre las que sobrevivieron y las que cerraron.

    Incluye la diferencia estandarizada de medias (sobrevivió − cerró, en desviaciones estándar
    combinadas): |d| > 0.2 se suele leer como una diferencia pequeña pero visible.
    """
    y = np.asarray(y, dtype=int)
    num = X.select_dtypes("number")
    s, c = num[y == 1], num[y == 0]
    sd = np.sqrt((s.var(ddof=1) + c.var(ddof=1)) / 2)
    out = pd.DataFrame(
        {
            "media_sobrevivio": s.mean(),
            "media_cerro": c.mean(),
            "mediana_sobrevivio": s.median(),
            "mediana_cerro": c.median(),
            "dif_estandarizada": (s.mean() - c.mean()) / sd.replace(0, np.nan),
        }
    )
    out.index.name = "variable"
    return out.sort_values("dif_estandarizada", key=np.abs, ascending=False)


RADIO_PUNTO = 5.0
"""Metros: a esta distancia o menos, dos cafeterías comparten el punto (casi siempre, la misma coordenada)."""


def punto_compartido(
    dist,
    en_plaza,
    sobrevivio,
    bloque,
    radio: float = RADIO_PUNTO,
    n: int = evaluacion.N_BOOTSTRAP,
) -> pd.DataFrame:
    """Qué mide `dist_indep`: compartir el punto con otra independiente y estar en un mercado o plaza.

    Args:
        dist: la distancia de cada cafetería a la independiente fija más cercana, en metros.
        en_plaza: si el DENUE registró un centro comercial, mercado o plaza (`denue.direcciones`).
        sobrevivio: la etiqueta (1 = sobrevivió).
        bloque: el bloque espacial de cada cafetería, para el bootstrap.
        radio: metros a los que dos cafeterías comparten el punto.
        n: réplicas del bootstrap por bloques.

    Returns:
        Una fila por grupo (`todas`, `comparte`, `no comparte` y los cuatro cruces con la plaza o el
        mercado), con `n`, `fraccion` (de todas), `en_plaza` (fracción del grupo), `supervivencia` y
        su intervalo de Wilson. La última fila, `comparte - no comparte`, trae la diferencia de
        supervivencia y su IC al 95% por bootstrap de bloques.
    """
    d = np.asarray(dist, dtype=float)
    p = np.asarray(en_plaza, dtype=bool)
    s = np.asarray(sobrevivio, dtype=int)
    comparte = d <= radio  # una distancia vacía no comparte
    grupos = {
        "todas": np.ones(len(d), dtype=bool),
        "comparte": comparte,
        "no comparte": ~comparte,
        "comparte, en plaza o mercado": comparte & p,
        "comparte, sin plaza ni mercado": comparte & ~p,
        "no comparte, en plaza o mercado": ~comparte & p,
        "no comparte, sin plaza ni mercado": ~comparte & ~p,
    }
    filas = []
    for nombre, m in grupos.items():
        k = int(m.sum())
        lo, hi = wilson(int(s[m].sum()), k) if k else (np.nan, np.nan)
        filas.append(
            {
                "grupo": nombre,
                "n": k,
                "fraccion": k / len(d),
                "en_plaza": float(p[m].mean()) if k else np.nan,
                "supervivencia": float(s[m].mean()) if k else np.nan,
                "ic_inf": lo,
                "ic_sup": hi,
            }
        )
    dif = diferencia(comparte, s, bloque, n=n)  # funciona con cualquier etiqueta 0/1
    filas.append(
        {
            "grupo": "comparte - no comparte",
            "n": len(d),
            "fraccion": 1.0,
            "en_plaza": np.nan,
            "supervivencia": dif["dif"],
            "ic_inf": dif["ic_inf"],
            "ic_sup": dif["ic_sup"],
        }
    )
    return pd.DataFrame(filas)
