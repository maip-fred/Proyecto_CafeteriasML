"""Selección de cohortes: el embudo de la cohorte A (PLAN.md §7.1).

La cohorte A son las cafeterías independientes (clase 722515, unidad fija, no cadena) que
aparecen en el DENUE 11/2020, no estaban en el DENUE 2015 en ninguna clase y se incorporaron
entre 2016-01 y 2019-11. Es decir, abrieron entre el levantamiento de 2014 y el de 2019 y
seguían abiertas en 2019 (truncamiento: las que abrieron y cerraron antes nunca se observan).
"""

import pandas as pd

from cafes import config, denue, geo, nombres

CLASE = "722515"
ALTA_MIN, ALTA_MAX = pd.Period("2016-01", "M"), pd.Period("2019-11", "M")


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
