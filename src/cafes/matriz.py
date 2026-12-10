"""La matriz X completa, con el mismo código para el entrenamiento, el test y la malla (PLAN.md §10.5).

`construir(puntos, ctx)` junta, en este orden:

1. las variables del DENUE (`variables.construir_variables`);
2. las del Censo 2020 (`censo.interpolar`, sin su diagnóstico `cobertura_500`);
3. las de movilidad (`movilidad.variables_movilidad`).

El contexto (los universos del DENUE, el cierre histórico, las AGEB y las estaciones abiertas en t0)
es lo caro: se arma una vez y se reutiliza. Para la cohorte A lo arma `contexto_a()`, que es lo que
usan el notebook `04_variables` (entrenamiento) y `particion.sellar_variables()` (test). Así, las dos
matrices salen de las mismas funciones y con los mismos datos.

Uso:

    ctx = contexto_a()
    X = construir(particion.cargar_train(), ctx)
"""

from dataclasses import dataclass

import geopandas as gpd
import pandas as pd

from cafes import afluencia, calidad, censo, config, movilidad, variables

EDICION_T0_A = "2020_11"
"""Edición del DENUE de t0 de la cohorte A (PLAN.md §1.4.1), sin las altas posteriores a t0."""

EDICION_ANTERIOR_A = "2015"
"""La edición censal anterior: historia de la zona (`delta_estab_500` y `cierre_hist_500`)."""

EDICION_DESPLIEGUE = "2025_05"
"""Edición del DENUE de t0 del despliegue (§1.4.1), hasta la fecha t0 del despliegue."""

EDICION_ANTERIOR_DESPLIEGUE = "2020_11"
"""La edición censal anterior del despliegue: historia de la zona 11/2020 → 05/2025."""

EDICION_T0_B = "2015"
"""Edición de t0 de la cohorte B [Nv2] (t0 = 2014-12-31, §1.4.1)."""

EDICION_ANTERIOR_B = "2010"
"""La edición censal anterior a la de B: solo da el total de establecimientos (SCIAN 2007)."""

PROPIAS = ("estrato", "tiene_tel", "tiene_correo", "tiene_web", "subtipo", "multi_unidad")
"""Las variables del registro de la propia cafetería; las demás son de ubicación."""


@dataclass
class Contexto:
    """Todo lo que `construir()` necesita, además de los puntos.

    Attributes:
        t0: universo de la edición de t0 (`variables.preparar_universo`, con `hasta`).
        anterior: universo de la edición censal anterior.
        anios: años entre las dos ediciones (anualiza `delta_estab_500`).
        y_hist: `y_id` de las cafeterías de la edición anterior (`variables.cierre_historico`).
        r_hist: el radio r con el que se calculó `y_hist`, en metros (solo se reporta).
        ageb: polígonos de AGEB con sus datos del Censo, en EPSG:6372 (`censo.ageb_con_datos`).
        estaciones: estaciones de Metro y Metrobús abiertas en t0.
        afluencia: afluencia diaria por estación en el año de t0 (`afluencia.por_estacion`) [Nv2].
    """

    t0: pd.DataFrame
    anterior: pd.DataFrame
    anios: float
    y_hist: pd.Series
    r_hist: float
    ageb: gpd.GeoDataFrame
    estaciones: pd.DataFrame
    afluencia: pd.Series | None = None


def contexto_a() -> Contexto:
    """El contexto de la cohorte A: DENUE 11/2020 hasta t0, DENUE 2015, Censo 2020 y estaciones."""
    t0 = variables.preparar_universo(EDICION_T0_A, hasta=config.T0["A"])
    anterior = variables.preparar_universo(EDICION_ANTERIOR_A)
    anios = (calidad.fecha_edicion(EDICION_T0_A) - calidad.fecha_edicion(EDICION_ANTERIOR_A)).n / 12
    y_hist, r_hist = variables.cierre_historico(anterior, t0)
    return Contexto(
        t0=t0,
        anterior=anterior,
        anios=anios,
        y_hist=y_hist,
        r_hist=r_hist,
        ageb=censo.ageb_con_datos(),
        estaciones=movilidad.abiertas_en_t0_a(movilidad.estaciones()),
        afluencia=afluencia.por_estacion(afluencia.ANIOS["A"]),
    )


def contexto_b() -> Contexto:
    """El contexto de la cohorte B [Nv2] (§10.7), con el mismo armado que `contexto_a()`.

    DENUE 2015 hasta 2014-12-31; la historia 2010 → 2015 solo con el total de establecimientos
    (2010 usa SCIAN 2007, sin la clase 722515, así que `cierre_hist_500` no existe y queda vacía);
    el Censo 2010 con los polígonos del Marco 2020 de la misma clave (D27); las estaciones abiertas
    el 2014-12-31, sin el tramo de la Línea 12 cerrado de 2014 a 2015; y la afluencia de 2014.
    """
    t0 = variables.preparar_universo(EDICION_T0_B, hasta=config.T0["B"])
    anterior = variables.preparar_universo(EDICION_ANTERIOR_B)
    anios = (calidad.fecha_edicion(EDICION_T0_B) - calidad.fecha_edicion(EDICION_ANTERIOR_B)).n / 12
    return Contexto(
        t0=t0,
        anterior=anterior,
        anios=anios,
        y_hist=pd.Series(dtype=float),
        r_hist=float("nan"),
        ageb=censo.ageb_con_datos(2010),
        estaciones=movilidad.abiertas_en(
            movilidad.estaciones(), config.T0["B"], movilidad.cierres()
        ),
        afluencia=afluencia.por_estacion(afluencia.ANIOS["B"]),
    )


