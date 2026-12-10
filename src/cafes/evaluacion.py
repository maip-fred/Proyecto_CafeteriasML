"""Métricas de los modelos (PLAN.md §11.6 y §12): log-loss, AUC, PR-AUC, Brier y ECE.

Convención de todo el proyecto: `y = 1` es "sobrevivió" y `p` es la probabilidad de sobrevivir.
La PR-AUC se mide con **"cierra" como clase positiva** (§11.6), así que usa `1 − y` y `1 − p`.

También: el top k (`top`), los deciles con lift (`deciles`), la matriz de confusión y el reporte
de clasificación en un umbral, la curva de confiabilidad y el **bootstrap por bloques**
(`bootstrap_bloques`), que da los intervalos de la §12.2: se remuestrean bloques espaciales
completos, no cafeterías, porque las cafeterías de un mismo bloque no son independientes.
"""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    classification_report,
    log_loss,
    roc_auc_score,
)

from cafes import config, graficas

N_BOOTSTRAP = 1000
"""Réplicas del bootstrap por bloques (§12.2)."""

N_BINS_ECE = 10

METRICAS = ("log_loss", "auc", "pr_auc_cierre", "brier", "ece")
"""Las columnas de la tabla de la §11.6; en todas, menos es mejor salvo AUC y PR-AUC."""


def ece(y, p, n_bins: int = N_BINS_ECE) -> float:
    """Error de calibración esperado: Σ (n_b / n) · |media de y − media de p| en bins iguales de p.

    Los bins son de ancho igual en [0, 1]; el último incluye el 1. Un bin vacío no cuenta.
    """
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    b = np.minimum((p * n_bins).astype(int), n_bins - 1)
    total = 0.0
    for k in range(n_bins):
        m = b == k
        if m.any():
            total += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(total)


def metricas(y, p) -> dict[str, float]:
    """Las cinco métricas de la §11.6 para un conjunto de predicciones."""
    y, p = np.asarray(y, dtype=int), np.clip(np.asarray(p, dtype=float), 1e-15, 1 - 1e-15)
    return {
        "log_loss": log_loss(y, p, labels=[0, 1]),
        "auc": roc_auc_score(y, p),
        "pr_auc_cierre": average_precision_score(1 - y, 1 - p),
        "brier": brier_score_loss(y, p),
        "ece": ece(y, p),
    }


def por_fold(y, p, fold) -> pd.DataFrame:
    """Las métricas de cada fold (una fila por fold) a partir de predicciones fuera de fold."""
    y, p, fold = np.asarray(y), np.asarray(p), np.asarray(fold)
    return pd.DataFrame({k: metricas(y[fold == k], p[fold == k]) for k in np.unique(fold)}).T


