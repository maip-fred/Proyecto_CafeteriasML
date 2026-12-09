"""Enlace entre ediciones del DENUE y etiquetas de supervivencia (PLAN.md §7.3).

Valores fijados **antes** de ver la auditoría: s* = 85, umbral de "posible reemplazo" = 50 y
radio de `y_sitio` = 70 m. El radio de enlace r* se estima con los datos (Paso 3).

Las tablas de entrada traen `raz_social` (leídas con `con_pii=True`), pero lo que sale de aquí
solo conserva si la razón social coincide (`mismo_rs`), nunca su texto.
"""

import numpy as np
import pandas as pd
from rapidfuzz import fuzz, process

from cafes import geo
from cafes.nombres import normalizar

S_ESTRELLA = 85
"""Similitud mínima de nombre (token_set_ratio, 0–100) para aceptar un enlace o un rescate."""

UMBRAL_REEMPLAZO = 50
"""Por debajo de esta similitud, y con distinta razón social, un enlace por `id` es "posible reemplazo"."""

RADIO_SITIO_M = 70
"""Radio de `y_sitio`: aproximadamente el p90 del desplazamiento (PLAN.md §7.3)."""

CUANTIL_R = 0.95
"""r* es este cuantil del desplazamiento de los pares confiables."""


def _preparar(df: pd.DataFrame) -> pd.DataFrame:
    """Deja `id`, coordenadas, nombre y razón social normalizados (y la clase y el tipo, si vienen)."""
    out = df[["id", "lat", "lon"]].copy()
    out["nombre_norm"] = df["nom_estab"].map(normalizar)
    out["rs_norm"] = df["raz_social"].map(lambda x: normalizar(x, quitar_sufijos=True))
    for c in ("codigo_act", "tipo_unidad"):
        if c in df:
            out[c] = df[c]
    return out


def similitud(a: pd.Series, b: pd.Series) -> np.ndarray:
    """Similitud token_set_ratio (0–100) entre pares de nombres normalizados; vacío contra algo da 0."""
    a, b = a.fillna("").tolist(), b.fillna("").tolist()
    s = process.cpdist(a, b, scorer=fuzz.token_set_ratio, workers=-1)
    vacios = np.array([x == "" or y == "" for x, y in zip(a, b, strict=True)], dtype=bool)
    return np.where(vacios, 0.0, s)


def mismo_rs(a: pd.Series, b: pd.Series) -> np.ndarray:
    """La razón social (normalizada y sin sufijo) coincide y no está vacía."""
    a, b = a.fillna("").to_numpy(), b.fillna("").to_numpy()
    return (a == b) & (a != "")


