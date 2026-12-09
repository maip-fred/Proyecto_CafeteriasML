"""Métricas de los modelos (PLAN.md §11.6 y §12): log-loss, AUC, PR-AUC, Brier y ECE.

Convención de todo el proyecto: `y = 1` es "sobrevivió" y `p` es la probabilidad de sobrevivir.
La PR-AUC se mide con **"cierra" como clase positiva** (§11.6), así que usa `1 − y` y `1 − p`.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score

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
