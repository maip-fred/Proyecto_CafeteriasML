"""Fase 6 (PLAN.md §13.1 y §13.2): calificar la malla, su dominio de aplicabilidad, las razones y el mapa.

1. `calificar()`: p (sobrevivir 5 años), VE en pesos y la decisión "abrir si p ≥ t*" de cada celda.
2. `dominio()`: una celda queda **fuera de soporte** si no hay ninguna cafetería de la cohorte A a
   1 km o menos, o si alguna de las 10 variables principales cae fuera del rango p1–p99 de la
   cohorte A (en una categórica: una categoría que A no tiene). Las celdas fuera de soporte no
   llevan score: se pintan juntas, en gris.
3. `contribuciones()` y `razones()`: las 3 variables que más empujan la p de cada celda.
   Con SHAP (`TreeExplainer`) en los árboles y con coeficiente × valor centrado en la logística,
   siempre sobre el puntaje **sin calibrar**: en boosting y en la logística está en log-odds; en
   el árbol y el random forest, en probabilidad. Para ordenar las razones da lo mismo.
4. `mapa_html()`: un solo archivo de folium, con la p y el VE como capas que se alternan, la capa
   de fuera de soporte, el resumen en resolución 8, las estaciones y los avisos.
"""

import re
from pathlib import Path

import folium
import h3
import numpy as np
import pandas as pd
import shap
from shapely.geometry import Polygon
from shapely.ops import unary_union

from cafes import config, finanzas, geo, graficas, seleccion

RADIO_SOPORTE_M = 1000.0
N_VARIABLES_DOMINIO = 10
PERCENTILES = (0.01, 0.99)
N_RAZONES = 3
DECIMALES = 5
RESOLUCION_RESUMEN = 8

AVISOS = (
    "Apoya la decisión; no sustituye un estudio de mercado.",
    "Asociación, no causa: el modelo describe dónde han sobrevivido las cafeterías, no por qué.",
    "Datos del DENUE 05/2025 (INEGI), Censo 2020 y estaciones abiertas al 2025-05-31.",
    "Supone una cafetería pequeña típica (0 a 5 personas, sin teléfono, correo ni web registrados).",
    "Mide el centro de cada hexágono: un local dentro de un mercado o plaza se evalúa con la ficha y su coordenada exacta.",
)


def calificar(modelo, X: pd.DataFrame, s: finanzas.Supuestos) -> pd.DataFrame:  # noqa: N803
    """La p de sobrevivir 5 años, el VE en pesos y si conviene abrir (p ≥ t*) de cada fila de X."""
    p = modelo.predict_proba(X)[:, 1]
    return pd.DataFrame(
        {"p": p, "ve": finanzas.ve(p, s), "abrir": p >= finanzas.umbral(s)}, index=X.index
    )


def sensibilidad(base: pd.DataFrame, otra: pd.DataFrame, con_soporte) -> pd.DataFrame:
    """Cuánto cambia el mapa si se mide con otra edición del DENUE (§10.6).

    Args:
        base: `calificar()` de la malla del mapa.
        otra: `calificar()` de las mismas celdas, en el mismo orden, con la otra edición.
        con_soporte: qué celdas tienen score en el mapa (no están fuera de soporte).

    Returns:
        Una fila para todas las celdas y otra para las que tienen soporte: `n`, `spearman` (la
        correlación de rangos de p), `top10_en_comun` (qué parte del 10% mejor del mapa base sigue
        en el 10% mejor), `dif_abs_mediana` y `dif_abs_p95` (de p), y `cambia_decision` (la
        fracción de celdas que cruza t*).
    """
    if len(base) != len(otra):
        raise ValueError("Las dos calificaciones no tienen las mismas celdas")
    filas = []
    grupos = {"todas": np.ones(len(base), dtype=bool), "con soporte": np.asarray(con_soporte, bool)}
    for nombre, m in grupos.items():
        a, b = base[m].reset_index(drop=True), otra[m].reset_index(drop=True)
        k = max(1, round(0.1 * len(a)))
        top_a, top_b = set(a["p"].nlargest(k).index), set(b["p"].nlargest(k).index)
        dif = (a["p"] - b["p"]).abs()
        filas.append(
            {
                "celdas": nombre,
                "n": len(a),
                "spearman": float(a["p"].corr(b["p"], method="spearman")),
                "top10_en_comun": len(top_a & top_b) / k,
                "dif_abs_mediana": float(dif.median()),
                "dif_abs_p95": float(dif.quantile(0.95)),
                "cambia_decision": float((a["abrir"] != b["abrir"]).mean()),
            }
        )
    return pd.DataFrame(filas)


