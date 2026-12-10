"""Variables del DENUE (PLAN.md §9.4 y §10.2). Ninguna usa la etiqueta.

Familias: competencia, cadenas, demanda (incluida la población diurna), historia de la zona y las
del propio establecimiento. El Censo (`censo`) y la movilidad (`movilidad`) se juntan con estas en
`matriz.construir()`, que es lo que usan el entrenamiento, el test y la malla.

Reglas (§10.2):

- Todo se mide en la edición de t0 (A: 11/2020; despliegue: 05/2025), con distancias haversine.
- Anillos de 0–250, 250–500 y 500–1000 m (`_a1`, `_a2`, `_a3`); "a 500 m o menos" incluye el borde.
- La propia cafetería **no** se cuenta.
- Los conteos de cafeterías usan solo unidades fijas; los semifijos van en `semifijos_500`.
- El universo excluye los establecimientos con coordenadas fuera de la CDMX (decisión de limpieza
  de `03_eda_calidad`), como el punto del Pacífico de 11/2020.
- **Nada posterior a t0:** la edición de t0 de la cohorte A (11/2020) incluye negocios que entraron
  al directorio en 2020, después de la fecha t0 (2019-12-31). `hasta_t0()` los quita del universo,
  para que la matriz X no cambie si aparecen establecimientos posteriores a t0.

Uso:

    t0 = preparar_universo("2020_11", hasta="2019-12-31")  # config.T0["A"]; razón social solo en memoria
    anterior = preparar_universo("2015")
    X = construir_variables(puntos, t0, anterior, anios)
"""

import numpy as np
import pandas as pd

from cafes import cohortes, denue, enlace, geo, nombres

ANILLOS = (250.0, 500.0, 1000.0)
"""Límites superiores de los anillos _a1, _a2 y _a3 (metros)."""

FAMILIAS = {
    "oficinas": (("51", "52", "53", "54", "55", "56", "931"), ()),
    "educ": (("611",), ("6113",)),
    "univ": (("6113",), ()),
    "salud": (("621", "622"), ()),
    "gimnasios": (("71394",), ()),
    "comercio": (("46",), ()),
    "restaurantes": (("7225", "7224"), ("722515",)),
    "hoteles": (("7211",), ()),
}
"""Familia de demanda → (prefijos SCIAN que entran, prefijos que se excluyen). Son prefijos amplios:
los cambios del SCIAN 2023 vistos en 05/2025 (931410 → 931411/931412; 511 → 513; 515 → 516) caen
dentro de las mismas familias."""

DICCIONARIO = {
    "comp_indep_a1": ("Cafeterías independientes fijas (722515, no cadena) a 0–250 m", "conteo"),
    "comp_indep_a2": ("Cafeterías independientes fijas a 250–500 m", "conteo"),
    "comp_indep_a3": ("Cafeterías independientes fijas a 500–1000 m", "conteo"),
    "dist_indep": ("Distancia a la cafetería independiente fija más cercana", "metros"),
    "semifijos_500": ("Unidades semifijas de la 722515 a 500 m o menos", "conteo"),
    "cadenas_a1": ("Cafeterías de cadena fijas a 0–250 m", "conteo"),
    "cadenas_a2": ("Cafeterías de cadena fijas a 250–500 m", "conteo"),
    "cadenas_a3": ("Cafeterías de cadena fijas a 500–1000 m", "conteo"),
    "dist_cadena": ("Distancia a la cafetería de cadena fija más cercana", "metros"),
    "cadena_250": ("1 si hay una cafetería de cadena fija a 250 m o menos", "0/1"),
    **{
        f"{f}_a{k}": (f"Establecimientos de la familia «{f}» en el anillo {k}", "conteo")
        for f in FAMILIAS
        for k in (1, 2, 3)
    },
    "oficinas_pd_500": (
        "Personal ocupado (marca de clase) de oficinas a 500 m o menos",
        "personas",
    ),
    "pob_diurna_500": (
        "Personal ocupado (marca de clase) de todos los establecimientos a 500 m o menos",
        "personas",
    ),
    "delta_estab_500": (
        "Cambio anualizado de log(1 + establecimientos a 500 m) entre la edición anterior y t0",
        "log por año",
    ),
    "cierre_hist_500": (
        "Tasa de cierre (por id) de las cafeterías independientes fijas de la edición anterior a 500 m o menos",
        "proporción",
    ),
    "estrato": ("Estrato de personal ocupado, ordinal (0 = 0 a 5 personas)", "ordinal"),
    "tiene_tel": ("Registró teléfono", "0/1"),
    "tiene_correo": ("Registró correo electrónico", "0/1"),
    "tiene_web": ("Registró página web", "0/1"),
    "subtipo": (
        "Subtipo por nombre: café, nevería o paletería, jugos, fuente de sodas u otro",
        "categoría",
    ),
    "multi_unidad": ("1 si su razón social tiene 2 o más unidades en la edición de t0", "0/1"),
    "alcaldia": ("Clave de la alcaldía (se codifica one-hot en el Pipeline)", "categoría"),
}
"""Variable → (descripción, unidad). Es la base de `reports/tablas/diccionario.csv` (§9.6)."""


