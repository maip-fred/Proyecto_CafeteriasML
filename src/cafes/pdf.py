"""Markdown → PDF con citas APA 7, para la propuesta y el reporte (PLAN.md D11 y §1.4.12).

Las citas se escriben como `[@clave]` y pandoc las resuelve con `referencias.bib` y
`estilos/apa.csl`. La lista de referencias sale en el bloque `::: {#refs}`. Si una cita no existe
en el .bib, pandoc avisa y `--fail-if-warnings` detiene la generación.
"""

import re
import subprocess
from pathlib import Path

from cafes import config

BIB = config.RAIZ / "referencias.bib"
CSL = config.RAIZ / "estilos" / "apa.csl"

# Extensiones de pandoc que se apagan porque el texto usa $ para pesos y no hay fórmulas TeX. La que
# se enciende deja empezar una lista sin renglón en blanco antes, como en GitHub.
FORMATO = (
    "markdown-tex_math_dollars-raw_tex-superscript-subscript+lists_without_preceding_blankline"
)

_CSS = """
@page {{
  size: Letter;
  margin: 2.0cm 2.0cm 2.2cm 2.0cm;
  @bottom-left {{ content: "{pie}"; font: 7.5pt "Ubuntu Sans", "DejaVu Sans", sans-serif; color: #7a8a94; }}
  @bottom-right {{ content: "Página " counter(page) " de " counter(pages); font: 7.5pt "Ubuntu Sans", "DejaVu Sans", sans-serif; color: #7a8a94; }}
}}
html {{ font-family: "Ubuntu Sans", "DejaVu Sans", sans-serif; font-size: 9.6pt; line-height: 1.42; color: #1d2a33; }}
body {{ margin: 0; }}
h1 {{ font-size: 23pt; color: #1f4e5f; margin: 0 0 2pt 0; line-height: 1.15; }}
h1 + h2 {{ font-size: 15pt; color: #3a5f70; font-weight: 500; border: none; margin: 0 0 4pt 0; padding: 0; }}
h1 + h2 + p {{ font-size: 8.4pt; color: #6b7b85; margin: 0 0 12pt 0; }}
h2 {{ font-size: 14pt; color: #1f4e5f; margin: 18pt 0 6pt 0; padding-bottom: 3pt; border-bottom: 1px solid #cfe0e6; break-after: avoid; }}
h3 {{ font-size: 11pt; color: #2b5d6e; margin: 12pt 0 4pt 0; break-after: avoid; }}
p {{ margin: 0 0 6pt 0; }}
ul, ol {{ margin: 0 0 6pt 0; padding-left: 16pt; }}
li {{ margin-bottom: 2pt; }}
li > p {{ margin: 0; }}
blockquote {{ margin: 8pt 0; padding: 7pt 11pt; background: #eaf3f6; border-left: 4px solid #1f4e5f; color: #1d2a33; break-inside: avoid; }}
blockquote p:last-child, blockquote ol:last-child, blockquote ul:last-child {{ margin-bottom: 0; }}
table {{ width: 100%; border-collapse: collapse; margin: 4pt 0 10pt 0; font-size: 8.3pt; line-height: 1.32; }}
th {{ background: #e3eef2; color: #1f4e5f; text-align: left; font-weight: 700; }}
th, td {{ border: 1px solid #c9dbe2; padding: 3.5pt 5pt; vertical-align: top; }}
tr {{ break-inside: avoid; }}
thead {{ display: table-header-group; }}
code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.2pt; background: #f1f4f6; padding: 0 2pt; border-radius: 2pt; }}
pre {{ background: #f4f7f9; border: 1px solid #dde6ea; padding: 7pt 9pt; font-size: 7.6pt; line-height: 1.35; break-inside: avoid; }}
pre code {{ background: none; padding: 0; font-size: inherit; }}
a {{ color: #1f4e5f; text-decoration: none; overflow-wrap: anywhere; }}
strong {{ color: #13323d; }}
nav.toc {{ margin: 6pt 0 4pt 0; padding: 7pt 11pt; border: 1px solid #cfe0e6; break-inside: avoid; }}
nav.toc p {{ font-weight: 700; color: #1f4e5f; margin-bottom: 3pt; }}
nav.toc ol {{ columns: 2; column-gap: 18pt; list-style: none; padding-left: 0; margin: 0; font-size: 8.6pt; }}
nav.toc li {{ margin-bottom: 1.5pt; }}
#refs {{ font-size: 8pt; line-height: 1.3; }}
#refs .csl-entry {{ padding-left: 1.6em; text-indent: -1.6em; margin-bottom: 3pt; overflow-wrap: anywhere; }}
"""


def css(pie: str, extra: str = "") -> str:
    """La hoja de estilo común, con el pie de página `pie` y reglas `extra` al final."""
    return _CSS.format(pie=pie) + extra


def a_html(md: Path | str, desde_texto: bool = False) -> str:
    """Convierte Markdown a un fragmento HTML con las citas resueltas (falla ante cualquier advertencia).

    Args:
        md: la ruta del Markdown o, con `desde_texto=True`, el texto mismo.
        desde_texto: si `md` es el texto y no una ruta.
    """
    import pypandoc

    cmd = [
        pypandoc.get_pandoc_path(),
        *([] if desde_texto else [str(md)]),
        "-f",
        FORMATO,
        "-t",
        "html5",
        "--citeproc",
        f"--bibliography={BIB}",
        f"--csl={CSL}",
        "--metadata=lang:es-MX",
        "--metadata=link-citations:true",
        "--columns=100000",  # sin esto pandoc reparte los anchos de las tablas según los guiones
        "--fail-if-warnings",
    ]
    res = subprocess.run(
        cmd,
        input=md if desde_texto else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise SystemExit(f"pandoc falló:\n{res.stderr}")
    return res.stdout


def indice(cuerpo: str, extras: tuple[str, ...] = ("Referencias",)) -> str:
    """Índice con las secciones de nivel 2 que empiezan con número, más las de `extras`."""
    items = []
    for ident, texto in re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', cuerpo, flags=re.S):
        nombre = re.sub(r"<[^>]+>", "", texto).strip()
        if nombre[:1].isdigit() or nombre in extras:
            items.append(f'<li><a href="#{ident}">{nombre}</a></li>')
    return f'<nav class="toc"><p>Contenido</p><ol>{"".join(items)}</ol></nav>'


def documento(cuerpo: str, titulo: str, extras: tuple[str, ...] = ("Referencias",)) -> str:
    """El HTML completo, con el índice en el marcador `<!-- TOC -->` (ver `indice`).

    Raises:
        SystemExit: si falta el marcador del índice.
    """
    if "<!-- TOC -->" not in cuerpo:
        raise SystemExit("Falta el marcador <!-- TOC --> en el Markdown")
    cuerpo = cuerpo.replace("<!-- TOC -->", indice(cuerpo, extras))
    return (
        '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
        f"<title>{titulo}</title></head><body>{cuerpo}</body></html>"
    )


def escribir(html: str, salida: Path, base: Path, hoja: str) -> None:
    """Escribe el PDF; `base` resuelve las rutas relativas de las figuras."""
    import weasyprint

    weasyprint.HTML(string=html, base_url=str(base)).write_pdf(
        salida, stylesheets=[weasyprint.CSS(string=hoja)]
    )