def dominio(
    puntos: pd.DataFrame,
    X: pd.DataFrame,  # noqa: N803
    ref_puntos: pd.DataFrame,
    X_ref: pd.DataFrame,  # noqa: N803
    variables: list[str],
) -> pd.DataFrame:
    """El dominio de aplicabilidad (§13.1) de cada punto.

    Args:
        puntos: con `lat` y `lon` (las celdas o un punto de la ficha).
        X: sus variables.
        ref_puntos: `lat` y `lon` de la cohorte A (con la que se entrenó el modelo de despliegue).
        X_ref: las variables de la cohorte A.
        variables: las 10 variables principales (importancia por permutación en la CV).

    Returns:
        `sin_cafes_cerca`, `fuera_de_rango`, `variables_fuera` (texto), `vacias` (cuántas de las
        principales están vacías: se informa, no excluye) y `fuera_soporte`.
    """
    arbol = geo.arbol(ref_puntos["lat"], ref_puntos["lon"])
    d, _ = arbol.query(np.radians(puntos[["lat", "lon"]].to_numpy()), k=1)
    sin_cafes = d[:, 0] * geo.RADIO_TIERRA_M > RADIO_SOPORTE_M
    fuera = pd.DataFrame(False, index=X.index, columns=variables)
    for v in variables:
        if pd.api.types.is_numeric_dtype(X_ref[v]):
            lo, hi = X_ref[v].quantile(PERCENTILES[0]), X_ref[v].quantile(PERCENTILES[1])
            fuera[v] = (X[v] < lo) | (X[v] > hi)
        else:
            fuera[v] = X[v].notna() & ~X[v].isin(set(X_ref[v].dropna()))
    out = pd.DataFrame(index=X.index)
    out["sin_cafes_cerca"] = sin_cafes
    out["fuera_de_rango"] = fuera.any(axis=1).to_numpy()
    out["variables_fuera"] = fuera.apply(lambda f: ", ".join(f.index[f]), axis=1)
    out["vacias"] = X[variables].isna().sum(axis=1)
    out["fuera_soporte"] = out["sin_cafes_cerca"] | out["fuera_de_rango"]
    return out


def _partes(modelo):
    """El preprocesamiento y el estimador final (sin calibrar) del modelo de despliegue."""
    est = getattr(modelo, "estimador", modelo)
    est = getattr(est, "best_estimator_", est)
    return est[:-1], est.steps[-1][1]


def contribuciones(
    modelo, X: pd.DataFrame, X_fondo: pd.DataFrame, vars_modelo: list[str]
) -> tuple[pd.DataFrame, str]:  # noqa: N803
    """La contribución de cada variable al puntaje sin calibrar de cada fila (§12.7 y §13.1).

    Args:
        modelo: un `ModeloFinal` (o un `Pipeline` entrenado).
        X: las filas que se explican.
        X_fondo: la referencia (el entrenamiento): en la logística, el valor de la que se centra.
        vars_modelo: las variables del modelo; las columnas del one-hot se suman a su variable.

    Returns:
        Una columna por variable y la escala (`"log-odds"` o `"probabilidad"`).
    """
    pre, final = _partes(modelo)
    Z = pre.transform(X[vars_modelo])
    if hasattr(final, "coef_"):
        Zf = pre.transform(X_fondo[vars_modelo])
        valores = (Z - Zf.mean()) * final.coef_[0]
        escala = "log-odds"
    else:
        sv = shap.TreeExplainer(final).shap_values(Z)
        sv = np.asarray(sv[1] if isinstance(sv, list) else sv)
        if sv.ndim == 3:
            sv = sv[:, :, 1]
        valores = pd.DataFrame(sv, index=Z.index, columns=Z.columns)
        escala = (
            "log-odds"
            if type(final).__module__.split(".")[0] in ("lightgbm", "xgboost")
            else "probabilidad"
        )
    var = [seleccion._variable_de_columna(c, vars_modelo) for c in valores.columns]
    return valores.T.groupby(var).sum().T.set_index(X.index), escala


