"""Escritura segura de archivos que se publican en `data/manual/` (README, "Reproducir todo").

Volver a correr un notebook o una receta nunca debe cambiar en silencio un archivo ya publicado:
si la versión regenerada no coincide con la publicada, es un error que hay que investigar.
"""

import io
from pathlib import Path

import pandas as pd


def escribir_o_verificar(df: pd.DataFrame, ruta: Path, **to_csv) -> str:
    """Escribe `df` en `ruta` si no existe; si existe, comprueba que sea idéntico y no lo toca.

    Args:
        df: la tabla regenerada.
        ruta: el archivo publicado.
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
    if not publicado.equals(nuevo):
        raise ValueError(f"{ruta.name} ya existe y no coincide con la versión regenerada")
    return "coincide"
