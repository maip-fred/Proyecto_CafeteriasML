"""Normalización de nombres, nombres genéricos, cadenas y subtipo (PLAN.md §7.2).

La razón social se usa solo para comparar (¿es la misma?, ¿es persona moral?) y nunca se guarda
ni se imprime: la de una persona física es un dato personal.
"""

import re
import unicodedata
from pathlib import Path

import pandas as pd

from cafes import config

UMBRAL_CADENA = 5
"""Unidades de la 722515 en la CDMX, en la misma edición, a partir de las cuales hay cadena."""

CADENAS_MANUALES = [
    "starbucks",
    "cielito querido",
    "punta del cielo",
    "the italian coffee company",
    "finca santa veracruz",
]
"""Marcas que se tratan como cadena aunque tengan menos de cinco unidades (PLAN.md §7.2)."""

GENERICOS_BASE = {
    "cafeteria",
    "cafeteria sin nombre",
    "cafe",
    "jugos y licuados",
    "fuente de sodas",
    "neveria",
    "paleteria",
    "sin nombre",
    "cafeterias fuentes de sodas neverias refresquerias y similares",
}
"""Nombres genéricos de PLAN.md §7.2. Se suman a los de `data/manual/nombres_genericos.csv`."""

VOCABULARIO_GENERICO = set(
    """
    y o de del la el los las con sin nombre similar similares puesto venta local expendio
    cafe cafeteria cafeterias neveria neverias nieves paleteria paleterias paletas helados
    fuente fuentes soda sodas refresqueria refresquerias jugueria jugo jugos licuado licuados
    agua aguas frescas fruta frutas coctel cocteles cockteles naranja tortas ensaladas
    desayuno desayunos desayunador cooperativa escolar saludable
    """.split()
)
"""Palabras que solo describen el giro. Un nombre hecho **solo** de estas palabras es genérico
("puesto de jugos y licuados sin nombre", "cooperativa escolar"). Se agregó el 2026-12-09 al ver
que esos nombres se contaban como cadena (`reports/tablas/gate0_cadenas.csv`)."""

_SOCIETARIO = re.compile(
    r"\b(?:sa|sab|sapi|sas|sc|ac|iap|s de rl|s en c|s de pr de rl|spr de rl|sociedad|asociacion)\b"
    r"(?:\s+de\s+(?:cv|rl de cv|rl|ip|rl mi))?\s*$"
)
_PERSONA_MORAL = re.compile(
    r"\b(?:sa|sab|sapi|sas|sc|ac|iap|s de rl|s en c|spr de rl|sociedad|asociacion|cooperativa)\b"
)