def razones(
    contrib: pd.DataFrame,
    nombres: dict[str, str] | None = None,
    k: int = N_RAZONES,
    direccion: tuple[str, str] = ("sube", "baja"),
) -> pd.Series:
    """Las `k` variables que más mueven el puntaje de cada fila, con su dirección.

    `direccion` son las palabras para lo que sube y lo que baja la p.

    Solo cuentan las contribuciones distintas de cero: si el modelo da la misma p en todas partes
    (por ejemplo, una logística con todos los coeficientes en cero), lo dice en lugar de inventar
    razones.
    """
    nombres = nombres or {}
    a = contrib.to_numpy()
    orden = np.argsort(-np.abs(a), axis=1, kind="mergesort")[:, :k]
    cols = contrib.columns.to_numpy()
    textos = []
    for fila, idx in zip(a, orden, strict=True):
        partes = [
            f"{nombres.get(cols[j], cols[j])} ({direccion[0] if fila[j] > 0 else direccion[1]})"
            for j in idx
            if abs(fila[j]) > 1e-12
        ]
        textos.append("; ".join(partes) if partes else "ninguna: el modelo no distingue este punto")
    return pd.Series(textos, index=contrib.index)


def resumen_res8(celdas: pd.DataFrame) -> pd.DataFrame:
    """Promedio de p y VE por celda de resolución 8 (solo las celdas con soporte)."""
    c = celdas[~celdas["fuera_soporte"]].copy()
    c["h3_8"] = [h3.cell_to_parent(x, RESOLUCION_RESUMEN) for x in c["h3"]]
    return (
        c.groupby("h3_8")
        .agg(p=("p", "mean"), ve=("ve", "mean"), celdas=("h3", "size"))
        .reset_index()
    )


# --- El mapa HTML ---------------------------------------------------------------------------


def _hexagono(celda: str) -> list[list[float]]:
    """El anillo del hexágono en GeoJSON (lon, lat), con `DECIMALES` decimales."""
    anillo = [
        [round(lon, DECIMALES), round(lat, DECIMALES)] for lat, lon in h3.cell_to_boundary(celda)
    ]
    return [*anillo, anillo[0]]


def _color_secuencial(x: float, lo: float, hi: float) -> str:
    """Un azul de claro (lo) a oscuro (hi): una sola tinta para la magnitud."""
    t = 0.0 if hi <= lo else min(max((x - lo) / (hi - lo), 0.0), 1.0)
    claro, oscuro = np.array([0xE3, 0xEE, 0xFA]), np.array([0x0B, 0x3D, 0x91])
    r, g, b = (claro + t * (oscuro - claro)).round().astype(int)
    return f"#{r:02x}{g:02x}{b:02x}"


def _color_divergente(x: float, escala: float) -> str:
    """Rojo (negativo), gris (cero) y azul (positivo), la paleta divergente del proyecto."""
    t = 0.0 if escala <= 0 else min(max(x / escala, -1.0), 1.0)
    gris = np.array([0xEF, 0xEF, 0xEF])
    polo = np.array(
        list(bytes.fromhex(graficas.DIVERGENTE[0][1:] if t > 0 else graficas.DIVERGENTE[2][1:]))
    )
    r, g, b = (gris + abs(t) * (polo - gris)).round().astype(int)
    return f"#{r:02x}{g:02x}{b:02x}"


_SIN_FONDO_LOCAL = """
<style>html.archivo-local .leaflet-tile-pane { display: none; }</style>
<script>if (location.protocol === "file:") document.documentElement.classList.add("archivo-local");</script>
"""
"""OpenStreetMap bloquea las páginas abiertas como archivo, porque no dicen de qué sitio vienen: en
lugar de sus avisos de bloqueo, el mapa sale sin fondo. En un sitio web el fondo sale normal."""


_ESTILO_CUADRO = (
    "white-space: normal; width: 400px; font-size: 13px; line-height: 1.35; padding: 8px 10px;"
)
"""El cuadro de cada hexágono: con ancho fijo, para que las razones no se salgan de la pantalla."""


