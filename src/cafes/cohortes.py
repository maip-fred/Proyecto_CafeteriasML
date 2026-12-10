"""Selección de cohortes: el embudo de la cohorte A (PLAN.md §7.1) y el de la B [Nv2] (§7.5).

La cohorte A son las cafeterías independientes (clase 722515, unidad fija, no cadena) que
aparecen en el DENUE 11/2020, no estaban en el DENUE 2015 en ninguna clase y se incorporaron
entre 2016-01 y 2019-11. Es decir, abrieron entre el levantamiento de 2014 y el de 2019 y
seguían abiertas en 2019 (truncamiento: las que abrieron y cerraron antes nunca se observan).
"""

import pandas as pd

from cafes import config, denue, geo, nombres

CLASE = "722515"
ALTA_MIN, ALTA_MAX = pd.Period("2016-01", "M"), pd.Period("2019-11", "M")
ALTA_MIN_B, ALTA_MAX_B = pd.Period("2010-08", "M"), pd.Period("2014-12", "M")
"""Cohorte B [Nv2]: alta posterior a julio de 2010 (2010-07 es la censura de "ya existía") y hasta su
t0, 2014-12-31 (PLAN.md §7.5)."""


def ids_edicion(edicion: str) -> set[str]:
    """Todos los `id` de una edición (cualquier clase), desde `data/interim` si existe."""
    ruta = config.INTERIM / f"denue_{edicion}.parquet"
    if ruta.exists():
        return set(pd.read_parquet(ruta, columns=["id"])["id"].dropna())
    return set(denue.leer_edicion(edicion)["id"].dropna())


def cargar_revisadas() -> pd.DataFrame | None:
    """Lee `cadenas_revisadas.csv` si tiene filas."""
    ruta = config.MANUAL / "cadenas_revisadas.csv"
    if not ruta.exists():
        return None
    df = pd.read_csv(ruta, dtype=str)
    return df if len(df) else None