def en_familia(codigo: pd.Series, incluye: tuple[str, ...], excluye: tuple[str, ...]) -> np.ndarray:
    """Indica qué códigos SCIAN empiezan con algún prefijo de `incluye` y con ninguno de `excluye`."""
    c = codigo.fillna("").astype(str)
    dentro = c.str.startswith(incluye) if incluye else pd.Series(False, index=c.index)
    if excluye:
        dentro &= ~c.str.startswith(excluye)
    return dentro.to_numpy()


def hasta_t0(universo: pd.DataFrame, fecha: str) -> pd.DataFrame:
    """Quita los establecimientos con `fecha_alta` posterior al mes de `fecha` (la fecha t0).

    Los que no tienen `fecha_alta` (la edición 2010) se quedan.
    """
    mes = pd.Period(fecha[:7], freq="M")
    fa = universo["fecha_alta"]
    return universo[fa.isna() | (fa <= mes)].reset_index(drop=True)


def marcar_cadenas_universo(d: pd.DataFrame) -> pd.DataFrame:
    """Marca `es_cadena` en las cafeterías (722515) de un universo, con la regla del Gate 0 (§7.2).

    Las marcas se cuentan dentro del mismo universo: si cambia (por ejemplo, al devolverle las
    bajas en `fugas.universo_con_bajas`), hay que volver a marcar. Necesita `nom_estab`,
    `raz_social` y `codigo_act`. Devuelve una copia; las demás clases quedan con False.
    """
    d = d.copy()
    d["es_cadena"] = False
    cafe = d["codigo_act"] == cohortes.CLASE
    if not cafe.any():  # el DENUE 2010 usa SCIAN 2007: no tiene la clase 722515 (cohorte B)
        return d
    cad = nombres.marcar_cadenas(
        d[cafe], nombres.cargar_genericos(), revisadas=cohortes.cargar_revisadas()
    )
    d.loc[cafe, "es_cadena"] = cad["es_cadena"].to_numpy()
    return d


def preparar_universo(edicion: str, hasta: str | None = None) -> pd.DataFrame:
    """Todos los establecimientos de una edición dentro de la CDMX, con lo que necesitan las variables.

    Args:
        edicion: por ejemplo "2020_11".
        hasta: la fecha t0 (`config.T0`); si se da, se quita lo que entró al directorio después.

    Lee el CSV original con la razón social para marcar cadenas y `multi_unidad`; la razón social
    solo vive en memoria y no sale de aquí, salvo normalizada en `rs_norm` para `multi_unidad`.

    Returns:
        `id`, `nom_estab`, `codigo_act`, `tipo_unidad`, `lat`, `lon`, `per_ocu_medio`,
        `fecha_alta`, `es_cadena` (solo puede ser True en la 722515), `rs_norm` y `raz_social`.
    """
    d = denue.leer_edicion(edicion, con_pii=True)
    d = d[geo.dentro_cdmx(d["lat"], d["lon"])].reset_index(drop=True)
    if hasta:  # antes de marcar cadenas: una marca no cuenta unidades posteriores a t0
        d = hasta_t0(d, hasta)
    d = marcar_cadenas_universo(d)
    d["rs_norm"] = d["raz_social"].map(lambda x: nombres.normalizar(x, quitar_sufijos=True))
    cols = [
        "id",
        "nom_estab",
        "raz_social",
        "codigo_act",
        "tipo_unidad",
        "lat",
        "lon",
        "per_ocu_medio",
        "fecha_alta",
        "es_cadena",
        "rs_norm",
    ]
    return d[cols]


