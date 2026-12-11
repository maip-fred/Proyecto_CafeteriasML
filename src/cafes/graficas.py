"""Estilo común de las figuras (PNG a 200 dpi para el reporte, PLAN.md §1.4 regla 7).

Paleta por defecto de la guía de visualización: una serie va en azul; el texto, en tinta
neutra, nunca del color de la serie; la cuadrícula y los ejes son tenues.
"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd

from cafes import config

SERIE = "#257de0"
SERIE_2 = "#f47230"
"""Segunda serie: el siguiente color del orden categórico fijo (nunca se cicla)."""
TEXTO = "#191919"
TEXTO_2 = "#666666"
DIVERGENTE = ("#257de0", "#efefef", "#ec4647")
"""Polos azul y rojo con punto medio gris (la paleta divergente de la guía): para correlaciones."""
REJILLA = "#e7e7e7"
EJE = "#c2c2c2"


def estilo() -> None:
    """Aplica el estilo del proyecto a matplotlib."""
    mpl.rcParams.update(
        {
            "figure.dpi": 100,
            "savefig.dpi": 200,
            "savefig.bbox": "tight",
            "font.size": 10,
            "text.color": TEXTO,
            "axes.labelcolor": TEXTO_2,
            "axes.edgecolor": EJE,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": REJILLA,
            "grid.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.color": TEXTO_2,
            "ytick.color": TEXTO_2,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
        }
    )


def mapa_divergente() -> mpl.colors.LinearSegmentedColormap:
    """El mapa de color divergente: rojo (negativo), gris (cero) y azul (positivo)."""
    return mpl.colors.LinearSegmentedColormap.from_list(
        "divergente", [DIVERGENTE[2], DIVERGENTE[1], DIVERGENTE[0]]
    )


def pie_fuente(fig: plt.Figure, texto: str, y: float = -0.09) -> None:
    """Agrega el pie de fuente que exigen los términos del INEGI (FUENTES.md §1).

    `y` es la altura del pie en coordenadas de la figura: por defecto queda debajo de los ejes y
    sus etiquetas; un mapa sin ejes lo puede subir.
    """
    fig.text(0.0, y, texto, ha="left", va="top", fontsize=8, color=TEXTO_2)


def guardar(fig: plt.Figure, nombre: str) -> Path:
    """Guarda la figura en `reports/figuras/<nombre>.png`."""
    config.FIGURAS.mkdir(parents=True, exist_ok=True)
    ruta = config.FIGURAS / f"{nombre}.png"
    fig.savefig(ruta)
    return ruta


def tabla(df: pd.DataFrame, formatos: dict[str, str], indice: str | None = None) -> pd.DataFrame:
    """Copia de `df` para mostrar en un notebook, con las columnas de `formatos` como texto.

    Se usa en lugar del `Styler` de pandas, cuya salida cambia en cada corrida (le pone un id al
    azar a la tabla): así, volver a ejecutar un notebook no cambia sus salidas. Los pesos negativos
    salen como "−$1,234".

    Args:
        df: la tabla original, que no se modifica.
        formatos: columna → formato de `str.format`, por ejemplo `"${:,.0f}"` o `"{:.3f}"`.
        indice: columna que se usa como índice al mostrarla (por omisión, el índice de `df`).
    """
    out = df.copy()
    for col, fmt in formatos.items():
        out[col] = out[col].map(
            lambda v, fmt=fmt: "" if pd.isna(v) else fmt.format(v).replace("$-", "−$")
        )
    return out.set_index(indice) if indice else out
