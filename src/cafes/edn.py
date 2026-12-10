"""Validación externa con el EDN y la esperanza de vida de los negocios del INEGI [Nv2] (PLAN.md §12.6).

La tasa de cierre de cada cohorte se anualiza con su horizonte real, suponiendo un riesgo
constante: 1 − (supervivencia)^(12 / meses). Los meses del EDN son los que publica el INEGI (49 y
27, contados desde los Censos Económicos 2019; @inegi_edn2023, nota técnica). Se compara con tres
referencias del INEGI:

- **EDN 2023** [@inegi_edn2023]: entre mayo de 2019 y mayo de 2023 (49 meses) murió el 32.19% de
  los establecimientos micro, pequeños y medianos de servicios privados no financieros del país.
  Es nacional: esa edición ya no da resultados por entidad.
- **EDN 2021** [@inegi_edn2021, láminas 20 y 21]: en la CDMX, entre mayo de 2019 y julio de 2021
  (27 meses, en plena pandemia), murió el 23.9% de los establecimientos formales y el 32.3% de los
  informales.
- **Esperanza de vida de los negocios** [@inegi_evn2015]: en servicios privados no financieros, la
  esperanza de vida al nacer es de 8.0 años, que con riesgo constante equivale a 1 − e^(−1/8) al año.

Las referencias cuentan negocios de **todas las edades**, y los viejos mueren menos; las cohortes
son de negocios de 0 a 4 años en t0. Se espera que la cohorte cierre más rápido que el EDN y más
despacio que un negocio en su primer año (64% lo sobrevive, @inegi_evn2015). Una cohorte fuera de
ese rango obligaría a revisar el enlace.
"""

import numpy as np
import pandas as pd

from cafes import calidad

EDICION_ETIQUETA_A = "2025_05"
"""La edición contra la que se mide la etiqueta de la cohorte A (PLAN.md §1.4.1)."""

REFERENCIAS = pd.DataFrame(
    [
        {
            "referencia": "EDN 2023: servicios privados no financieros, nacional",
            "periodo": "2019-05 a 2023-05",
            "meses": 49,
            "cierre": 0.3219,
            "cita": "inegi_edn2023",
        },
        {
            "referencia": "EDN 2021: CDMX, establecimientos formales",
            "periodo": "2019-05 a 2021-07",
            "meses": 27,
            "cierre": 0.239,
            "cita": "inegi_edn2021",
        },
        {
            "referencia": "EDN 2021: CDMX, establecimientos informales",
            "periodo": "2019-05 a 2021-07",
            "meses": 27,
            "cierre": 0.323,
            "cita": "inegi_edn2021",
        },
        {
            "referencia": "Esperanza de vida al nacer: 8.0 años, servicios (riesgo constante)",
            "periodo": "2015",
            "meses": 12,
            "cierre": float(1 - np.exp(-1 / 8.0)),
            "cita": "inegi_evn2015",
        },
        {
            "referencia": "Primer año de vida: 64% sobrevive, servicios",
            "periodo": "2015",
            "meses": 12,
            "cierre": 0.36,
            "cita": "inegi_evn2015",
        },
    ]
)
"""Las cifras del INEGI, tal como se publicaron (proporción de muertes en el periodo)."""


def anualizar(cierre, meses) -> np.ndarray:
    """La tasa anual de cierre con riesgo constante: 1 − (1 − cierre)^(12 / meses)."""
    cierre, meses = np.asarray(cierre, dtype=float), np.asarray(meses, dtype=float)
    return 1 - (1 - cierre) ** (12 / meses)


def meses_entre(edicion_t0: str, edicion_etiqueta: str) -> int:
    """Los meses entre la edición de t0 de una cohorte y la de su etiqueta."""
    return (calidad.fecha_edicion(edicion_etiqueta) - calidad.fecha_edicion(edicion_t0)).n


def tabla(cohortes: pd.DataFrame) -> pd.DataFrame:
    """Las cohortes y las referencias, con la tasa anualizada y el cociente contra el EDN 2023.

    Args:
        cohortes: una fila por cohorte con `referencia`, `periodo`, `meses`, `cierre` y `n`.

    Returns:
        Todas las filas, con `tipo` (cohorte o INEGI), `cierre_anual` y `veces_edn2023`.
    """
    t = pd.concat(
        [cohortes.assign(tipo="cohorte", cita=""), REFERENCIAS.assign(tipo="INEGI")],
        ignore_index=True,
    )
    t["cierre_anual"] = anualizar(t["cierre"], t["meses"])
    base = float(t.loc[t["cita"] == "inegi_edn2023", "cierre_anual"].iloc[0])
    t["veces_edn2023"] = t["cierre_anual"] / base
    return t[
        [
            "tipo",
            "referencia",
            "periodo",
            "meses",
            "n",
            "cierre",
            "cierre_anual",
            "veces_edn2023",
            "cita",
        ]
    ]


def dentro_del_rango(t: pd.DataFrame) -> pd.Series:
    """Si cada cohorte queda entre el EDN 2023 (todas las edades) y el primer año de vida."""
    lo = float(t.loc[t["cita"] == "inegi_edn2023", "cierre_anual"].iloc[0])
    hi = float(t.loc[t["referencia"].str.startswith("Primer año"), "cierre_anual"].iloc[0])
    c = t[t["tipo"] == "cohorte"]
    return pd.Series(c["cierre_anual"].between(lo, hi).to_numpy(), index=c["referencia"])


def fila_cohorte(nombre: str, edicion_t0: str, edicion_etiqueta: str, y) -> dict:
    """Una fila de cohorte para `tabla()`: su cierre observado y su horizonte en meses."""
    y = np.asarray(y, dtype=int)
    return {
        "referencia": nombre,
        "periodo": f"{calidad.fecha_edicion(edicion_t0)} a {calidad.fecha_edicion(edicion_etiqueta)}",
        "meses": meses_entre(edicion_t0, edicion_etiqueta),
        "cierre": float(1 - y.mean()),
        "n": len(y),
    }