def contexto_despliegue(
    edicion: str = EDICION_DESPLIEGUE,
    anterior: str = EDICION_ANTERIOR_DESPLIEGUE,
    fecha: str = config.T0["despliegue"],
) -> Contexto:
    """El contexto del mapa (§10.6), con el mismo armado que `contexto_a()`.

    DENUE de t0 hasta `fecha`, la historia desde `anterior`, el Censo 2020 y las estaciones abiertas
    en `fecha`, sin las cerradas temporalmente.

    Con otra `edicion` y `fecha` sirve para la sensibilidad con el DENUE 11/2026 (§10.6).

    **Ojo:** la historia 11/2020 → 05/2025 (`cierre_hist_500`) incluye el desenlace de cafeterías
    de la cohorte A, también las del test. No es una fuga, porque el mapa no se usa para evaluar,
    pero ese dato no se muestra por zona antes de congelar el modelo.
    """
    t0 = variables.preparar_universo(edicion, hasta=fecha)
    ant = variables.preparar_universo(anterior)
    anios = (calidad.fecha_edicion(edicion) - calidad.fecha_edicion(anterior)).n / 12
    y_hist, r_hist = variables.cierre_historico(ant, t0)
    e = movilidad.estaciones()
    return Contexto(
        t0=t0,
        anterior=ant,
        anios=anios,
        y_hist=y_hist,
        r_hist=r_hist,
        ageb=censo.ageb_con_datos(),
        estaciones=movilidad.abiertas_en(e, fecha, movilidad.cierres()),
        afluencia=afluencia.por_estacion(int(fecha[:4]) - 1),
    )


def columnas(solo_ubicacion: bool = False) -> list[str]:
    """Las columnas de la matriz, en orden: `id` y las variables del diccionario de datos.

    Con `solo_ubicacion`, sin las del registro de la propia cafetería (`PROPIAS`): es la matriz de
    un punto que no es una cafetería de la cohorte, como las cafeterías de B2b o la malla.
    """
    todas = ["id", *variables.diccionario()["variable"]]
    return [c for c in todas if not (solo_ubicacion and c in PROPIAS)]


def verificar_columnas(
    X: pd.DataFrame,  # noqa: N803 (X es la notación del curso)
    exigir_orden: bool = True,
    solo_ubicacion: bool = False,
) -> None:
    """Falla si X no tiene exactamente las columnas del diccionario (y, si se pide, en su orden).

    Es la defensa contra una fuga por descuido: una columna del enlace o de la etiqueta (`y_id`,
    `dist_m`, `sim`, …) no está en el diccionario, así que no puede colarse en X.

    Raises:
        ValueError: con las columnas que sobran o faltan, o si el orden no es el del diccionario.
    """
    esperadas = columnas(solo_ubicacion)
    sobran = [c for c in X.columns if c not in esperadas]
    faltan = [c for c in esperadas if c not in X.columns]
    if sobran or faltan:
        raise ValueError(f"X no coincide con el diccionario: sobran {sobran}, faltan {faltan}")
    if exigir_orden and list(X.columns) != esperadas:
        raise ValueError("X tiene las columnas del diccionario, pero en otro orden")


def construir(puntos: pd.DataFrame, ctx: Contexto, solo_ubicacion: bool = False) -> pd.DataFrame:
    """La matriz X de los puntos: las variables del diccionario (54 con la afluencia del Metro), más `id`.

    Args:
        puntos: con `id`, `lat`, `lon`, `cve_mun` y, si son cafeterías, los campos de su registro
            (`nom_estab`, `per_ocu`, `tiene_tel`, `tiene_correo`, `tiene_web`); ver
            `variables.construir_variables`.
        ctx: de `contexto_a()` (u otro, para el despliegue).
        solo_ubicacion: si los puntos no traen los campos del registro (`PROPIAS` no se calculan).

    Returns:
        Un DataFrame con el índice de `puntos` y las columnas de `columnas()`.
    """
    X = variables.construir_variables(puntos, ctx.t0, ctx.anterior, ctx.anios, ctx.y_hist)
    X = X.join(censo.interpolar(puntos, ctx.ageb).drop(columns="cobertura_500"))
    X = X.join(movilidad.variables_movilidad(puntos, ctx.estaciones, ctx.afluencia))
    verificar_columnas(X, exigir_orden=False, solo_ubicacion=solo_ubicacion)
    return X[columnas(solo_ubicacion)]
