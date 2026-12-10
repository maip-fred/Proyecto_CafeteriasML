"""Los criterios de éxito del preregistro (§1), en el test y en la CV anidada (PLAN.md §12.2 y §12.10).

`cifras()` calcula, para un conjunto de casos, todo lo que piden los criterios: las métricas de
cada modelo (AUC, log-loss, Brier, ECE), la supervivencia del top k, el ΔVE y las diferencias
pareadas contra los baselines. `evaluar()` lo calcula en la muestra completa y en cada réplica del
bootstrap por bloques. `tabla()` aplica las reglas **tal como están escritas en el preregistro**:

| # | Mínimo | Meta |
|---|---|---|
| T0 | AUC > 0.5 con IC unilateral al 95% (percentil 5) que excluye 0.5 | — |
| N1 | ΔVE_10 > 0 con IC unilateral al 95% que excluye el 0 | cierre del top 10% ≤ 0.8 × el cierre |
| N2 | p̄_top 10 > t* con r = 15% (0.598), estimación puntual | p̄_top 10 > t* con n = 3 (0.697) |
| N3 | VE_top 10 del modelo > el de B1, B2a y B2b (puntual) | IC de la diferencia con B1 que excluye el 0 |
| T1 | log-loss del modelo < el de B0 (puntual) | IC de la diferencia que excluye el 0 |
| T2 | AUC del modelo > el de B1, B2a y B2b, cada IC pareado excluye el 0 | — |
| T3 | ECE ≤ 0.05 (puntual, con su IC) | ECE ≤ 0.03 |
| T4 | precision y recall de la etiqueta ≥ 0.90 (Gate 0) | ≥ 0.95 |
| H5 | el paper no supera a la regla simple: el IC pareado de AUC(B2a) − AUC(B1), y el de B2b, no quedan arriba de 0 | — |

Los IC bilaterales son al 95% (percentiles 2.5 y 97.5); los unilaterales, el percentil 5.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

from cafes import evaluacion, finanzas

MODELO = "modelo"
BASELINES_N3_T2 = ("B1", "B2a", "B2b")
K_PRINCIPAL = 0.10
K_SECUNDARIOS = (0.05, 0.20)
ECE_MINIMO, ECE_META = 0.05, 0.03
RELATIVO_N1_META = 0.8


def _auc(y, p) -> float:
    """AUC, o NaN si la muestra tiene una sola clase."""
    return float(roc_auc_score(y, p)) if len(np.unique(y)) == 2 else np.nan


def cifras(y, probs: dict[str, np.ndarray], s: finanzas.Supuestos) -> dict[str, float]:
    """Todas las cifras de los criterios para una muestra.

    Args:
        y: la etiqueta (1 = sobrevivió).
        probs: nombre → probabilidad de sobrevivir. Debe traer `"modelo"`; los baselines son
            opcionales (`"B0"`, `"B1"`, `"B2a"`, `"B2b"`).
        s: el escenario financiero base.
    """
    y = np.asarray(y, dtype=int)
    base = float(y.mean())
    margen = s.g + s.residual - s.recuperacion
    out: dict[str, float] = {"supervivencia": base, "ve_azar": float(finanzas.ve(base, s))}
    for nombre, p in probs.items():
        p = np.clip(np.asarray(p, dtype=float), 1e-15, 1 - 1e-15)
        out[f"auc_{nombre}"] = _auc(y, p)
        out[f"log_loss_{nombre}"] = float(log_loss(y, p, labels=[0, 1]))
        out[f"brier_{nombre}"] = float(brier_score_loss(y, p))
        out[f"ece_{nombre}"] = evaluacion.ece(y, p)
        for k in (K_PRINCIPAL, *K_SECUNDARIOS):
            sufijo = f"{round(k * 100)}_{nombre}"
            p_top = evaluacion.media_top(y, p, k)
            out[f"p_top{sufijo}"] = p_top
            out[f"delta_ve{sufijo}"] = (p_top - base) * margen
            out[f"ve_top{sufijo}"] = float(finanzas.ve(p_top, s))
            out[f"valor_politica{sufijo}"] = float(finanzas.valor_politica(p_top, base, s))
    if MODELO in probs:
        for b in probs:
            if b == MODELO:
                continue
            out[f"dif_auc_{b}"] = out[f"auc_{MODELO}"] - out[f"auc_{b}"]
            out[f"dif_log_loss_{b}"] = out[f"log_loss_{MODELO}"] - out[f"log_loss_{b}"]
            out[f"dif_ve_top10_{b}"] = out[f"ve_top10_{MODELO}"] - out[f"ve_top10_{b}"]
    for b in ("B2a", "B2b"):  # H5: el paper contra la regla simple
        if "B1" in probs and b in probs:
            out[f"h5_dif_auc_{b}"] = out[f"auc_{b}"] - out["auc_B1"]
    return out


def evaluar(
    y,
    probs: dict[str, np.ndarray],
    bloque,
    s: finanzas.Supuestos,
    n: int = evaluacion.N_BOOTSTRAP,
) -> tuple[dict[str, float], pd.DataFrame]:
    """Las cifras en la muestra completa y en `n` réplicas del bootstrap por bloques."""
    y = np.asarray(y, dtype=int)
    probs = {k: np.asarray(v, dtype=float) for k, v in probs.items()}
    puntual = cifras(y, probs, s)
    replicas = evaluacion.bootstrap_bloques(
        bloque, lambda i: cifras(y[i], {k: v[i] for k, v in probs.items()}, s), n=n
    )
    return puntual, replicas


def resumen(puntual: dict, replicas: pd.DataFrame) -> pd.DataFrame:
    """Cada cifra con su IC bilateral al 95% y su percentil 5 (el límite unilateral)."""
    filas = []
    for c, v in puntual.items():
        inf, sup = evaluacion.intervalo(replicas[c])
        filas.append(
            {
                "cifra": c,
                "valor": v,
                "ic_inf": inf,
                "ic_sup": sup,
                "p5": evaluacion.intervalo(replicas[c], unilateral=True)[0],
                "replicas_validas": int(replicas[c].notna().sum()),
            }
        )
    return pd.DataFrame(filas)


def pesos(x: float) -> str:
    """Pesos redondeados, sin "$-0"."""
    v = round(float(x))
    return f"${v:,.0f}" if v != 0 else "$0"


def _fila(criterio, valor, ic, minimo, meta, regla, nota=""):
    """Una fila de la tabla de criterios."""
    marca = {True: "✔", False: "✘", None: "—"}
    return {
        "criterio": criterio,
        "valor": valor,
        "ic": ic,
        "minimo": marca[minimo],
        "meta": marca[meta],
        "regla": regla,
        "nota": nota,
    }


def tabla(
    puntual: dict,
    replicas: pd.DataFrame,
    umbrales_n2: dict[str, float],
    t4: dict | None = None,
) -> pd.DataFrame:
    """Los criterios del preregistro con su valor, su IC y si se cumplen el mínimo y la meta.

    Args:
        puntual: las cifras de `evaluar()` en el test.
        replicas: sus réplicas del bootstrap por bloques.
        umbrales_n2: `finanzas.umbrales_n2()` (mínimo 0.598 y meta 0.697).
        t4: del Gate 0: `{"valor": texto, "minimo": bool, "meta": bool}`; sin él, T4 queda pendiente.
    """
    m = MODELO
    q = lambda c: evaluacion.intervalo(replicas[c])  # noqa: E731
    p5 = lambda c: evaluacion.intervalo(replicas[c], unilateral=True)[0]  # noqa: E731
    fmt_ic = lambda a, b, d=3: f"[{a:.{d}f}, {b:.{d}f}]"  # noqa: E731
    filas = []

    auc = puntual[f"auc_{m}"]
    filas.append(
        _fila(
            "T0",
            f"AUC = {auc:.3f}",
            f"p5 = {p5(f'auc_{m}'):.3f}",
            p5(f"auc_{m}") > 0.5,
            None,
            "percentil 5 del AUC > 0.5",
        )
    )

    dve = puntual[f"delta_ve10_{m}"]
    cierre_top, cierre = 1 - puntual[f"p_top10_{m}"], 1 - puntual["supervivencia"]
    filas.append(
        _fila(
            "N1",
            f"ΔVE_10 = {pesos(dve)}",
            f"p5 = {pesos(p5(f'delta_ve10_{m}'))}",
            p5(f"delta_ve10_{m}") > 0,
            cierre_top <= RELATIVO_N1_META * cierre,
            "percentil 5 de ΔVE_10 > 0; meta: cierre del top 10% ≤ 0.8 × cierre",
            f"cierre del top 10%: {cierre_top:.3f}; del test: {cierre:.3f}",
        )
    )

    pt = puntual[f"p_top10_{m}"]
    filas.append(
        _fila(
            "N2",
            f"p̄_top 10 = {pt:.3f}",
            fmt_ic(*q(f"p_top10_{m}")),
            pt > umbrales_n2["minimo"],
            pt > umbrales_n2["meta"],
            f"p̄_top 10 > {umbrales_n2['minimo']:.3f} (r = 15%); meta > {umbrales_n2['meta']:.3f} (n = 3)",
        )
    )

    faltan = [b for b in BASELINES_N3_T2 if f"auc_{b}" not in puntual]
    nota_faltan = f"faltan {', '.join(faltan)}" if faltan else ""
    presentes = [b for b in BASELINES_N3_T2 if b not in faltan]
    n3_min = None if faltan else all(puntual[f"dif_ve_top10_{b}"] > 0 for b in presentes)
    n3_meta = None
    if "B1" in presentes:
        n3_meta = q("dif_ve_top10_B1")[0] > 0
    filas.append(
        _fila(
            "N3",
            "; ".join(f"vs {b}: {pesos(puntual[f'dif_ve_top10_{b}'])}" for b in presentes),
            "vs B1: "
            + (" a ".join(pesos(x) for x in q("dif_ve_top10_B1")) if "B1" in presentes else "—"),
            n3_min,
            n3_meta,
            "VE_top 10 del modelo > el de cada baseline; meta: IC vs B1 > 0",
            nota_faltan,
        )
    )

    if "log_loss_B0" in puntual:
        d = puntual["dif_log_loss_B0"]
        a, b = q("dif_log_loss_B0")
        filas.append(
            _fila(
                "T1",
                f"log-loss {puntual[f'log_loss_{m}']:.4f} vs B0 {puntual['log_loss_B0']:.4f}",
                f"diferencia {d:.4f} {fmt_ic(a, b, 4)}",
                d < 0,
                b < 0,
                "log-loss del modelo < B0; meta: IC de la diferencia < 0",
            )
        )
    else:
        filas.append(_fila("T1", "—", "—", None, None, "log-loss del modelo < B0", "falta B0"))

    t2 = None if faltan else all(q(f"dif_auc_{b}")[0] > 0 for b in presentes)
    filas.append(
        _fila(
            "T2",
            "; ".join(f"vs {b}: {puntual[f'dif_auc_{b}']:+.3f}" for b in presentes),
            "; ".join(f"{b}: {fmt_ic(*q(f'dif_auc_{b}'))}" for b in presentes),
            t2,
            None,
            "AUC del modelo > cada baseline, cada IC pareado > 0",
            nota_faltan,
        )
    )

    h5 = [b for b in ("B2a", "B2b") if f"h5_dif_auc_{b}" in puntual]
    if h5:
        # H5 se sostiene con un baseline del paper si su IC pareado no queda arriba de 0
        se_sostiene = all(q(f"h5_dif_auc_{b}")[0] <= 0 for b in h5)
        filas.append(
            _fila(
                "H5",
                "; ".join(f"AUC {b} − AUC B1: {puntual[f'h5_dif_auc_{b}']:+.3f}" for b in h5),
                "; ".join(f"{b}: {fmt_ic(*q(f'h5_dif_auc_{b}'))}" for b in h5),
                se_sostiene,
                None,
                "el paper no supera a B1: el IC pareado de AUC(paper) − AUC(B1) no queda arriba de 0",
                "" if len(h5) == 2 else "falta B2a o B2b",
            )
        )

    e = puntual[f"ece_{m}"]
    filas.append(
        _fila(
            "T3",
            f"ECE = {e:.3f}",
            fmt_ic(*q(f"ece_{m}")),
            e <= ECE_MINIMO,
            e <= ECE_META,
            "ECE ≤ 0.05; meta ≤ 0.03",
        )
    )

    if t4 is None:
        filas.append(
            _fila("T4", "pendiente del Gate 0", "—", None, None, "precision y recall ≥ 0.90")
        )
    else:
        filas.append(
            _fila(
                "T4",
                t4["valor"],
                "—",
                t4["minimo"],
                t4["meta"],
                "precision y recall ≥ 0.90; meta ≥ 0.95",
            )
        )
    return pd.DataFrame(filas)


def excluye(replicas: pd.DataFrame, cifra: str, contra: float = 0.0) -> bool:
    """Si el IC unilateral al 95% de `cifra` (su percentil 5) queda arriba de `contra`."""
    return evaluacion.intervalo(replicas[cifra], unilateral=True)[0] > contra


def lectura(t0_test: bool, n1_test: bool, n1_cv: bool | None) -> str:
    """La lectura del resultado fijada en el preregistro (§1), antes de ver el test."""
    if not t0_test:
        return "No concluyente: no hay evidencia de que el modelo ordene mejor que el azar"
    if n1_test:
        return "Concluyente: el modelo ordena y el top 10% gana más que el azar"
    if n1_cv:
        return (
            "El modelo ordena; la ganancia del top 10% es sugerente: positiva en la CV anidada, "
            "sin confirmar en el test"
        )
    return "El modelo ordena, pero su ganancia en el top 10% no se pudo medir"