def resumen(por_fold_df: pd.DataFrame) -> dict[str, float]:
    """Media y error estándar (desviación / √folds) de cada métrica."""
    n = len(por_fold_df)
    out = {}
    for m in por_fold_df.columns:
        out[m] = float(por_fold_df[m].mean())
        out[f"{m}_ee"] = float(por_fold_df[m].std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan
    return out


def top(p, k: float) -> np.ndarray:
    """Máscara del `k` (fracción) de los casos con mayor p; los empates, en el orden original.

    Toma round(k·n) casos, al menos uno.
    """
    p = np.asarray(p, dtype=float)
    n_top = max(1, int(round(k * len(p))))
    m = np.zeros(len(p), dtype=bool)
    m[np.argsort(-p, kind="mergesort")[:n_top]] = True
    return m


def media_top(y, p, k: float) -> float:
    """La media de y en el `k` de los casos con mayor p, sin que el orden de las filas importe.

    Si el corte cae dentro de un grupo de casos con la misma p, ese grupo entra con un peso
    proporcional a los lugares que quedan: es el valor esperado de desempatar al azar. Importa en
    modelos con pocos valores distintos de p, como un árbol podado (M2). Sin empates, es la media
    de los round(k·n) casos con mayor p.
    """
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    n_top = max(1, int(round(k * len(p))))
    corte = np.sort(p)[::-1][n_top - 1]
    arriba, empate = p > corte, p == corte
    resto = n_top - int(arriba.sum())
    return float((y[arriba].sum() + resto * y[empate].mean()) / n_top)


def deciles(y, p) -> pd.DataFrame:
    """Tabla de deciles de p (el 1 es el de mayor p): supervivencia, cierre, lift y captura acumulada.

    Es descriptiva: si hay empates de p en el borde de un decil, se desempatan por el orden de las
    filas (los criterios usan `media_top`, que no depende del orden).

    El lift es la supervivencia del decil entre la de todos; la captura acumulada, qué fracción
    de los que sobrevivieron queda en los deciles 1 a d.
    """
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    orden = np.argsort(-p, kind="mergesort")
    decil = np.empty(len(p), dtype=int)
    decil[orden] = np.arange(len(p)) * 10 // len(p) + 1
    df = pd.DataFrame({"decil": decil, "y": y, "p": p})
    out = df.groupby("decil").agg(
        n=("y", "size"), p_media=("p", "mean"), supervivencia=("y", "mean")
    )
    out["cierre"] = 1 - out["supervivencia"]
    out["lift"] = out["supervivencia"] / y.mean()
    out["captura_acumulada"] = (out["supervivencia"] * out["n"]).cumsum() / y.sum()
    return out.reset_index()


def confusion(y, p, umbral: float) -> dict[str, int]:
    """Matriz de confusión de la decisión "abrir si p ≥ umbral" (positivo = abrir y sobrevivir)."""
    y, abrir = np.asarray(y).astype(int), np.asarray(p) >= umbral
    return {
        "TP": int((abrir & (y == 1)).sum()),
        "FP": int((abrir & (y == 0)).sum()),
        "FN": int((~abrir & (y == 1)).sum()),
        "TN": int((~abrir & (y == 0)).sum()),
    }


def reporte_clasificacion(y, prediccion) -> pd.DataFrame:
    """`classification_report` (precision, recall, F1 y soporte por clase, y sus promedios) como tabla."""
    r = classification_report(
        np.asarray(y).astype(int),
        np.asarray(prediccion).astype(int),
        labels=[0, 1],
        target_names=["cierra", "sobrevive"],
        output_dict=True,
        zero_division=0,
    )
    return pd.DataFrame(r).T


def curva_confiabilidad(y, p, n_bins: int = N_BINS_ECE) -> pd.DataFrame:
    """Por bin de p (los mismos del ECE): cuántos casos, la p media y la supervivencia observada."""
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    b = np.minimum((p * n_bins).astype(int), n_bins - 1)
    df = pd.DataFrame({"bin": b, "y": y, "p": p})
    return (
        df.groupby("bin")
        .agg(n=("y", "size"), p_media=("p", "mean"), observada=("y", "mean"))
        .reset_index()
    )


def figura_confiabilidad(y, probs: dict[str, np.ndarray], n_bins: int = N_BINS_ECE) -> plt.Figure:
    """Curva de confiabilidad de cada modelo: p media contra supervivencia observada, por bin."""
    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    ax.plot([0, 1], [0, 1], color=graficas.EJE, lw=1, ls="--", label="calibración perfecta")
    colores = [graficas.SERIE, graficas.SERIE_2]
    for (nombre, p), color in zip(probs.items(), colores, strict=False):
        c = curva_confiabilidad(y, p, n_bins)
        ax.plot(c["p_media"], c["observada"], marker="o", ms=4, lw=2, color=color, label=nombre)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("probabilidad predicha de sobrevivir")
    ax.set_ylabel("supervivencia observada")
    ax.legend(frameon=False, loc="upper left")
    return fig


def bootstrap_bloques(
    bloque,
    estadistico: Callable[[np.ndarray], dict],
    n: int = N_BOOTSTRAP,
    semilla: int = config.SEMILLA,
) -> pd.DataFrame:
    """Bootstrap por bloques: en cada réplica se sortean, con reemplazo, tantos bloques como hay.

    Args:
        bloque: el bloque de cada caso.
        estadistico: recibe las posiciones de los casos de la réplica (con repeticiones) y devuelve
            un dict de cifras.
        n: réplicas.
        semilla: la del proyecto.

    Returns:
        Una fila por réplica y una columna por cifra.
    """
    bloque = np.asarray(bloque)
    unicos = np.unique(bloque)
    posiciones = {b: np.flatnonzero(bloque == b) for b in unicos}
    rng = np.random.default_rng(semilla)
    filas = []
    for _ in range(n):
        elegidos = rng.choice(unicos, size=len(unicos), replace=True)
        filas.append(estadistico(np.concatenate([posiciones[b] for b in elegidos])))
    return pd.DataFrame(filas)


def intervalo(replicas, nivel: float = 0.95, unilateral: bool = False) -> tuple[float, float]:
    """Intervalo percentil de las réplicas (sin las vacías).

    Bilateral: (percentil 2.5, percentil 97.5) con nivel 0.95. Unilateral inferior: (percentil 5,
    +∞), para los criterios que solo piden que una cifra sea mayor que algo (T0 y N1, D21).
    """
    r = pd.Series(replicas, dtype=float).dropna()
    alfa = 1 - nivel
    if unilateral:
        return float(r.quantile(alfa)), float("inf")
    return float(r.quantile(alfa / 2)), float(r.quantile(1 - alfa / 2))