def _vecinos(puntos: pd.DataFrame, universo: pd.DataFrame, radio: float):
    """Vecinos de cada punto a `radio` o menos: índices en el universo y distancias, sin él mismo."""
    tree = geo.arbol(universo["lat"], universo["lon"])
    ind, dist = geo.vecinos_en_radio(tree, puntos["lat"], puntos["lon"], radio)
    uid = universo["id"].fillna("").to_numpy(dtype=object)  # el DENUE 2010 no trae `id`
    out = []
    for i, pid in enumerate(puntos["id"].to_numpy()):
        k, dk = ind[i], np.asarray(dist[i], dtype=float)
        propio = uid[k] == pid
        out.append((k[~propio], dk[~propio]))
    return out


def _distancia_minima(puntos: pd.DataFrame, ref: pd.DataFrame) -> np.ndarray:
    """Metros al establecimiento de `ref` más cercano, sin contar el propio punto."""
    if len(ref) == 0:
        return np.full(len(puntos), np.nan)
    tree = geo.arbol(ref["lat"], ref["lon"])
    k = min(2, len(ref))
    d, i = tree.query(np.radians(np.column_stack([puntos["lat"], puntos["lon"]])), k=k)
    d = d * geo.RADIO_TIERRA_M
    rid = ref["id"].to_numpy()
    propio = rid[i] == puntos["id"].to_numpy()[:, None]
    d[propio] = np.inf
    m = d.min(axis=1)
    return np.where(np.isfinite(m), m, np.nan)


def _por_anillo(vecinos, mascara: np.ndarray) -> np.ndarray:
    """Conteos por anillo (n × 3) de los vecinos que cumplen `mascara` (sobre el universo)."""
    out = np.zeros((len(vecinos), 3), dtype=int)
    for i, (k, dk) in enumerate(vecinos):
        anillo = np.searchsorted(ANILLOS, dk[mascara[k]], side="left")  # 250 exacto va al anillo 1
        out[i] = np.bincount(anillo, minlength=3)[:3]
    return out


def _suma_en_radio(vecinos, valores: np.ndarray, mascara: np.ndarray, radio: float) -> np.ndarray:
    """Suma de `valores` de los vecinos que cumplen `mascara` y están a `radio` o menos."""
    v = np.nan_to_num(valores)
    return np.array([v[k][mascara[k] & (dk <= radio)].sum() for k, dk in vecinos])


def personal_500(puntos: pd.DataFrame, t0: pd.DataFrame, valor_251: float = 300.0) -> pd.DataFrame:
    """`oficinas_pd_500` y `pob_diurna_500` con otro valor para el estrato "251 y más personas".

    Es la sensibilidad de `denue.PUNTO_MEDIO` (PLAN.md §6.3 y §12.5): con `valor_251=300` da lo
    mismo que `construir_variables`; con 500, el personal de los negocios grandes pesa más.

    Args:
        puntos: con `id`, `lat` y `lon`.
        t0: `preparar_universo()` de la edición de t0.
        valor_251: el personal ocupado que se le asigna a "251 y más personas".

    Returns:
        Un DataFrame con el índice de `puntos` y las dos columnas.
    """
    po = t0["per_ocu_medio"].to_numpy(dtype=float).copy()
    po[po == denue.PUNTO_MEDIO[denue.ESTRATOS[-1]]] = valor_251  # 300 solo lo tiene ese estrato
    vec = _vecinos(puntos, t0, ANILLOS[1])
    ofi = en_familia(t0["codigo_act"], *FAMILIAS["oficinas"])
    return pd.DataFrame(
        {
            "oficinas_pd_500": _suma_en_radio(vec, po, ofi, ANILLOS[1]),
            "pob_diurna_500": _suma_en_radio(vec, po, np.ones(len(t0), dtype=bool), ANILLOS[1]),
        },
        index=puntos.index,
    )


