"""Escritura segura de archivos que se publican en `data/manual/` (README, "Reproducir todo").

Volver a correr un notebook o una receta nunca debe cambiar en silencio un archivo ya publicado:
si la versión regenerada no coincide con la publicada, es un error que hay que investigar.
"""

import io
from pathlib import Path

import pandas as pd


def _iguales(a: pd.DataFrame, b: pd.DataFrame, tolerancia: float) -> bool:
    """Las mismas columnas y filas; los números, hasta `tolerancia`, y lo demás, idéntico."""
    if a.equals(b):
        return True
    if tolerancia == 0 or list(a.columns) != list(b.columns) or len(a) != len(b):
        return False
    for col in a.columns:
        x, y = pd.to_numeric(a[col], errors="coerce"), pd.to_numeric(b[col], errors="coerce")
        numero = x.notna() & y.notna()
        if not (a.loc[~numero, col] == b.loc[~numero, col]).all():
            return False
        if ((x - y).abs()[numero] > tolerancia).any():
            return False
    return True


def escribir_o_verificar(df: pd.DataFrame, ruta: Path, tolerancia: float = 0.0, **to_csv) -> str:
    """Escribe `df` en `ruta` si no existe; si existe, comprueba que sea idéntico y no lo toca.

    Args:
        df: la tabla regenerada.
        ruta: el archivo publicado.
        tolerancia: cuánto puede diferir un número. Hace falta donde el cálculo suma en paralelo
            (un random forest): el orden de la suma cambia entre corridas y, con él, el último
            decimal. El texto y los sí o no siempre tienen que ser idénticos.
        **to_csv: opciones para `DataFrame.to_csv`, por ejemplo `float_format`. Se usan igual al
            escribir y al comparar, así que la comparación es sobre el texto que quedaría.

    Returns:
        "escrito" o "coincide".

    Raises:
        ValueError: si el archivo existe y su contenido es distinto.
    """
    texto = df.to_csv(index=False, **to_csv)
    if not ruta.exists():
        ruta.write_text(texto, encoding="utf-8")
        return "escrito"
    publicado = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    nuevo = pd.read_csv(io.StringIO(texto), dtype=str, keep_default_na=False)
    if not _iguales(publicado, nuevo, tolerancia):
        raise ValueError(f"{ruta.name} ya existe y no coincide con la versión regenerada")
    return "coincide"
