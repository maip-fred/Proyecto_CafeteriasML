"""La ficha por ubicación (PLAN.md §13.3): todo lo que el modelo dice de un punto de la CDMX.

`evaluar_ubicacion(lat, lon, r)` devuelve:

- p (sobrevivir 5 años) con el modelo de despliegue, y su **incertidumbre del modelo**: el rango
  de las p de 50 modelos reentrenados con remuestreos por bloques de la cohorte A. Los 50 modelos
  no se guardan (un random forest pesa decenas de MB); se guardan sus p en cada celda de la malla
  (`remuestreos()`), y la ficha usa las de la celda del punto;
- el VE en pesos, t* y la decisión;
- las 3 razones principales;
- una alerta si el punto queda fuera de soporte (`mapa.dominio`).

**[Nv2] Perfil editable:** `perfil` cambia el estrato, el teléfono, el correo, la web o el
subtipo; así se ve qué parte del resultado depende de la ubicación y qué parte del dueño.
"""

from dataclasses import dataclass

import h3
import numpy as np
import pandas as pd
from sklearn.base import clone

from cafes import config, finanzas, malla, mapa, matriz, modelos

N_REMUESTREOS = 50


def remuestreos(
    final: modelos.ModeloFinal,
    estimador,
    X: pd.DataFrame,  # noqa: N803
    y: np.ndarray,
    bloque: np.ndarray,
    X_malla: pd.DataFrame,  # noqa: N803
    n: int = N_REMUESTREOS,
    semilla: int = config.SEMILLA,
) -> pd.DataFrame:
    """Las p de `n` modelos reentrenados con remuestreos por bloques, en cada celda de la malla.

    Args:
        final: el modelo de despliegue (su calibrador se aplica a los n modelos).
        estimador: `modelado.estimador_fijo(final)`: el mismo modelo sin entrenar.
        X: las variables de la cohorte A completa.
        y: su etiqueta.
        bloque: su bloque espacial.
        X_malla: las variables de la malla.
        n: cuántos remuestreos.
        semilla: la del proyecto.

    Returns:
        Una fila por celda (el índice de `X_malla`) y una columna por remuestreo.
    """
    posiciones = {b: np.flatnonzero(bloque == b) for b in np.unique(bloque)}
    unicos = np.array(sorted(posiciones))
    rng = np.random.default_rng(semilla)
    cols = final.vars_modelo
    out = {}
    for i in range(n):
        idx = np.concatenate([posiciones[b] for b in rng.choice(unicos, size=len(unicos))])
        m = clone(estimador).fit(X.iloc[idx][cols], y[idx])
        out[f"r{i:02d}"] = final.calibrador(m.predict_proba(X_malla[cols])[:, 1])
    return pd.DataFrame(out, index=X_malla.index)


@dataclass
class Recursos:
    """Lo que la ficha necesita, armado una vez (`matriz.contexto_despliegue()` tarda)."""

    ctx: matriz.Contexto
    modelo: modelos.ModeloFinal
    perfil: dict
    ref_puntos: pd.DataFrame
    X_ref: pd.DataFrame
    vars_dominio: list[str]
    supuestos: finanzas.Supuestos
    remuestreos: pd.DataFrame
    nombres: dict[str, str]


def evaluar_ubicacion(lat: float, lon: float, r: Recursos, perfil: dict | None = None) -> dict:
    """La ficha de un punto (§13.3)."""
    puntos = pd.DataFrame(
        {"h3": [h3.latlng_to_cell(lat, lon, malla.RESOLUCION)], "lat": [lat], "lon": [lon]}
    )
    puntos["cve_mun"] = malla.alcaldias(puntos["lat"], puntos["lon"])
    X = malla.construir(puntos, r.ctx, {**r.perfil, **(perfil or {})})
    cal = mapa.calificar(r.modelo, X, r.supuestos).iloc[0]
    contrib, escala = mapa.contribuciones(r.modelo, X, r.X_ref, r.modelo.vars_modelo)
    dom = mapa.dominio(puntos, X, r.ref_puntos, r.X_ref, r.vars_dominio).iloc[0]
    celda = puntos["h3"].iloc[0]
    rango = None
    if not perfil and celda in r.remuestreos.index:  # los remuestreos son con el perfil típico
        v = r.remuestreos.loc[celda].to_numpy()
        rango = (float(np.quantile(v, 0.05)), float(np.quantile(v, 0.95)))
    return {
        "lat": lat,
        "lon": lon,
        "celda": celda,
        "alcaldia": puntos["cve_mun"].iloc[0],
        "p": float(cal["p"]),
        "p_rango_90": rango,
        "ve": float(cal["ve"]),
        "t_estrella": finanzas.umbral(r.supuestos),
        "decision": "conviene abrir" if cal["abrir"] else "no conviene abrir",
        "razones": mapa.razones(contrib, r.nombres).iloc[0],
        "escala_razones": escala,
        "fuera_soporte": bool(dom["fuera_soporte"]),
        "motivo_fuera": (
            "no hay cafeterías de la cohorte a 1 km o menos"
            if dom["sin_cafes_cerca"]
            else dom["variables_fuera"]
        )
        if dom["fuera_soporte"]
        else "",
    }


def como_tabla(f: dict) -> pd.DataFrame:
    """La ficha como tabla de dos columnas, para mostrarla."""
    rango = (
        " (sin rango: los remuestreos solo existen para el perfil típico)"
        if f["p_rango_90"] is None
        else " (90% de los remuestreos: {:.0%} a {:.0%})".format(*f["p_rango_90"])
    )
    filas = [
        ("Probabilidad de sobrevivir 5 años", f"{f['p']:.0%}{rango}"),
        ("Valor esperado", f"${f['ve']:,.0f}"),
        ("Umbral t*", f"{f['t_estrella']:.1%}"),
        ("Decisión", f["decision"]),
        ("Razones principales", f["razones"]),
        ("Fuera de soporte", "sí: " + f["motivo_fuera"] if f["fuera_soporte"] else "no"),
    ]
    return pd.DataFrame(filas, columns=["", "valor"]).set_index("")