def _leyenda(lo: float, hi: float, escala_ve: float) -> str:
    """La leyenda de colores de las dos capas: la p, de claro a oscuro, y el VE, de rojo a azul."""

    def barra(colores: list[str], izquierda: str, centro: str, derecha: str) -> str:
        """Una barra de color con el texto de sus extremos y del centro."""
        return (
            f'<div style="height: 9px; border-radius: 2px; background: linear-gradient(to right, {", ".join(colores)});"></div>'
            f'<div style="display: flex; justify-content: space-between;"><span>{izquierda}</span><span>{centro}</span><span>{derecha}</span></div>'
        )

    medio = (lo + hi) / 2
    p = barra(
        [_color_secuencial(x, lo, hi) for x in (lo, medio, hi)],
        f"{lo:.0%} o menos",
        f"{medio:.0%}",
        f"{hi:.0%} o más",
    )
    ve = barra(
        [_color_divergente(x, escala_ve) for x in (-escala_ve, 0.0, escala_ve)],
        f"pierde ${escala_ve / 1000:,.0f} mil",
        "$0",
        f"gana ${escala_ve / 1000:,.0f} mil",
    )
    return (
        f'<div style="margin-top: 6px;"><b>Probabilidad de sobrevivir</b>{p}</div>'
        f'<div style="margin-top: 4px;"><b>Valor esperado</b>{ve}</div>'
        '<div style="margin-top: 4px;"><span style="display: inline-block; width: 22px; height: 9px; '
        'border-radius: 2px; background: #cfcfcf;"></span> Sin calificación</div>'
    )


def _geojson(celdas: pd.DataFrame, color: str) -> dict:
    """Las celdas como FeatureCollection, con sus propiedades de texto y su color."""
    feats = []
    for _, c in celdas.iterrows():
        feats.append(
            {
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [_hexagono(c["h3"])]},
                "properties": {
                    "color": c[color],
                    "p": f"{c['p']:.0%}",
                    "ve": f"${c['ve']:,.0f}".replace("$-", "−$"),
                    "decision": "conviene abrir" if c["abrir"] else "no conviene",
                    "razones": c["razones"].replace("; ", "<br>"),  # una por renglón
                    "alcaldia": c["alcaldia_nombre"],
                    **({"zona": c["nombre_zona"]} if "nombre_zona" in c.index else {}),
                },
            }
        )
    return {"type": "FeatureCollection", "features": feats}


def _ids_deterministas(html: str) -> str:
    """Cambia los identificadores al azar de folium por unos fijos, para que el archivo no cambie entre corridas."""
    vistos: dict[str, str] = {}

    def cambiar(m: re.Match) -> str:
        """El identificador fijo que le toca a este (el mismo si ya apareció)."""
        return vistos.setdefault(m.group(0), f"{len(vistos):032x}")

    return re.sub(r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])", cambiar, html)


