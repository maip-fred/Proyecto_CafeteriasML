"""Escribe en FUENTES.md la lista completa de referencias (APA 7), generada desde referencias.bib.

Uso, desde la carpeta del proyecto:

    uv run --no-project --python 3.13 --with pypandoc_binary python estilos/listar_referencias.py

Reemplaza lo que haya entre los marcadores REFERENCIAS:INICIO y REFERENCIAS:FIN de FUENTES.md.
Así la lista legible en GitHub nunca se desfasa del .bib. Falla ante cualquier advertencia de pandoc.
"""

import re
import subprocess
from pathlib import Path

import pypandoc

RAIZ = Path(__file__).resolve().parent.parent
BIB = RAIZ / "referencias.bib"
CSL = RAIZ / "estilos" / "apa.csl"
FUENTES = RAIZ / "FUENTES.md"
INICIO, FIN = "<!-- REFERENCIAS:INICIO -->", "<!-- REFERENCIAS:FIN -->"


def lista_apa() -> str:
    """Devuelve todas las entradas del .bib formateadas en APA 7, una por párrafo, en Markdown."""
    cmd = [
        pypandoc.get_pandoc_path(),
        "-f",
        "markdown",
        "-t",
        "gfm-raw_html",
        "--citeproc",
        f"--bibliography={BIB}",
        f"--csl={CSL}",
        "--metadata=lang:es-MX",
        "--wrap=none",
        "--fail-if-warnings",
    ]
    entrada = "---\nnocite: |\n  @*\n---\n"  # nocite en YAML para que pandoc incluya todo el .bib
    res = subprocess.run(cmd, input=entrada, capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        raise SystemExit(f"pandoc falló:\n{res.stderr}")
    return res.stdout.strip()


def main():
    """Regenera la sección de referencias de FUENTES.md entre sus marcadores."""
    texto = FUENTES.read_text(encoding="utf-8")
    if INICIO not in texto or FIN not in texto:
        raise SystemExit(f"Faltan los marcadores {INICIO} / {FIN} en {FUENTES.name}")
    bloque = f"{INICIO}\n<!-- Generado por estilos/listar_referencias.py: no editar a mano. -->\n\n{lista_apa()}\n\n{FIN}"
    nuevo = re.sub(re.escape(INICIO) + r".*?" + re.escape(FIN), lambda _: bloque, texto, flags=re.S)
    FUENTES.write_text(nuevo, encoding="utf-8")
    print(f"Referencias escritas en {FUENTES}")


if __name__ == "__main__":
    main()