def cierre_historico(anterior: pd.DataFrame, t0: pd.DataFrame) -> tuple[pd.Series, float]:
    """`y_id` de las cafeterías independientes fijas de la edición anterior, vistas en t0.

    Cerró (0) si su `id` ya no está en t0 o está a más de r, con r reestimado con los pares
    anterior → t0 (igual que en el Gate 0, PLAN.md §7.3 y §7.5).

    Returns:
        La serie `y_id` (índice de `anterior`, solo esas cafeterías) y el r usado.
    """
    cafes = anterior[
        (anterior["codigo_act"] == cohortes.CLASE)
        & (anterior["tipo_unidad"] == "Fijo")
        & ~anterior["es_cadena"]
    ]
    pares = enlace.enlazar_por_id(cafes, t0)
    r = enlace.radio_empirico(pares)
    y = (pares["enlazado_id"] & (pares["dist_m"] <= r)).astype(int)
    return y, r


def construir_variables(
    puntos: pd.DataFrame,
    t0: pd.DataFrame,
    anterior: pd.DataFrame,
    anios: float,
    y_hist: pd.Series | None = None,
) -> pd.DataFrame:
    """Las variables del DENUE para cada punto (una cafetería de la cohorte o una celda del mapa).

    Args:
        puntos: con `id`, `lat`, `lon`, `cve_mun` y, si son cafeterías, `nom_estab`, `per_ocu`,
            `tiene_tel`, `tiene_correo` y `tiene_web`. Para celdas del mapa, `id` puede ser
            cualquier texto que no esté en el DENUE.
        t0: `preparar_universo()` de la edición de t0.
        anterior: `preparar_universo()` de la edición censal anterior (historia de la zona).
        anios: años entre la edición anterior y t0 (para anualizar `delta_estab_500`).
        y_hist: la de `cierre_historico(anterior, t0)`; si falta, se calcula.

    Returns:
        Un DataFrame con el índice de `puntos`, `id` y las columnas de `DICCIONARIO`.
    """
    X = pd.DataFrame({"id": puntos["id"].to_numpy()}, index=puntos.index)
    vec = _vecinos(puntos, t0, ANILLOS[-1])
    cafe = (t0["codigo_act"] == cohortes.CLASE).to_numpy()
    fijo = (t0["tipo_unidad"] == "Fijo").to_numpy()
    cadena = t0["es_cadena"].to_numpy(dtype=bool)
    indep_fija, cadena_fija = cafe & fijo & ~cadena, cafe & fijo & cadena

    for nombre, mascara in (("comp_indep", indep_fija), ("cadenas", cadena_fija)):
        c = _por_anillo(vec, mascara)
        for k in range(3):
            X[f"{nombre}_a{k + 1}"] = c[:, k]
    X["dist_indep"] = _distancia_minima(puntos, t0[indep_fija])
    X["dist_cadena"] = _distancia_minima(puntos, t0[cadena_fija])
    X["cadena_250"] = (X["dist_cadena"] <= ANILLOS[0]).astype(int)
    semifijo = cafe & ~fijo
    X["semifijos_500"] = [int((semifijo[k] & (dk <= ANILLOS[1])).sum()) for k, dk in vec]

    for fam, (inc, exc) in FAMILIAS.items():
        m = en_familia(t0["codigo_act"], inc, exc)
        c = _por_anillo(vec, m)
        for k in range(3):
            X[f"{fam}_a{k + 1}"] = c[:, k]
    po = t0["per_ocu_medio"].to_numpy(dtype=float)
    ofi = en_familia(t0["codigo_act"], *FAMILIAS["oficinas"])
    X["oficinas_pd_500"] = _suma_en_radio(vec, po, ofi, ANILLOS[1])
    X["pob_diurna_500"] = _suma_en_radio(vec, po, np.ones(len(t0), dtype=bool), ANILLOS[1])

    # Historia de la zona
    n_t0 = np.array([int((dk <= ANILLOS[1]).sum()) for _, dk in vec])
    vec_ant = _vecinos(puntos, anterior, ANILLOS[1])
    n_ant = np.array([len(k) for k, _ in vec_ant])
    X["delta_estab_500"] = (np.log1p(n_t0) - np.log1p(n_ant)) / anios
    if y_hist is None:
        y_hist, _ = cierre_historico(anterior, t0)
    cerro = np.full(len(anterior), np.nan)
    cerro[anterior.index.get_indexer(y_hist.index)] = 1 - y_hist.to_numpy()
    X["cierre_hist_500"] = [
        np.nanmean(cerro[k]) if np.isfinite(cerro[k]).any() else np.nan for k, _ in vec_ant
    ]

    # Del establecimiento (las celdas del mapa usan el perfil típico, §10.2)
    if "per_ocu" in puntos:
        X["estrato"] = pd.Categorical(puntos["per_ocu"], categories=denue.ESTRATOS).codes.astype(
            float
        )
        X.loc[X["estrato"] < 0, "estrato"] = np.nan
        for c in ("tiene_tel", "tiene_correo", "tiene_web"):
            X[c] = puntos[c].astype(int).to_numpy()
        X["subtipo"] = (
            puntos["nom_estab"].map(lambda n: nombres.subtipo(nombres.normalizar(n))).to_numpy()
        )
        rs = t0.set_index("id")["rs_norm"]
        rs_p = puntos["id"].map(rs).fillna("")
        cuenta = t0.loc[t0["rs_norm"] != "", "rs_norm"].value_counts()
        X["multi_unidad"] = (
            ((rs_p != "") & (rs_p.map(cuenta).fillna(0) >= 2)).astype(int).to_numpy()
        )
    X["alcaldia"] = puntos["cve_mun"].astype(str).to_numpy()
    return X