def normalizar(texto: str | None, quitar_sufijos: bool = False) -> str:
    """Normaliza un nombre: minúsculas, sin acentos, sin puntuación y con espacios simples.

    Los puntos se quitan sin dejar espacio, para que "S.A. DE C.V." quede como "sa de cv".

    Args:
        texto: el nombre original; None o vacío da "".
        quitar_sufijos: si es True, quita al final el sufijo societario ("sa de cv", "s de rl", …).
    """
    if texto is None or (isinstance(texto, float) and pd.isna(texto)) or texto is pd.NA:
        return ""
    t = unicodedata.normalize("NFKD", str(texto).lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace(".", "")
    t = re.sub(r"[^a-z0-9ñ]+", " ", t).strip()
    t = re.sub(r"\s+", " ", t)
    if quitar_sufijos:
        t = _SOCIETARIO.sub("", t).strip()
    return t


def es_persona_moral(razon_social: str | None) -> bool:
    """Indica si una razón social es de una persona moral (tiene un sufijo societario)."""
    return bool(_PERSONA_MORAL.search(normalizar(razon_social)))


def cargar_genericos(ruta: Path | None = None) -> set[str]:
    """Devuelve los nombres genéricos normalizados: la lista base más `nombres_genericos.csv`."""
    ruta = ruta or config.MANUAL / "nombres_genericos.csv"
    genericos = set(GENERICOS_BASE)
    if ruta.exists():
        genericos |= {normalizar(n) for n in pd.read_csv(ruta, dtype=str)["nombre_normalizado"]}
    return genericos


def es_generico(nombre_norm: str, genericos: set[str]) -> bool:
    """Indica si un nombre es genérico: vacío, en la lista o hecho solo de `VOCABULARIO_GENERICO`."""
    if nombre_norm == "" or nombre_norm in genericos:
        return True
    return set(nombre_norm.split()) <= VOCABULARIO_GENERICO


def marcar_cadenas(
    df: pd.DataFrame,
    genericos: set[str],
    manuales: list[str] | None = None,
    revisadas: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Marca qué establecimientos de la clase 722515 pertenecen a una cadena (PLAN.md §7.2).

    Una unidad es de cadena si se cumple cualquiera de estas condiciones:

    1. **Marca:** su nombre normalizado, si no es genérico, tiene 5 o más unidades de la 722515.
    2. **Razón social:** es de una persona moral con 5 o más unidades de la 722515.
    3. **Lista manual:** su nombre contiene una marca de `CADENAS_MANUALES`.

    `revisadas` (de `cadenas_revisadas.csv`) tiene la última palabra sobre las marcas que lista.

    Args:
        df: unidades de la 722515 de una edición, con `nom_estab` y `raz_social`.
        genericos: nombres genéricos normalizados.
        manuales: marcas de la lista manual; por defecto, `CADENAS_MANUALES`.
        revisadas: tabla con `marca_normalizada` y `es_cadena` (sí/no).

    Returns:
        DataFrame con el mismo índice y las columnas `nombre_norm`, `es_cadena` y `motivo_cadena`.
    """
    manuales = CADENAS_MANUALES if manuales is None else manuales
    nombre = df["nom_estab"].map(normalizar)
    rs = df["raz_social"].map(lambda x: normalizar(x, quitar_sufijos=True))
    pm = df["raz_social"].map(es_persona_moral)

    generico = nombre.map(lambda n: es_generico(n, genericos))
    n_marca = nombre.map(nombre[~generico].value_counts()).fillna(0)
    por_marca = ~generico & (n_marca >= UMBRAL_CADENA)
    rs_pm = rs.where(pm & (rs != ""))
    n_rs = rs_pm.map(rs_pm.value_counts()).fillna(0)
    por_rs = n_rs >= UMBRAL_CADENA
    por_lista = nombre.map(lambda n: any(m in n for m in manuales))

    motivo = pd.Series("", index=df.index)
    motivo = motivo.mask(por_lista, "lista").mask(por_rs & (motivo == ""), "razon_social")
    motivo = motivo.mask(por_marca & (motivo == ""), "marca")
    es_cadena = por_marca | por_rs | por_lista

    if revisadas is not None and len(revisadas):
        decision = dict(
            zip(
                revisadas["marca_normalizada"].map(normalizar),
                revisadas["es_cadena"].str.strip().str.lower().isin(["si", "sí", "true", "1"]),
                strict=True,
            )
        )
        revisado = nombre.map(decision)
        es_cadena = revisado.where(revisado.notna(), es_cadena).astype(bool)
        motivo = motivo.mask(revisado.notna(), "revision_manual")
    return pd.DataFrame({"nombre_norm": nombre, "es_cadena": es_cadena, "motivo_cadena": motivo})


def subtipo(nombre_norm: str) -> str:
    """Clasifica por palabras clave dentro de la clase mixta 722515 (para el EDA y el Plan B)."""
    if re.search(r"\b(?:cafe|cafeteria|coffee|espresso|barista)\b", nombre_norm):
        return "cafe"
    if re.search(r"\b(?:neveria|paleteria|helados?|nieves?|michoacana)\b", nombre_norm):
        return "neveria_paleteria"
    if re.search(r"\b(?:jugos?|licuados?|smoothies?|frutas?)\b", nombre_norm):
        return "jugos_licuados"
    if re.search(r"\b(?:fuente de sodas|refresqueria|aguas frescas)\b", nombre_norm):
        return "fuente_sodas"
    return "otro"
