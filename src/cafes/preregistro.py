"""Lo que se congela en `preregistro.md`: la etiqueta, la lista de variables y el modelo (PLAN.md §10.8 y §11.6).

Cada dato se escribe **una sola vez**, en una línea de formato fijo que el código lee después:

| Sección | Línea | La lee |
|---|---|---|
| §3 | `**Etiqueta principal:** `y_…`` | `etiqueta.congelada()` |
| §7 | `**Variables del modelo (n):** `a`, `b`, …` | `variables_congeladas()` |
| §7 | `**SHA-256 de `reports/tablas/seleccion_variables.csv`:** `…`` | `variables_congeladas()` |
| §12 | `**SHA-256 de `models/modelo_b.joblib`:** `…`` | `hash_modelo_b()` (el backtest [Nv2]) |
| §13 | `**SHA-256 de `models/modelo_final.joblib`:** `…`` | `particion.hash_registrado()` (el candado del test) |

Escribir nunca reemplaza un valor ya congelado por otro distinto: falla. Volver a escribir el mismo
valor no hace nada. Los tags de git (`preregistro`, `modelo-congelado`) se ponen a mano en el PR,
después del commit que escribe la línea (PLAN.md §10.8 y §11.6).

Uso (PENDIENTES #37, en este orden):

    uv run python -m cafes.preregistro etiqueta y_enlace_rs   # al cerrar el Gate 0
    uv run python -m cafes.preregistro variables               # tras los pasos 2 y 3 (04 §14)
    uv run python -m cafes.preregistro modelo                  # tras el notebook 05
"""

import argparse
import hashlib
import re
from pathlib import Path

import pandas as pd

from cafes import config, etiqueta, particion

RUTA = config.RAIZ / "preregistro.md"
RUTA_SELECCION = config.TABLAS / "seleccion_variables.csv"

PENDIENTE_ETIQUETA = "**Etiqueta principal:** _(pendiente del Gate 0)_"
PENDIENTE_VARIABLES = "**Variables del modelo:** _(pendiente de los pasos 2 y 3)_"
PENDIENTE_HASH_VARIABLES = "**SHA-256 de `reports/tablas/seleccion_variables.csv`:** _(pendiente)_"
PENDIENTE_HASH_MODELO = "**SHA-256 de `models/modelo_final.joblib`:** _(pendiente)_"
PENDIENTE_HASH_MODELO_B = "**SHA-256 de `models/modelo_b.joblib`:** _(pendiente)_"
RUTA_MODELO_B = config.RAIZ / "models" / "modelo_b.joblib"

_PATRON_VARIABLES = re.compile(r"\*\*Variables del modelo \((\d+)\):\*\*\s*(.+)")
_PATRON_HASH_MODELO_B = re.compile(
    r"\*\*SHA-256 de `models/modelo_b\.joblib`:\*\*\s*`([0-9a-f]{64})`"
)
_PATRON_HASH_VARIABLES = re.compile(
    r"\*\*SHA-256 de `reports/tablas/seleccion_variables\.csv`:\*\*\s*`([0-9a-f]{64})`"
)