def diccionario() -> pd.DataFrame:
    """Diccionario de datos (§9.6): variable, familia, descripción, unidad, fuente y validez en t0.

    Junta las variables del DENUE (este módulo), del Censo (`censo.DICCIONARIO`) y de movilidad
    (`movilidad.DICCIONARIO`).
    """
    from cafes import (
        censo,
        movilidad,
    )  # aquí, para que este módulo no dependa de ellos al importarse

    def familia(v: str) -> str:
        """La familia de la §10.2 a la que pertenece la variable."""
        if v in censo.DICCIONARIO:
            return "Residente"
        if v in movilidad.DICCIONARIO:
            return "Movilidad"
        if v.startswith(("comp_", "dist_indep", "semifijos")):
            return "Competencia"
        if "cadena" in v:
            return "Cadenas"
        if v in ("delta_estab_500", "cierre_hist_500"):
            return "Historia"
        if v in ("estrato", "tiene_tel", "tiene_correo", "tiene_web", "subtipo", "multi_unidad"):
            return "Del establecimiento"
        return "Geografía" if v == "alcaldia" else "Demanda"

    fuentes = {
        "Residente": (
            "Censo 2020 por AGEB y Marco Geoestadístico 2020",
            "sí, por la regla de §1.4.1: es el censo más cercano a t0 (se levantó en marzo de 2020)",
            "censo.interpolar",
        ),
        "Movilidad": (
            "SEMOVI: estaciones de Metro y Metrobús; data/manual/estaciones_sin_anio.csv",
            "sí: solo estaciones abiertas en 2019",
            "movilidad.variables_movilidad",
        ),
        "Historia": (
            "DENUE 2015 y 11/2020",
            "sí: solo ediciones hasta 11/2020 y nada posterior a 2019-12",
            "variables.construir_variables",
        ),
    }
    otra = (
        "DENUE 11/2020",
        "sí: edición de t0, sin negocios que entraron después de 2019-12",
        "variables.construir_variables",
    )
    por_variable = {
        "afluencia_metro": (
            "STC, Afluencia de estación por línea 2019 (2014 en B); en el despliegue, la afluencia "
            "diaria del Portal de Datos Abiertos de la CDMX (2024)",
            "sí: afluencia del año 2019, que termina en t0",
            "movilidad.variables_movilidad",
        ),
    }
    filas = []
    for v, (desc, unidad) in {**DICCIONARIO, **censo.DICCIONARIO, **movilidad.DICCIONARIO}.items():
        fam = familia(v)
        fuente, valida, calcula = por_variable.get(v, fuentes.get(fam, otra))
        filas.append(
            {
                "variable": v,
                "familia": fam,
                "descripcion": desc,
                "unidad": unidad,
                "fuente_cohorte_a": fuente,
                "valida_en_t0": valida,
                "calcula": calcula,
            }
        )
    return pd.DataFrame(filas)