def enlazar_por_id(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Paso 1 y 2: busca el `id` de cada unidad de `a` en toda la edición `b`.

    Returns:
        Una fila por unidad de `a`, en el mismo orden, con `enlazado_id`, `dist_m`, `sim`,
        `mismo_rs`, `lat_b`, `lon_b`, `nombre_norm_b` y `codigo_act_b`.
    """
    pa, pb = _preparar(a), _preparar(b).drop_duplicates("id")
    m = pa.merge(pb, on="id", how="left", suffixes=("", "_b"), validate="many_to_one")
    enl = m["lat_b"].notna()
    out = pd.DataFrame({"id": m["id"], "enlazado_id": enl.to_numpy()})
    out["dist_m"] = np.where(
        enl, geo.haversine_m(m["lat"], m["lon"], m["lat_b"], m["lon_b"]), np.nan
    )
    out["sim"] = np.where(enl, similitud(m["nombre_norm"], m["nombre_norm_b"].fillna("")), np.nan)
    out["mismo_rs"] = enl.to_numpy() & mismo_rs(m["rs_norm"], m["rs_norm_b"])
    out["lat_b"], out["lon_b"] = m["lat_b"], m["lon_b"]
    out["nombre_norm_b"] = m["nombre_norm_b"]
    out["codigo_act_b"] = m.get("codigo_act_b")
    return out.set_index(a.index)


def radio_empirico(pares: pd.DataFrame, s: float = S_ESTRELLA, q: float = CUANTIL_R) -> float:
    """Paso 3: r* = cuantil `q` del desplazamiento de los pares por `id` confiables.

    Un par es confiable si su similitud es ≥ s o si tiene la misma razón social.
    """
    confiable = pares["enlazado_id"] & ((pares["sim"] >= s) | pares["mismo_rs"])
    return float(np.quantile(pares.loc[confiable, "dist_m"], q))


def rescatar(
    perdidos: pd.DataFrame, nuevos: pd.DataFrame, r: float, s: float = S_ESTRELLA
) -> pd.DataFrame:
    """Paso 4: para cada unidad cuyo `id` se perdió, busca un `id` nuevo a r o menos con el mismo negocio.

    Se acepta el candidato si su similitud es ≥ s o si tiene la misma razón social. Si hay varios,
    gana el de mayor similitud y, a igual similitud, el más cercano.

    Args:
        perdidos: unidades de t0 sin enlace por `id` (con `nom_estab`, `raz_social`, `lat`, `lon`).
        nuevos: unidades de la edición final cuyo `id` no existía en la edición de t0.
        r: radio de búsqueda en metros (r*).
        s: similitud mínima.
    """
    pp, pn = _preparar(perdidos), _preparar(nuevos).reset_index(drop=True)
    out = pd.DataFrame(
        index=perdidos.index,
        data={"rescatado": False, "dist_rescate": np.nan, "sim_rescate": np.nan},
    )
    if len(pp) == 0 or len(pn) == 0:
        return out
    tree = geo.arbol(pn["lat"], pn["lon"])
    ind, dist = geo.vecinos_en_radio(tree, pp["lat"], pp["lon"], r)
    for k, (idx, dd) in enumerate(zip(ind, dist, strict=True)):
        if len(idx) == 0:
            continue
        cand = pn.iloc[idx]
        sims = similitud(pd.Series([pp["nombre_norm"].iat[k]] * len(idx)), cand["nombre_norm"])
        rs = mismo_rs(pd.Series([pp["rs_norm"].iat[k]] * len(idx)), cand["rs_norm"])
        ok = (sims >= s) | rs
        if not ok.any():
            continue
        orden = np.lexsort((dd[ok], -sims[ok]))[0]
        out.iloc[k] = [True, float(dd[ok][orden]), float(sims[ok][orden])]
    return out.astype({"rescatado": bool})


def hay_cafeteria_cerca(
    a: pd.DataFrame, cafeterias: pd.DataFrame, radio_m: float = RADIO_SITIO_M
) -> np.ndarray:
    """Para `y_sitio`: ¿hay alguna unidad de `cafeterias` a `radio_m` o menos de cada punto de `a`?"""
    if len(cafeterias) == 0:
        return np.zeros(len(a), dtype=bool)
    tree = geo.arbol(cafeterias["lat"], cafeterias["lon"])
    ind, _ = geo.vecinos_en_radio(tree, a["lat"], a["lon"], radio_m)
    return np.array([len(i) > 0 for i in ind], dtype=bool)


def etiquetar(
    a: pd.DataFrame,
    b: pd.DataFrame,
    ids_t0: set[str],
    r: float | None = None,
    s: float = S_ESTRELLA,
) -> tuple[pd.DataFrame, float]:
    """Pasos 1 a 5 y las tres etiquetas de supervivencia (1 = sobrevivió).

    Args:
        a: la cohorte en t0 (con `id`, `nom_estab`, `raz_social`, `lat`, `lon`).
        b: la edición final completa, todas las clases (con además `codigo_act` y `tipo_unidad`).
        ids_t0: todos los `id` de la edición de t0, en cualquier clase. Un `id` de `b` es "nuevo"
            si no está aquí.
        r: radio de enlace. Si es None se estima con `radio_empirico` (Paso 3).
        s: similitud mínima.

    Returns:
        La tabla de enlace y etiquetas (mismo índice que `a`) y el r usado. Columnas:

        - `y_id`: el `id` está en `b` a r o menos.
        - `y_enlace_rs` / `y_enlace_rc`: `y_id` más el rescate, con los posibles reemplazos
          tratados como supervivencia (`rs`) o como cierre (`rc`). La regla se decide con la auditoría.
        - `y_sitio`: hay una cafetería fija (clase 722515) a 70 m o menos en `b`.
        - `estrato`: E1, E2a (posible reemplazo), E2b, E3 (rescatada) o E4 (sin enlace).
    """
    pares = enlazar_por_id(a, b)
    if r is None:
        r = radio_empirico(pares, s)
    out = pares.copy()
    out["y_id"] = out["enlazado_id"] & (out["dist_m"] <= r)

    perdidos = ~out["enlazado_id"]
    nuevos = b[~b["id"].isin(ids_t0)]
    resc = rescatar(a[perdidos], nuevos, r, s)
    out = out.join(resc)
    out["rescatado"] = out["rescatado"].fillna(False).astype(bool)

    confiable = out["enlazado_id"] & ((out["sim"] >= s) | out["mismo_rs"])
    out["posible_reemplazo"] = (
        out["enlazado_id"] & (out["sim"] < UMBRAL_REEMPLAZO) & ~out["mismo_rs"]
    )
    out["y_enlace_rs"] = out["y_id"] | out["rescatado"]
    out["y_enlace_rc"] = (out["y_id"] & ~out["posible_reemplazo"]) | out["rescatado"]
    fijas = b[(b["codigo_act"] == "722515") & (b["tipo_unidad"] == "Fijo")]
    out["y_sitio"] = hay_cafeteria_cerca(a, fijas)

    estrato = np.select(
        [confiable, out["posible_reemplazo"], out["enlazado_id"], out["rescatado"]],
        ["E1", "E2a", "E2b", "E3"],
        default="E4",
    )
    out["estrato"] = pd.Categorical(estrato, categories=["E1", "E2a", "E2b", "E3", "E4"])
    for c in ("y_id", "y_enlace_rs", "y_enlace_rc", "y_sitio"):
        out[c] = out[c].astype(int)
    return out, r
