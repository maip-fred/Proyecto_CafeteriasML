"""Compara las tablas recién generadas con las publicadas (README, paso 6; `just comparar`).

Volver a correr los notebooks reescribe las tablas, y `git status` las marca como cambiadas aunque
solo se haya movido el último decimal: un random forest suma en paralelo y el orden de la suma
varía. Aquí se comparan los números, no los bytes, y se dice en una línea si salió lo mismo.
"""

import io
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from cafes import config

CARPETAS = ("reports/tablas", "data/manual")
TOLERANCIA = 1e-6  # relativa, y absoluta para los números menores que 1


def diferencias(
    publicada: pd.DataFrame, nueva: pd.DataFrame, tolerancia: float = TOLERANCIA
) -> tuple[list[str], float]:
    """Compara dos tablas leídas como texto.

    Args:
        publicada: la tabla del último commit.
        nueva: la tabla de la carpeta de trabajo.
        tolerancia: cuánto puede diferir un número, como fracción de su tamaño.

    Returns:
        Los cambios de verdad, uno por columna, y la mayor diferencia relativa entre números.
    """
    if list(publicada.columns) != list(nueva.columns):
        return ["cambiaron las columnas"], np.inf
    if len(publicada) != len(nueva):
        return [f"tenía {len(publicada)} filas y ahora tiene {len(nueva)}"], np.inf
    cambios, mayor = [], 0.0
    for col in publicada.columns:
        x = pd.to_numeric(publicada[col], errors="coerce")
        y = pd.to_numeric(nueva[col], errors="coerce")
        numero = np.isfinite(x) & np.isfinite(y)
        distancia = ((x - y).abs() / x.abs().clip(lower=1))[numero]
        mayor = max(mayor, float(distancia.max()) if len(distancia) else 0.0)
        malas = (~numero & (publicada[col] != nueva[col])).to_numpy(copy=True)
        malas[numero.to_numpy()] = (distancia > tolerancia).to_numpy()
        if malas.any():
            i = int(np.flatnonzero(malas)[0])
            cambios.append(
                f"columna «{col}», {malas.sum()} de {len(nueva)} filas; la primera pasó de "
                f"{publicada[col].iloc[i]!r} a {nueva[col].iloc[i]!r}"
            )
    return cambios, mayor


def _git(*args: str, raiz: Path) -> str:
    """La salida de un comando de git en el repositorio."""
    return subprocess.run(
        ["git", *args], cwd=raiz, capture_output=True, text=True, encoding="utf-8", check=True
    ).stdout


def comparar(raiz: Path = config.RAIZ) -> tuple[int, dict[str, list[str]], float]:
    """Compara cada tabla publicada en el último commit con la de la carpeta de trabajo.

    Returns:
        Cuántas tablas se compararon, los cambios por archivo y la mayor diferencia entre números.
    """
    archivos = [
        a for a in _git("ls-tree", "-r", "-z", "--name-only", "HEAD", *CARPETAS, raiz=raiz).split("\0")
        if a.endswith(".csv")
    ]  # fmt: skip
    cambios, mayor = {}, 0.0
    for archivo in archivos:
        if not (raiz / archivo).exists():
            cambios[archivo] = ["falta en la carpeta"]
            continue
        antes = _git("show", f"HEAD:{archivo}", raiz=raiz)
        ahora = (raiz / archivo).read_text(encoding="utf-8")
        if antes == ahora:
            continue
        tablas = [
            pd.read_csv(io.StringIO(t), dtype=str, keep_default_na=False) for t in (antes, ahora)
        ]
        lista, distancia = diferencias(*tablas)
        if lista:
            cambios[archivo] = lista
        else:
            mayor = max(mayor, distancia)
    return len(archivos), cambios, mayor


def main() -> int:
    """Imprime el veredicto; devuelve 1 si algún resultado cambió."""
    n, cambios, mayor = comparar()
    if not cambios:
        print(f"BIEN: las {n} tablas dan los mismos resultados que las publicadas.")
        if mayor:
            print(f"La mayor diferencia entre dos números es de {mayor:.0e}: solo es redondeo.")
        return 0
    print(f"REVISAR: {len(cambios)} de {n} tablas no dan lo mismo que las publicadas.")
    for archivo, lista in cambios.items():
        print(f"\n{archivo}")
        for cambio in lista:
            print(f"  - {cambio}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
