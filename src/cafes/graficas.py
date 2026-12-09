"""Estilo común de las figuras (PNG a 200 dpi para el reporte, PLAN.md §1.4 regla 7).

Paleta por defecto de la guía de visualización: una serie va en azul; el texto, en tinta
neutra, nunca del color de la serie; la cuadrícula y los ejes son tenues.
"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

from cafes import config

SERIE = "#257de0"
SERIE_2 = "#f47230"
"""Segunda serie: el siguiente color del orden categórico fijo (nunca se cicla)."""
TEXTO = "#191919"
TEXTO_2 = "#666666"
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


def pie_fuente(fig: plt.Figure, texto: str) -> None:
    """Agrega el pie de fuente que exigen los términos del INEGI (FUENTES.md §1)."""
    fig.text(0.0, -0.09, texto, ha="left", va="top", fontsize=8, color=TEXTO_2)


def guardar(fig: plt.Figure, nombre: str) -> Path:
    """Guarda la figura en `reports/figuras/<nombre>.png`."""
    config.FIGURAS.mkdir(parents=True, exist_ok=True)
    ruta = config.FIGURAS / f"{nombre}.png"
    fig.savefig(ruta)
    return ruta
