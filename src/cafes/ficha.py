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

**[Nv2] Tipo de zona:** si existe el K-Means del notebook `07` (`models/zonas.joblib`), la ficha dice
a qué tipo de zona pertenece el punto.

**[Nv2] Línea de comando:** `uv run python -m cafes.ficha --lat 19.43 --lon -99.13` (con `--estrato`,
`--tel`, `--correo`, `--web` o `--subtipo` para cambiar el perfil, y `--inversion` o `--utilidad`
para decidir con los números propios: t* cambia con ellos). Necesita las salidas de los
notebooks `05` y `06`.
"""

import argparse
import dataclasses
import hashlib
import re
import textwrap
from dataclasses import dataclass
from pathlib import Path

import h3
import numpy as np
import pandas as pd
from sklearn.base import clone

from cafes import config, finanzas, malla, mapa, matriz, modelos, particion, variables

N_REMUESTREOS = 50
RUTA_DESPLIEGUE = config.MODELS / "modelo_despliegue.joblib"
RUTA_ZONAS = config.MODELS / "zonas.joblib"
COLUMNAS_PRIVADAS = ("nom_estab", "raz_social", "rs_norm")
"""Lo que nunca se guarda en disco del universo de establecimientos."""

SUBTIPOS = ["cafe", "neveria_paleteria", "jugos_licuados", "fuente_sodas", "otro"]
"""Los subtipos de `nombres.subtipo()`."""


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
    zonas: dict | None = None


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
        "razones": mapa.razones(contrib, r.nombres, direccion=DIRECCION).iloc[0],
        "escala_razones": escala,
        "zona": None if r.zonas is None else r.zonas["nombres"][int(zona_de(r.zonas, X)[0])],
        "fuera_soporte": bool(dom["fuera_soporte"]),
        "motivo_fuera": (
            "no hay cafeterías de la cohorte a 1 km o menos"
            if dom["sin_cafes_cerca"]
            else "el modelo no vio lugares con este valor de: "
            + "; ".join(
                _en_minuscula(r.nombres.get(v, v)) for v in dom["variables_fuera"].split(", ")
            )
        )
        if dom["fuera_soporte"]
        else "",
    }


def _en_minuscula(texto: str) -> str:
    """Solo la primera letra, para no tocar nombres como Metrobús."""
    return texto[:1].lower() + texto[1:]


def como_tabla(f: dict) -> pd.DataFrame:
    """La ficha como tabla de dos columnas, para mostrarla."""
    rango = (
        " (sin rango: los remuestreos solo existen para el perfil típico)"
        if f["p_rango_90"] is None
        else " (90% de los remuestreos: {:.0%} a {:.0%})".format(*f["p_rango_90"])
    )
    filas = [
        ("Probabilidad de sobrevivir 5 años", f"{f['p']:.0%}{rango}"),
        ("Valor esperado", f"${f['ve']:,.0f}".replace("$-", "−$")),
        ("Umbral t*", f"{f['t_estrella']:.1%}"),
        ("Decisión", f["decision"]),
        ("Razones principales", f["razones"]),
        *([("Tipo de zona", f["zona"])] if f.get("zona") else []),
        ("Fuera de soporte", "sí: " + f["motivo_fuera"] if f["fuera_soporte"] else "no"),
    ]
    return pd.DataFrame(filas, columns=["", "valor"]).set_index("")


def como_texto(f: dict, ancho: int = 88) -> str:
    """La ficha para la terminal: una línea por dato y una por razón, sin pasar de `ancho`."""
    t = como_tabla(f)["valor"]
    sangria = max(map(len, t.index)) + 2
    renglones = []
    for nombre, texto in t.items():
        partes = texto.split("; ") if nombre == "Razones principales" else [texto]
        for i, parte in enumerate(partes):
            inicio = (nombre if i == 0 else "").ljust(sangria)
            renglones.append(
                textwrap.fill(parte, ancho, initial_indent=inicio, subsequent_indent=" " * sangria)
            )
    return "\n".join(renglones)


def zona_de(zonas: dict, X: pd.DataFrame) -> np.ndarray:  # noqa: N803
    """La zona K-Means (`07`) de cada fila: el centroide más cercano."""
    from cafes import zonas as zonas_mod

    return zonas_mod.asignar(zonas["modelo"], X)


_CERCA, _MEDIO, _LEJOS = "a menos de 250 m", "a entre 250 y 500 m", "a entre 500 m y 1 km"

NOMBRES_CLAROS = {
    "comp_indep_a1": f"Otras cafeterías independientes {_CERCA}",
    "comp_indep_a3": f"Otras cafeterías independientes {_LEJOS}",
    "dist_indep": "Qué tan lejos está la cafetería independiente más cercana",
    "cadenas_a2": f"Cafeterías de cadena {_MEDIO}",
    "cadenas_a3": f"Cafeterías de cadena {_LEJOS}",
    "dist_cadena": "Qué tan lejos está la cafetería de cadena más cercana",
    "cadena_250": f"Si hay una cafetería de cadena {_CERCA}",
    "oficinas_a1": f"Oficinas {_CERCA}",
    "educ_a1": f"Escuelas {_CERCA}",
    "educ_a2": f"Escuelas {_MEDIO}",
    "educ_a3": f"Escuelas {_LEJOS}",
    "univ_a1": f"Universidades {_CERCA}",
    "univ_a2": f"Universidades {_MEDIO}",
    "salud_a1": f"Consultorios y hospitales {_CERCA}",
    "salud_a2": f"Consultorios y hospitales {_MEDIO}",
    "gimnasios_a2": f"Gimnasios {_MEDIO}",
    "comercio_a1": f"Tiendas {_CERCA}",
    "comercio_a3": f"Tiendas {_LEJOS}",
    "restaurantes_a3": f"Restaurantes {_LEJOS}",
    "hoteles_a1": f"Hoteles {_CERCA}",
    "hoteles_a2": f"Hoteles {_MEDIO}",
    "hoteles_a3": f"Hoteles {_LEJOS}",
    "oficinas_pd_500": "Personas que trabajan en oficinas a menos de 500 m",
    "pob_diurna_500": "Personas que trabajan en la zona, a menos de 500 m",
    "delta_estab_500": "Si la zona gana o pierde negocios",
    "cierre_hist_500": "Cuántas cafeterías de la zona cerraron antes",
    "estrato": "Tamaño del negocio",
    "tiene_tel": "Si el negocio registra teléfono",
    "tiene_correo": "Si el negocio registra correo",
    "tiene_web": "Si el negocio registra página web",
    "subtipo": "Tipo de negocio (café, nevería, jugos u otro)",
    "multi_unidad": "Si el dueño tiene más de un local",
    "alcaldia": "La alcaldía",
    "pob_500": "Personas que viven a menos de 500 m",
    "escolaridad_500": "Escolaridad de quienes viven en la zona",
    "dist_mb": "Qué tan lejos está la estación de Metrobús más cercana",
    "n_est_800": "Estaciones de Metro y Metrobús a menos de 800 m",
}
"""Las variables del modelo, dichas para quien no conoce el proyecto (el mapa y la ficha)."""

DIRECCION = ("a favor", "en contra")
"""Cómo dicen el mapa y la ficha si una razón sube o baja la probabilidad."""


def nombres_razones() -> dict[str, str]:
    """Nombres para las razones: los de `NOMBRES_CLAROS` y, si falta alguno, la descripción del diccionario."""
    descripcion = variables.diccionario().set_index("variable")["descripcion"]
    return {
        v: NOMBRES_CLAROS.get(v, re.sub(r"\s*\([^)]*\)", "", d).strip())
        for v, d in descripcion.items()
    }


def variables_dominio(ruta_importancia: Path = config.TABLAS / "importancia_cv.csv") -> list[str]:
    """Las variables del dominio de aplicabilidad: las de importancia positiva en la CV, hasta 10."""
    imp = pd.read_csv(ruta_importancia)
    return imp.loc[imp["importancia"] > 0, "variable"].head(mapa.N_VARIABLES_DOMINIO).tolist()


def contexto_guardado(carpeta: Path = config.INTERIM / "cache") -> matriz.Contexto:
    """`matriz.contexto_despliegue()`, guardado la primera vez: armarlo tarda medio minuto.

    La clave cambia si cambian los datos (`manifest.csv` y `data/manual/`) o el código que lo arma,
    así que nunca se usa uno viejo. Antes de guardarlo se quitan los nombres y la razón social, que
    solo se usan en memoria (PLAN.md §1.4.4) y que la ficha ya no necesita: con ellos se marcaron
    las cadenas, y esa marca sí se guarda.
    """
    import joblib

    from cafes import censo, denue, modelado, movilidad, nombres

    datos = [config.MANIFEST, *sorted(config.MANUAL.glob("*.csv"))]
    clave = modelado.clave_cache(
        datos=[hashlib.sha256(r.read_bytes()).hexdigest() for r in datos],
        codigo=modelado.huella_codigo(
            matriz, variables, censo, denue, movilidad, nombres, finanzas, config
        ),
    )
    ruta = carpeta / f"contexto_despliegue_{clave}.joblib"
    if ruta.exists():
        return joblib.load(ruta)
    ctx = matriz.contexto_despliegue()
    ctx.t0 = ctx.t0.drop(columns=[*COLUMNAS_PRIVADAS], errors="ignore")
    ctx.anterior = ctx.anterior.drop(columns=[*COLUMNAS_PRIVADAS], errors="ignore")
    carpeta.mkdir(parents=True, exist_ok=True)
    joblib.dump(ctx, ruta)
    return ctx


def cargar_recursos(
    supuestos: finanzas.Supuestos | None = None, con_cache: bool = False
) -> Recursos:
    """Arma la ficha con las salidas de los notebooks `05` y `06` (y el `07`, si existe).

    Args:
        supuestos: los supuestos financieros; si falta, los de la base en pesos de 2024.
        con_cache: usa `contexto_guardado()` en lugar de rehacer el contexto (línea de comando).

    Raises:
        FileNotFoundError: si falta alguna salida necesaria.
    """
    import joblib

    from cafes import modelado

    necesarios = {
        "el modelo de despliegue (notebook 06)": RUTA_DESPLIEGUE,
        "la cohorte A con sus variables (notebook 06)": config.PROCESSED / "a_despliegue.parquet",
        "los remuestreos de la malla (notebook 06)": config.PROCESSED / "malla_remuestreos.parquet",
        "la importancia en la CV (notebook 05)": config.TABLAS / "importancia_cv.csv",
    }
    faltan = [k for k, v in necesarios.items() if not v.exists()]
    if faltan:
        raise FileNotFoundError("Falta: " + "; ".join(faltan))
    if supuestos is None:
        inpc = finanzas.leer_inpc()
        supuestos = finanzas.supuestos(
            deflactor=finanzas.deflactor(inpc) if inpc is not None else 1.0
        )
    a = pd.read_parquet(config.PROCESSED / "a_despliegue.parquet")
    return Recursos(
        ctx=contexto_guardado() if con_cache else matriz.contexto_despliegue(),
        modelo=modelado.cargar_modelo(RUTA_DESPLIEGUE),
        perfil=malla.perfil_tipico(pd.read_parquet(particion.RUTA_X_TRAIN)),
        ref_puntos=a[["lat", "lon"]],
        X_ref=a,
        vars_dominio=variables_dominio(),
        supuestos=supuestos,
        remuestreos=pd.read_parquet(config.PROCESSED / "malla_remuestreos.parquet"),
        nombres=nombres_razones(),
        zonas=joblib.load(RUTA_ZONAS) if RUTA_ZONAS.exists() else None,
    )


def perfil_de_argumentos(a: argparse.Namespace) -> dict:
    """El perfil que cambió el usuario en la línea de comando (solo lo que pasó)."""
    perfil = {}
    if a.estrato is not None:
        perfil["estrato"] = float(a.estrato)
    for campo, valor in (("tiene_tel", a.tel), ("tiene_correo", a.correo), ("tiene_web", a.web)):
        if valor is not None:
            perfil[campo] = int(valor)
    if a.subtipo is not None:
        perfil["subtipo"] = a.subtipo
    return perfil


def argumentos(args: list[str] | None = None) -> argparse.Namespace:
    """Los argumentos de la línea de comando."""
    p = argparse.ArgumentParser(description="La ficha de una ubicación de la CDMX (PLAN.md §13.3).")
    p.add_argument("--lat", type=float, required=True)
    p.add_argument("--lon", type=float, required=True)
    p.add_argument("--estrato", type=float, help="estrato de personal ocupado del DENUE (0 a 6)")
    p.add_argument("--tel", type=int, choices=[0, 1], help="tiene teléfono registrado")
    p.add_argument("--correo", type=int, choices=[0, 1], help="tiene correo registrado")
    p.add_argument("--web", type=int, choices=[0, 1], help="tiene página web registrada")
    p.add_argument("--subtipo", choices=SUBTIPOS, help="subtipo dentro de la clase 722515")
    p.add_argument("--inversion", type=float, help="tu inversión inicial I, en pesos de 2024")
    p.add_argument("--utilidad", type=float, help="tu utilidad económica anual π, en pesos de 2024")
    return p.parse_args(args)


def supuestos_de_argumentos(a: argparse.Namespace, base: finanzas.Supuestos) -> finanzas.Supuestos:
    """Los supuestos financieros con la inversión y la utilidad del usuario, si las pasó."""
    cambios = {k: v for k, v in (("inversion", a.inversion), ("pi", a.utilidad)) if v is not None}
    if any(v <= 0 for v in cambios.values()):
        raise SystemExit("La inversión y la utilidad deben ser positivas.")
    return dataclasses.replace(base, **cambios)


def main(args: list[str] | None = None) -> None:
    """`python -m cafes.ficha --lat … --lon …`: imprime la ficha de la ubicación."""
    from cafes import geo

    a = argumentos(args)
    if not geo.dentro_cdmx([a.lat], [a.lon])[0]:
        raise SystemExit("El punto queda fuera de la CDMX.")
    try:
        recursos = cargar_recursos(con_cache=True)
    except FileNotFoundError as e:
        raise SystemExit(f"{e}. Corre primero los notebooks 05 y 06.") from None
    recursos.supuestos = supuestos_de_argumentos(a, recursos.supuestos)
    f = evaluar_ubicacion(a.lat, a.lon, recursos, perfil_de_argumentos(a) or None)
    print(f"\nFicha de {a.lat}, {a.lon} ({malla.nombres_alcaldias().get(f['alcaldia'], 'CDMX')})\n")
    print(como_texto(f))


if __name__ == "__main__":
    main()