def mapa_html(
    celdas: pd.DataFrame,
    estaciones: pd.DataFrame,
    ruta: Path,
    t_estrella: float,
    titulo: str = "¿Dónde sobrevive una cafetería nueva en la CDMX?",
) -> int:
    """Escribe el mapa (§13.2) y devuelve su tamaño en bytes.

    Args:
        celdas: una fila por celda, con `h3`, `p`, `ve`, `abrir`, `razones`, `alcaldia_nombre` y
            `fuera_soporte`; con `nombre_zona` [Nv2], el popup dice el tipo de zona.
        estaciones: `lat`, `lon`, `sistema` y `nombre` de las estaciones abiertas en t0.
        ruta: el HTML de salida (`docs/index.html`).
        t_estrella: el umbral de la decisión, para la leyenda.
        titulo: el título de la página y de la leyenda.
    """
    con = celdas[~celdas["fuera_soporte"]].copy()
    lo, hi = con["p"].quantile(0.02), con["p"].quantile(0.98)
    con["color_p"] = [_color_secuencial(x, lo, hi) for x in con["p"]]
    escala_ve = float(con["ve"].abs().quantile(0.98))
    con["color_ve"] = [_color_divergente(x, escala_ve) for x in con["ve"]]

    m = folium.Map(location=[19.40, -99.15], zoom_start=11, tiles=None, prefer_canvas=True)
    folium.TileLayer("OpenStreetMap", control=False).add_to(m)
    campos = ["p", "ve", "decision", "razones", "alcaldia"]
    alias = [
        "Probabilidad de sobrevivir 5 años",
        "Valor esperado",
        "Decisión",
        "Razones principales",
        "Alcaldía",
    ]
    if "nombre_zona" in celdas.columns:  # [Nv2] el tipo de zona del notebook 07
        campos.append("zona")
        alias.append("Tipo de zona")
    for nombre, color, mostrar in (
        ("Probabilidad de sobrevivir", "color_p", True),
        ("Valor esperado (pesos de 2024)", "color_ve", False),
    ):
        capa = folium.FeatureGroup(name=nombre, overlay=False, show=mostrar)
        folium.GeoJson(
            _geojson(con, color),
            style_function=lambda f: {
                "fillColor": f["properties"]["color"],
                "color": f["properties"]["color"],
                "weight": 0.3,
                "fillOpacity": 0.75,
            },
            tooltip=folium.GeoJsonTooltip(fields=campos, aliases=alias, style=_ESTILO_CUADRO),
        ).add_to(capa)
        capa.add_to(m)

    fuera = celdas[celdas["fuera_soporte"]]
    if len(fuera):
        forma = unary_union([Polygon(_hexagono(c)) for c in fuera["h3"]])
        capa = folium.FeatureGroup(name="Sin calificación (el modelo no vio zonas así)", show=True)
        folium.GeoJson(
            forma.__geo_interface__,
            style_function=lambda f: {
                "fillColor": "#9e9e9e",
                "color": "#9e9e9e",
                "weight": 0,
                "fillOpacity": 0.45,
            },
            tooltip="Sin calificación: el modelo no vio zonas así",
        ).add_to(capa)
        capa.add_to(m)

    r8 = resumen_res8(celdas)
    if len(r8):
        r8 = r8.assign(color=[_color_secuencial(x, lo, hi) for x in r8["p"]])
        feats = [
            {
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [_hexagono(c["h3_8"])]},
                "properties": {
                    "color": c["color"],
                    "p": f"{c['p']:.0%}",
                    "celdas": int(c["celdas"]),
                },
            }
            for _, c in r8.iterrows()
        ]
        capa = folium.FeatureGroup(name="Resumen por zonas más grandes", show=False)
        folium.GeoJson(
            {"type": "FeatureCollection", "features": feats},
            style_function=lambda f: {
                "fillColor": f["properties"]["color"],
                "color": "#ffffff",
                "weight": 0.5,
                "fillOpacity": 0.8,
            },
            tooltip=folium.GeoJsonTooltip(
                fields=["p", "celdas"],
                aliases=["Probabilidad promedio", "Hexágonos con calificación"],
            ),
        ).add_to(capa)
        capa.add_to(m)

    capa = folium.FeatureGroup(name="Estaciones de Metro y Metrobús", show=False)
    for _, e in estaciones.iterrows():
        folium.CircleMarker(
            [round(e["lat"], DECIMALES), round(e["lon"], DECIMALES)],
            radius=3,
            color=graficas.TEXTO,
            weight=1,
            fill=True,
            fill_opacity=0.9,
            tooltip=f"{e['sistema']}: {e['nombre']}",
        ).add_to(capa)
    capa.add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)

    avisos = "".join(f"<li>{a}</li>" for a in AVISOS)
    caja = (
        '<div style="position: fixed; bottom: 18px; left: 12px; z-index: 9999; max-width: 340px; '
        "background: white; padding: 10px 12px; border-radius: 6px; font: 12px system-ui, sans-serif; "
        'color: #191919; box-shadow: 0 1px 4px rgba(0,0,0,.3);">'
        f"<b>{titulo}</b><br>Conviene abrir si la probabilidad de sobrevivir 5 años es al menos "
        f"<b>{t_estrella:.1%}</b> (umbral de equilibrio). Pasa el cursor sobre un hexágono para ver sus datos."
        f"{_leyenda(lo, hi, escala_ve)}"
        f'<ul style="margin: 6px 0 0 16px; padding: 0;">{avisos}</ul>'
        '<div style="margin-top: 6px;"><a href="ficha_tecnica.html">Ficha técnica</a> · '
        f'<a href="{config.REPOSITORIO}">Reporte y código</a></div></div>'
    )
    m.get_root().html.add_child(folium.Element(caja))
    m.get_root().header.add_child(folium.Element(f"<title>{titulo}</title>{_SIN_FONDO_LOCAL}"))
    html = _ids_deterministas(m.get_root().render())
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(html, encoding="utf-8")
    return len(html.encode("utf-8"))