def embudo_cohorte_a(
    t0: pd.DataFrame, ids_2015: set[str]
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Aplica los filtros de la §7.1 en orden y cuenta cuántas quedan en cada paso.

    Args:
        t0: el DENUE 11/2020 completo, leído con `con_pii=True` (la razón social solo se usa
            para detectar cadenas y no sale de esta función).
        ids_2015: todos los `id` del DENUE 2015.

    Returns:
        - La cohorte A (sin razón social ni datos de contacto).
        - La tabla del embudo (paso, descripción, quedan).
        - Las cafeterías de la clase con su marca normalizada y su marca de cadena (sin razón social),
          para revisar las cadenas.
    """
    pasos = []
    c = t0[t0["codigo_act"] == CLASE].copy()
    pasos.append(("1", "Clase 722515 en el DENUE 11/2020", len(c)))

    cad = nombres.marcar_cadenas(c, nombres.cargar_genericos(), revisadas=cargar_revisadas())
    c = c.join(cad)
    clase_completa = c[["nombre_norm", "es_cadena", "motivo_cadena", "tipo_unidad"]].copy()

    c = c[c["tipo_unidad"] == "Fijo"]
    pasos.append(("2", "Unidad fija (sin semifijos)", len(c)))
    c = c[geo.dentro_cdmx(c["lat"], c["lon"])]
    pasos.append(("3", "Coordenadas dentro del contorno de la CDMX", len(c)))
    c = c[~c["es_cadena"]]
    pasos.append(("4", "No es cadena (§7.2)", len(c)))
    c = c[~c["id"].isin(ids_2015)]
    pasos.append(("5", "Entrante: su id no está en el DENUE 2015", len(c)))
    en_ventana = c["fecha_alta"].between(ALTA_MIN, ALTA_MAX)
    fuera = c[~en_ventana]
    c = c[en_ventana]
    pasos.append(("6", "fecha_alta entre 2016-01 y 2019-11", len(c)))

    embudo = pd.DataFrame(pasos, columns=["paso", "filtro", "quedan"])
    embudo["se_quitan"] = (-embudo["quedan"].diff()).fillna(0).astype(int)
    fuera_ventana = (
        fuera["fecha_alta"]
        .astype(str)
        .value_counts()
        .rename_axis("fecha_alta")
        .reset_index(name="n")
    )
    embudo.attrs["fuera_de_ventana"] = fuera_ventana

    cohorte = c.drop(columns=[x for x in denue.COLUMNAS_PII if x in c.columns]).reset_index(
        drop=True
    )
    return cohorte, embudo, clase_completa


def embudo_cohorte_b(t0: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """El embudo de la cohorte B [Nv2] (PLAN.md §7.5), con los mismos filtros que la A.

    Las cafeterías independientes fijas del DENUE 2015 que se incorporaron después de julio de 2010:
    el DENUE 2010 no tiene `id` comparables, así que "entrante" se define por `fecha_alta` (en 2015,
    2010-07 quiere decir "ya existía en 2010"). Su etiqueta no se audita (limitación declarada).

    Args:
        t0: el DENUE 2015 completo, leído con `con_pii=True` (la razón social solo marca cadenas).

    Returns:
        La cohorte B (sin razón social ni contacto) y la tabla del embudo.
    """
    pasos = []
    c = t0[t0["codigo_act"] == CLASE].copy()
    pasos.append(("1", "Clase 722515 en el DENUE 2015", len(c)))
    c = c.join(nombres.marcar_cadenas(c, nombres.cargar_genericos(), revisadas=cargar_revisadas()))
    c = c[c["tipo_unidad"] == "Fijo"]
    pasos.append(("2", "Unidad fija (sin semifijos)", len(c)))
    c = c[geo.dentro_cdmx(c["lat"], c["lon"])]
    pasos.append(("3", "Coordenadas dentro del contorno de la CDMX", len(c)))
    c = c[~c["es_cadena"]]
    pasos.append(("4", "No es cadena (§7.2, con las marcas de 2015)", len(c)))
    c = c[c["fecha_alta"].between(ALTA_MIN_B, ALTA_MAX_B)]
    pasos.append(("5", "Entrante: fecha_alta entre 2010-08 y 2014-12", len(c)))
    embudo = pd.DataFrame(pasos, columns=["paso", "filtro", "quedan"])
    embudo["se_quitan"] = (-embudo["quedan"].diff()).fillna(0).astype(int)
    cohorte = c.drop(columns=[x for x in denue.COLUMNAS_PII if x in c.columns]).reset_index(
        drop=True
    )
    return cohorte, embudo


CENSURA_ALTA = pd.Period("2010-07", "M")
"""En las ediciones del DENUE, `fecha_alta` = 2010-07 quiere decir "ya estaba en el censo de 2010"."""


def cohorte_completa(t0: pd.DataFrame) -> pd.DataFrame:
    """La cohorte completa (PLAN.md §12.5, análisis secundario): nuevas **y viejas**.

    Las cafeterías independientes fijas del DENUE 11/2020 dentro de la CDMX, con los filtros 1 a 4
    de la cohorte A, que ya estaban en t0 (alta hasta 2019-11). Su antigüedad en t0 se mide en meses
    desde `fecha_alta`; con la censura de 2010-07, la de las más viejas es una cota inferior.

    Args:
        t0: el DENUE 11/2020 completo, leído con `con_pii=True` (la razón social solo marca cadenas).

    Returns:
        La cohorte sin razón social ni contacto, con `antiguedad_meses` y `alta_censurada`.
    """
    c = t0[t0["codigo_act"] == CLASE].copy()
    c = c.join(nombres.marcar_cadenas(c, nombres.cargar_genericos(), revisadas=cargar_revisadas()))
    c = c[(c["tipo_unidad"] == "Fijo")]
    c = c[geo.dentro_cdmx(c["lat"], c["lon"])]
    c = c[~c["es_cadena"] & (c["fecha_alta"] <= ALTA_MAX)].copy()
    fin = pd.Period("2019-12", "M")
    c["antiguedad_meses"] = [(fin - f).n for f in c["fecha_alta"]]
    c["alta_censurada"] = (c["fecha_alta"] == CENSURA_ALTA).astype(int)
    return c.drop(columns=[x for x in denue.COLUMNAS_PII if x in c.columns]).reset_index(drop=True)
