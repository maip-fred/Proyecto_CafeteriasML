"""La etiqueta congelada del Gate 0 (PLAN.md §7.5), para la selección, el modelado y la evaluación.

Mientras el Gate 0 no se cierre, `congelada()` devuelve None y los notebooks que usan la etiqueta
(la ruta L1, la permutación y el modelado) no corren sus cálculos reales: solo dicen que están
pendientes. El código se prueba con etiquetas al azar (`tests/`), que no tienen información.

Al cerrar el Gate 0 se escribe, en `preregistro.md` §3, una línea así:

    **Etiqueta principal:** `y_enlace_rs`

(con la etiqueta que haya elegido la regla), y se hace commit antes de correr el modelado.
"""

import re
from pathlib import Path

from cafes import config, particion

RUTA_PREREGISTRO = config.RAIZ / "preregistro.md"
_PATRON = re.compile(r"\*\*Etiqueta principal:\*\*\s*`(y_[a-z_]+)`")


def congelada(ruta: Path = RUTA_PREREGISTRO) -> str | None:
    """La etiqueta principal escrita en el preregistro, o None si el Gate 0 sigue abierto.

    Raises:
        ValueError: si la etiqueta escrita no es una de las cuatro candidatas.
    """
    m = _PATRON.search(ruta.read_text(encoding="utf-8"))
    if m is None:
        return None
    if m.group(1) not in particion.ETIQUETAS_CANDIDATAS:
        raise ValueError(f"La etiqueta del preregistro no es candidata: {m.group(1)}")
    return m.group(1)
