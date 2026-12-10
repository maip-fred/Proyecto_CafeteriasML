"""Auditoría de fugas de cada variable de la matriz X (PLAN.md §10.3).

De cada variable: cuándo se mide, si ya existía en t0, si un inversionista la tiene hoy y qué prueba
automática lo garantiza.

`tabla()` arma `reports/tablas/auditoria_fugas.csv`, una fila por variable del diccionario. Además de
las pruebas, `04_variables` §9 hace tres comprobaciones con datos:

- **Bajas posteriores a t0.** La edición 11/2020 ya no trae negocios que estaban en el directorio en
  t0 (en 11/2019, la edición publicada antes de t0) y salieron durante 2020. Esa salida es
  información posterior a t0. `universo_con_bajas()` los devuelve al universo y `comparar()` mide
  cuánto cambia cada variable y su AUC.
- **El registro de la propia cafetería** (estrato, teléfono, correo, web, nombre) es el de 11/2020;
  `registro_previo()` pone el de 11/2019 para compararlo.
- **Estaciones dudosas.** `estaciones_alternativas()` invierte las dos decisiones con menos respaldo:
  quita las estaciones inferidas y agrega las que no tienen fuente.

Y una alarma: el AUC de cada variable **sola** contra las cuatro etiquetas candidatas
(`auc_univariada()`). Una variable que casi predice sola la etiqueta es la señal clásica de una
fuga (el caso `solicitó_baja` del curso). El umbral es el del aviso de fuga de la §11 (AUC > 0.85),
en las dos direcciones. Es solo una alarma: no se usa para elegir variables.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from cafes import config, variables

UMBRAL_AUC = 0.85
"""Aviso de fuga de la §11, aplicado aquí a cada variable sola: AUC ≥ 0.85 o ≤ 0.15."""

CAMPOS_PROPIOS = ("per_ocu", "tiene_tel", "tiene_correo", "tiene_web", "nom_estab")
"""Campos del registro de la propia cafetería de los que salen sus variables."""

COMPROBACIONES = {
    "bajas": "Se devuelven al universo los negocios de 11/2019 que ya no están en 11/2020",
    "registro": "Se usa el registro de 11/2019 de la propia cafetería (las que estaban)",
    "estaciones": "Sin las estaciones inferidas (La Merced) y con las 2 que no tienen fuente",
    "": "—",
}
"""Clave → descripción de la comprobación con datos de cada variable."""

_ANILLOS = "test_250_metros_exactos_van_al_primer_anillo"
_POSTERIORES = "test_x_no_cambia_con_establecimientos_posteriores_a_t0"
_COLUMNAS = "test_x_solo_trae_las_columnas_del_diccionario"
_SELLADO = "test_ningun_notebook_salvo_02_y_06_toca_los_archivos_sellados"

_ENTORNO = {
    "fecha_del_dato": "DENUE 11/2020 sin las altas posteriores a 2019-12: los negocios de t0",
    "existe_en_t0": "sí",
    "disponible_hoy": "sí: el despliegue la mide igual con el DENUE 05/2025",
    "riesgo_residual": "Faltan los negocios que estaban en t0 y salieron del directorio en 2020",
    "comprobacion": "bajas",
}

REGLAS = {
    "Competencia": {**_ENTORNO, "pruebas": (_POSTERIORES, "test_competencia_y_cadenas", _ANILLOS)},
    "Cadenas": {**_ENTORNO, "pruebas": (_POSTERIORES, "test_competencia_y_cadenas", _ANILLOS)},
    "Demanda": {
        **_ENTORNO,
        "pruebas": (_POSTERIORES, "test_demanda", "test_familias_por_prefijo", _ANILLOS),
    },
    "Historia": {
        **_ENTORNO,
        "fecha_del_dato": "DENUE 2015 y DENUE 11/2020 sin las altas posteriores a 2019-12",
        "disponible_hoy": "sí: el despliegue usa 11/2020 → 05/2025",
        "pruebas": (_POSTERIORES, "test_historia"),
    },
    "Del establecimiento": {
        "fecha_del_dato": "Registro de la propia cafetería en el DENUE 11/2020",
        "existe_en_t0": "sí: el registro describe a la cafetería en t0",
        "disponible_hoy": "no aplica: el despliegue fija el perfil típico (§10.2)",
        "riesgo_residual": "El INEGI pudo corregir el registro durante 2020",
        "comprobacion": "registro",
        "pruebas": ("test_del_establecimiento",),
    },
    "Geografía": {
        "fecha_del_dato": "Clave de la alcaldía del registro",
        "existe_en_t0": "sí: no cambia con el tiempo",
        "disponible_hoy": "sí",
        "riesgo_residual": "Ninguno",
        "comprobacion": "",
        "pruebas": ("test_del_establecimiento",),
    },
    "Residente": {
        "fecha_del_dato": "Censo 2020 por AGEB (levantado en marzo de 2020)",
        "existe_en_t0": "excepción declarada (§1.4.1): se levantó unos tres meses después de t0, "
        "y el anterior por AGEB es de 2010",
        "disponible_hoy": "sí: el despliegue también usa el Censo 2020",
        "riesgo_residual": "Mínimo: la población de una zona cambia despacio y no depende de que "
        "la cafetería cierre después",
        "comprobacion": "",
        "pruebas": (
            "test_conteos_y_cocientes_por_area",
            "test_una_ageb_suprimida_no_entra_en_ese_cociente",
            "test_ageb_reales",
        ),
    },
    "Movilidad": {
        "fecha_del_dato": "Estaciones abiertas en 2019 (AÑO de SEMOVI y estaciones_sin_anio.csv)",
        "existe_en_t0": "sí",
        "disponible_hoy": "sí: el despliegue usa las abiertas al 2025-05-31 (los cierres "
        "temporales se agregan en la Fase 6)",
        "riesgo_residual": "La Merced se cuenta por inferencia y 2 estaciones sin fuente no cuentan",
        "comprobacion": "estaciones",
        "pruebas": (
            "test_solo_abiertas_en_t0",
            "test_transbordo_se_cuenta_una_vez",
            "test_estaciones_reales",
        ),
    },
}
"""Familia del diccionario → la auditoría que comparten sus variables."""

AJUSTES = {
    "afluencia_metro": {
        "fecha_del_dato": "Entradas de 2019 por estación y línea (STC, tablas trimestrales)",
        "disponible_hoy": "sí: el despliegue usa 2024 del archivo diario del portal de la CDMX (la "
        "misma medida, otra publicación); una estación con 0 entradas en el año cuenta como faltante",
        "riesgo_residual": "No hay un año común para comparar las dos fuentes; los nombres de 2019 "
        "cambiaron a mitad de año (data/manual/afluencia_nombres.csv)",
    },
    "cierre_hist_500": {
        "fecha_del_dato": "Cafeterías independientes de 2015 que ya no están en 11/2020",
        "riesgo_residual": "Una cafetería de 2015 que salió del directorio durante 2020 cuenta "
        "como cerrada aunque en t0 siguiera abierta. No usa la etiqueta de la cohorte: son otras "
        "cafeterías, porque las de la cohorte no estaban en 2015",
    },
    "multi_unidad": {
        "fecha_del_dato": "Razón social de la cafetería y de las demás unidades de t0 (11/2020)",
        "riesgo_residual": "Las otras unidades de su razón social que salieron del directorio "
        "en 2020 ya no se cuentan",
        "comprobacion": "bajas",
        "pruebas": ("test_del_establecimiento", _POSTERIORES),
    },
}
"""Las variables cuya auditoría difiere de la de su familia."""


def ids_edicion(edicion: str) -> pd.Series:
    """Todos los `id` de una edición del DENUE (de `data/interim`), sin filtrar."""
    return pd.read_parquet(config.INTERIM / f"denue_{edicion}.parquet", columns=["id"])["id"]


def universo_con_bajas(t0: pd.DataFrame, previa: pd.DataFrame, ids_t0) -> pd.DataFrame:
    """El universo de t0 más los negocios de la edición previa que ya no están en la de t0.

    Args:
        t0: `variables.preparar_universo(edición de t0, hasta=t0)`.
        previa: `variables.preparar_universo(edición publicada antes de t0)`; 11/2019 para A.
        ids_t0: todos los `id` de la edición de t0 sin filtrar (`ids_edicion`). Así no se
            duplica un negocio que sigue en el directorio con otra clase o con otra coordenada.

    Returns:
        El universo con las bajas, con las cadenas marcadas de nuevo (las marcas se cuentan dentro
        del universo).
    """
    bajas = previa[~previa["id"].isin(set(ids_t0))]
    u = pd.concat([t0, bajas[t0.columns]], ignore_index=True)
    return variables.marcar_cadenas_universo(u)


def registro_previo(
    puntos: pd.DataFrame, previa: pd.DataFrame, campos: tuple[str, ...] = CAMPOS_PROPIOS
) -> pd.DataFrame:
    """Los puntos con los `campos` de su registro en la edición previa (los que aparecen en ella)."""
    p = puntos.copy()
    prev = previa.drop_duplicates("id").set_index("id")
    esta = p["id"].isin(prev.index)
    if not esta.any():
        return p
    for c in campos:
        p.loc[esta, c] = p.loc[esta, "id"].map(prev[c]).to_numpy()
    return p


def estaciones_alternativas(estaciones: pd.DataFrame, abiertas: pd.DataFrame) -> pd.DataFrame:
    """Las abiertas en t0 sin las estaciones inferidas y con las que no tienen fuente verificada.

    Las inferidas son las filas de `estaciones_sin_anio.csv` cuya nota empieza con "Inferida".
    """
    man = pd.read_csv(config.MANUAL / "estaciones_sin_anio.csv", dtype=str)
    man["linea"] = man["linea"].str.zfill(2)
    clave = ["sistema", "linea", "nombre"]
    inferidas = man.loc[man["nota"].fillna("").str.startswith("Inferida"), clave]
    es_inferida = abiertas[clave].merge(inferidas, how="left", indicator=True)["_merge"].eq("both")
    sin_fuente = estaciones[estaciones["regla_t0_a"] == "sin verificar"]
    return pd.concat([abiertas[~es_inferida.to_numpy()], sin_fuente], ignore_index=True)


def auc_univariada(X: pd.DataFrame, Y: pd.DataFrame) -> pd.DataFrame:  # noqa: N803
    """AUC de cada variable numérica sola contra cada etiqueta.

    Args:
        X: variables (las no numéricas, como `id`, `subtipo` o `alcaldia`, no entran).
        Y: una columna 0/1 por etiqueta, con el mismo índice que X.

    Returns:
        Filas: variables; columnas: etiquetas. Cada AUC usa las filas donde la variable no está
        vacía. 0.5 es no saber nada; 1 (o 0) es predecir perfecto con la variable sola.
    """
    num = X.select_dtypes("number")
    out = {}
    for v in num.columns:
        ok = num[v].notna()
        out[v] = {e: roc_auc_score(Y.loc[ok, e], num.loc[ok, v]) for e in Y.columns}
    return pd.DataFrame(out).T


def alarma(auc: pd.DataFrame, umbral: float = UMBRAL_AUC) -> pd.Series:
    """True si la variable pasa el aviso de fuga con alguna etiqueta: AUC ≥ umbral o ≤ 1 − umbral."""
    return (auc - 0.5).abs().max(axis=1) >= umbral - 0.5


def comparar(base: pd.DataFrame, otra: pd.DataFrame, Y: pd.DataFrame) -> pd.DataFrame:  # noqa: N803
    """Cuánto cambia cada variable entre dos versiones de X, y cuánto cambia su AUC.

    Args:
        base: la X de siempre.
        otra: la X de la comprobación, con el mismo índice; se comparan sus columnas en común.
        Y: las etiquetas, como en `auc_univariada`.

    Returns:
        Por variable: `cambia` (fracción de puntos con otro valor), `spearman` (correlación de
        rangos entre las dos versiones) y `dauc_max` (el mayor |ΔAUC| entre las etiquetas). Las
        dos últimas quedan vacías en las variables no numéricas.
    """
    cols = [c for c in base.columns if c in otra.columns and c != "id"]
    a_auc = auc_univariada(base[cols], Y)
    b_auc = auc_univariada(otra[cols], Y)
    filas = {}
    for c in cols:
        a, b = base[c], otra[c]
        if c in a_auc.index:
            a, b = a.astype(float), b.astype(float)
            cambia = ~np.isclose(a, b, equal_nan=True)
            ok = a.notna() & b.notna()
            rho = a[ok].rank().corr(b[ok].rank()) if cambia.any() else 1.0
            dauc = float((a_auc.loc[c] - b_auc.loc[c]).abs().max())
        else:
            cambia, rho, dauc = (a.astype(str) != b.astype(str)).to_numpy(), np.nan, np.nan
        filas[c] = {"cambia": float(np.mean(cambia)), "spearman": rho, "dauc_max": dauc}
    return pd.DataFrame(filas).T


def regla(variable: str, familia: str) -> dict:
    """La auditoría de una variable: la de su familia (`REGLAS`) con sus ajustes (`AJUSTES`)."""
    return {**REGLAS[familia], **AJUSTES.get(variable, {})}


def tabla(
    dic: pd.DataFrame, comprobaciones: dict[str, pd.DataFrame], auc: pd.DataFrame
) -> pd.DataFrame:
    """La tabla de auditoría de fugas (§10.3), una fila por variable del diccionario.

    Args:
        dic: `variables.diccionario()`.
        comprobaciones: clave de `COMPROBACIONES` → resultado de `comparar()`.
        auc: `auc_univariada()` de la X del entrenamiento.

    Returns:
        variable, familia, fuente, fecha_del_dato, existe_en_t0, disponible_hoy, riesgo_residual,
        comprobacion, cambia, spearman, dauc_max, auc_min, auc_max, alarma_auc y pruebas (los
        nombres de las pruebas de `tests/`, separados por "; ").
    """
    filas = []
    for _, d in dic.iterrows():
        v = d["variable"]
        r = regla(v, d["familia"])
        comp = comprobaciones.get(r["comprobacion"])
        medido = comp.loc[v] if comp is not None and v in comp.index else None
        en_auc = v in auc.index
        filas.append(
            {
                "variable": v,
                "familia": d["familia"],
                "fuente": d["fuente_cohorte_a"],
                "fecha_del_dato": r["fecha_del_dato"],
                "existe_en_t0": r["existe_en_t0"],
                "disponible_hoy": r["disponible_hoy"],
                "riesgo_residual": r["riesgo_residual"],
                "comprobacion": COMPROBACIONES[r["comprobacion"]],
                "cambia": medido["cambia"] if medido is not None else np.nan,
                "spearman": medido["spearman"] if medido is not None else np.nan,
                "dauc_max": medido["dauc_max"] if medido is not None else np.nan,
                "auc_min": auc.loc[v].min() if en_auc else np.nan,
                "auc_max": auc.loc[v].max() if en_auc else np.nan,
                "alarma_auc": ("sí" if alarma(auc.loc[[v]]).iat[0] else "no")
                if en_auc
                else "no aplica",
                "pruebas": "; ".join((*r["pruebas"], _COLUMNAS, _SELLADO)),
            }
        )
    return pd.DataFrame(filas)


def pruebas_existentes(carpeta: Path = config.RAIZ / "tests") -> set[str]:
    """Los nombres de todas las funciones `test_…` de `tests/`."""
    nombres = set()
    for f in carpeta.glob("test_*.py"):
        for linea in f.read_text(encoding="utf-8").splitlines():
            if linea.startswith("def test_"):
                nombres.add(linea.removeprefix("def ").split("(")[0])
    return nombres