def sha256(ruta: Path) -> str:
    """El SHA-256 de un archivo."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def sha256_texto(ruta: Path) -> str:
    """El SHA-256 de un archivo de texto con los finales de línea normalizados a LF.

    Así, la tabla de la selección da el mismo hash en un clon de Windows (`core.autocrlf`).
    """
    return hashlib.sha256(Path(ruta).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _reemplazar(ruta: Path, viejo: str, nuevo: str) -> None:
    """Cambia la línea `viejo` (que debe aparecer exactamente una vez) por `nuevo`."""
    texto = ruta.read_text(encoding="utf-8")
    if texto.count(viejo) != 1:
        raise ValueError(f"{ruta.name}: la línea pendiente no aparece una sola vez: {viejo}")
    ruta.write_text(texto.replace(viejo, nuevo), encoding="utf-8")


def escribir_etiqueta(y: str, ruta: Path = RUTA) -> bool:
    """Congela la etiqueta principal (§3). Devuelve True si escribió algo.

    Raises:
        ValueError: si `y` no es una de las candidatas o si ya hay otra etiqueta congelada.
    """
    if y not in particion.ETIQUETAS_CANDIDATAS:
        raise ValueError(f"{y} no es una etiqueta candidata")
    actual = etiqueta.congelada(ruta)
    if actual == y:
        return False
    if actual is not None:
        raise ValueError(f"Ya está congelada otra etiqueta: {actual}")
    _reemplazar(ruta, PENDIENTE_ETIQUETA, f"**Etiqueta principal:** `{y}`")
    return True


def lista_de_tabla(ruta_tabla: Path = RUTA_SELECCION) -> list[str]:
    """Las variables que entran, en el orden de la tabla final de la selección (`seleccion.tabla_final`)."""
    t = pd.read_csv(ruta_tabla)
    return t.loc[t["entra"].astype(bool), "variable"].tolist()


def escribir_variables(ruta_tabla: Path = RUTA_SELECCION, ruta: Path = RUTA) -> bool:
    """Congela la lista de variables (§7): la lista y el SHA-256 de la tabla de la selección.

    Raises:
        ValueError: si ya hay otra lista congelada.
    """
    lista, h = lista_de_tabla(ruta_tabla), sha256_texto(ruta_tabla)
    texto = ruta.read_text(encoding="utf-8")
    m = _PATRON_HASH_VARIABLES.search(texto)
    if m is not None:
        if m.group(1) == h:
            return False
        raise ValueError("Ya está congelada otra lista de variables (otro SHA-256)")
    _reemplazar(
        ruta,
        PENDIENTE_VARIABLES,
        f"**Variables del modelo ({len(lista)}):** " + ", ".join(f"`{v}`" for v in lista),
    )
    _reemplazar(
        ruta, PENDIENTE_HASH_VARIABLES, PENDIENTE_HASH_VARIABLES.replace("_(pendiente)_", f"`{h}`")
    )
    return True


def variables_congeladas(ruta_tabla: Path = RUTA_SELECCION, ruta: Path = RUTA) -> list[str] | None:
    """La lista de variables congelada en §7, o None si sigue pendiente.

    Raises:
        ValueError: si la tabla de la selección ya no es la que se congeló (su SHA-256 cambió) o si
            la lista escrita no coincide con la tabla.
    """
    texto = ruta.read_text(encoding="utf-8")
    m = _PATRON_HASH_VARIABLES.search(texto)
    if m is None:
        return None
    if not Path(ruta_tabla).exists() or sha256_texto(ruta_tabla) != m.group(1):
        raise ValueError(
            "La tabla de la selección cambió después de congelar la lista de variables"
        )
    lista = lista_de_tabla(ruta_tabla)
    escrita = _PATRON_VARIABLES.search(texto)
    if escrita is None or re.findall(r"`([a-z0-9_]+)`", escrita.group(2)) != lista:
        raise ValueError(
            "La lista escrita en el preregistro no coincide con la tabla de la selección"
        )
    return lista


def escribir_hash_modelo(ruta_modelo: Path = particion.RUTA_MODELO, ruta: Path = RUTA) -> bool:
    """Escribe el SHA-256 del modelo congelado (§13), que abre el candado del test.

    Raises:
        ValueError: si ya hay otro SHA-256 registrado.
    """
    h = sha256(ruta_modelo)
    actual = particion.hash_registrado(ruta)
    if actual == h:
        return False
    if actual is not None:
        raise ValueError("Ya está registrado el SHA-256 de otro modelo")
    _reemplazar(
        ruta, PENDIENTE_HASH_MODELO, PENDIENTE_HASH_MODELO.replace("_(pendiente)_", f"`{h}`")
    )
    return True


def hash_modelo_b(ruta: Path = RUTA) -> str | None:
    """El SHA-256 del modelo del backtest congelado en §12 [Nv2], o None si sigue pendiente."""
    m = _PATRON_HASH_MODELO_B.search(ruta.read_text(encoding="utf-8"))
    return None if m is None else m.group(1)


def escribir_hash_modelo_b(ruta_modelo: Path = RUTA_MODELO_B, ruta: Path = RUTA) -> bool:
    """Escribe el SHA-256 del modelo del backtest (§12) [Nv2], antes de abrir el test.

    Raises:
        ValueError: si ya hay otro SHA-256 registrado.
    """
    h = sha256(ruta_modelo)
    actual = hash_modelo_b(ruta)
    if actual == h:
        return False
    if actual is not None:
        raise ValueError("Ya está registrado el SHA-256 de otro modelo del backtest")
    _reemplazar(
        ruta, PENDIENTE_HASH_MODELO_B, PENDIENTE_HASH_MODELO_B.replace("_(pendiente)_", f"`{h}`")
    )
    return True


def reiniciar(ruta: Path) -> None:
    """Devuelve a "pendiente" todo lo congelado en `ruta`: etiqueta, variables y los dos SHA-256.

    Solo lo usa el ensayo (`ensayo.preparar`), en **su copia** del repositorio, para recorrer el
    flujo completo con etiquetas al azar. Nunca se llama sobre el `preregistro.md` del proyecto.

    Raises:
        ValueError: si `ruta` es el preregistro de este repositorio.
    """
    if ruta.resolve() == RUTA.resolve():
        raise ValueError("reiniciar() solo se usa en la copia del ensayo")
    texto = ruta.read_text(encoding="utf-8")
    cambios = (
        (r"\*\*Etiqueta principal:\*\*\s*`y_[a-z_]+`", PENDIENTE_ETIQUETA),
        (r"\*\*Variables del modelo \(\d+\):\*\*[^\n]*", PENDIENTE_VARIABLES),
        (
            r"\*\*SHA-256 de `reports/tablas/seleccion_variables\.csv`:\*\*\s*`[0-9a-f]{64}`",
            PENDIENTE_HASH_VARIABLES,
        ),
        (
            r"\*\*SHA-256 de `models/modelo_final\.joblib`:\*\*\s*`[0-9a-f]{64}`",
            PENDIENTE_HASH_MODELO,
        ),
        (
            r"\*\*SHA-256 de `models/modelo_b\.joblib`:\*\*\s*`[0-9a-f]{64}`",
            PENDIENTE_HASH_MODELO_B,
        ),
    )
    for patron, pendiente in cambios:
        texto = re.sub(patron, lambda _m, p=pendiente: p, texto)
    ruta.write_text(texto, encoding="utf-8")


def estado(ruta: Path = RUTA, ruta_tabla: Path = RUTA_SELECCION) -> dict[str, str | None]:
    """Qué está congelado: la etiqueta, el número de variables y el SHA-256 de los modelos."""
    v = variables_congeladas(ruta_tabla, ruta)
    return {
        "etiqueta": etiqueta.congelada(ruta),
        "variables": None if v is None else str(len(v)),
        "modelo": particion.hash_registrado(ruta),
        "modelo_b": hash_modelo_b(ruta),
    }


def main(argv: list[str] | None = None) -> int:
    """Línea de comando: `etiqueta <y>`, `variables`, `modelo` o `estado`."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("que", choices=["etiqueta", "variables", "modelo", "modelo-b", "estado"])
    p.add_argument("valor", nargs="?", help="la etiqueta, con `etiqueta`")
    a = p.parse_args(argv)
    if a.que == "etiqueta":
        if not a.valor:
            p.error("falta la etiqueta")
        hecho = escribir_etiqueta(a.valor)
    elif a.que == "variables":
        hecho = escribir_variables()
    elif a.que == "modelo":
        hecho = escribir_hash_modelo()
    elif a.que == "modelo-b":
        hecho = escribir_hash_modelo_b()
    else:
        print(estado())
        return 0
    print("escrito en preregistro.md" if hecho else "ya estaba congelado con el mismo valor")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
