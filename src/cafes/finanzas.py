"""Modelo financiero de la decisión de abrir (PLAN.md §8.2).

Por ahora tiene las fórmulas y las cifras preliminares del CE 2019 (PLAN.md §4.3). En la Fase 1
`supuestos()` las calculará directamente de los Censos Económicos.
"""

from dataclasses import dataclass

from cafes import config


def factor_anualidad(r: float = config.TASA_REAL, n: int = config.HORIZONTE_ANIOS) -> float:
    """FA(r, n) = (1 − (1 + r)^−n) / r: valor presente de 1 peso al año durante n años."""
    return (1 - (1 + r) ** -n) / r


@dataclass(frozen=True)
class Supuestos:
    """Supuestos por unidad, en pesos (preliminares: pesos de 2018, sin deflactar)."""

    pi: float  # utilidad económica anual
    inversion: float  # I
    recuperacion: float = 0.0  # R
    residual: float = 0.0  # V5
    tasa: float = config.TASA_REAL
    horizonte: int = config.HORIZONTE_ANIOS

    @property
    def g(self) -> float:
        """G = π × FA(r, n)."""
        return self.pi * factor_anualidad(self.tasa, self.horizonte)


PRELIMINARES_CE2019 = Supuestos(pi=182_103, inversion=364_787)
"""Cifras preliminares de PLAN.md §4.3 (elaboración propia con datos del CE 2019, `inegi_ce2019`)."""


def umbral(s: Supuestos = PRELIMINARES_CE2019) -> float:
    """t* = (I − R) / (G + V5 − R): la probabilidad de sobrevivir a partir de la cual conviene abrir."""
    return (s.inversion - s.recuperacion) / (s.g + s.residual - s.recuperacion)


def ve(p, s: Supuestos = PRELIMINARES_CE2019):
    """VE = p·(G + V5 − R) − (I − R): valor esperado de abrir con probabilidad de sobrevivir p."""
    return p * (s.g + s.residual - s.recuperacion) - (s.inversion - s.recuperacion)
