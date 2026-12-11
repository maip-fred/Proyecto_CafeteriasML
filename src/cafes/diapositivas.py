"""Las diapositivas de la exposición: `reports/diapositivas.html` → `reports/diapositivas.pdf` (PLAN.md §15.3).

Cada diapositiva es una `<section>` de 16:9. Los números son los mismos marcadores `{{ nombre }}` del
reporte (`reporte.CIFRAS`): salen de las tablas, nunca a mano. Mientras falte un resultado, su cifra
o su figura sale resaltada como pendiente; con `--final`, falla si queda alguna.

Uso: `just diapositivas` o `just diapositivas --final`.
"""

import argparse
import re
from pathlib import Path

from cafes import config, pdf, reporte

HTML = config.RAIZ / "reports" / "diapositivas.html"
PDF = config.RAIZ / "reports" / "diapositivas.pdf"

_PENDIENTE = re.compile(r"\[⟦([^⟧]+)⟧\]\{\.pendiente\}")
_FIGURA = re.compile(r'<img src="([^"]+)"[^>]*>')

CSS = """
@page { size: 338mm 190mm; margin: 0; }
html { font-family: "Ubuntu Sans", "DejaVu Sans", sans-serif; font-size: 19pt; line-height: 1.35; color: #1d2a33; }
body { margin: 0; }
section { width: 338mm; height: 190mm; box-sizing: border-box; padding: 15mm 19mm 13mm 19mm; position: relative; break-after: page; overflow: hidden; }
section:last-of-type { break-after: auto; }
h1 { font-size: 31pt; line-height: 1.16; margin: 0 0 8mm 0; color: #1f4e5f; max-width: 290mm; }
p { margin: 0 0 4mm 0; }
ul { margin: 0; padding-left: 7mm; }
li { margin-bottom: 3.5mm; }
.fila { display: flex; gap: 12mm; align-items: center; }
.fila > .fig { flex: 0 0 182mm; }
.fila > .txt { flex: 1; }
img { display: block; max-width: 100%; max-height: 118mm; }
.fila > .recorte { overflow: hidden; width: 182mm; max-width: 182mm; min-width: 0; }
.recorte img { max-width: none; max-height: none; }
.medio { font-size: 34pt; line-height: 1.1; font-weight: 700; color: #1f4e5f; }
.enorme { font-size: 118pt; line-height: 1; font-weight: 700; color: #1f4e5f; margin: 0 0 6mm 0; }
.grande { font-size: 44pt; line-height: 1.05; font-weight: 700; color: #1f4e5f; margin: 0 0 1mm 0; }
.cifras { display: flex; gap: 12mm; }
.cifras > div { flex: 1; }
.cifras p { margin: 0; }
table { border-collapse: collapse; width: 100%; font-size: 20pt; }
table.centro td { vertical-align: middle; }
th { text-align: left; color: #1f4e5f; border-bottom: 2px solid #1f4e5f; padding: 2.5mm 4mm 2.5mm 0; vertical-align: top; }
th:first-child:not(:last-child):has(+ td) { border-bottom: 1px solid #cfe0e6; padding: 3.2mm 4mm 3.2mm 0; }
td { border-bottom: 1px solid #cfe0e6; padding: 3.2mm 4mm 3.2mm 0; vertical-align: top; }
.fuente { position: absolute; left: 19mm; right: 40mm; bottom: 8mm; font-size: 10.5pt; line-height: 1.25; color: #5d6c76; margin: 0; }
.num { position: absolute; right: 19mm; bottom: 8mm; font-size: 10.5pt; color: #5d6c76; margin: 0; }
.portada { background: #1f4e5f; color: #ffffff; }
.portada h1, .portada .enorme { color: #ffffff; }
.portada .fuente, .portada .num { color: #cfe0e6; }
.pendiente { background: #ffe08a; color: #1d2a33; font-size: 12pt; font-weight: 400; padding: 0 1.5mm; }
"""


def armar(
    plantilla: str,
    base: Path,
    final: bool = False,
    cifras: dict[str, reporte.Cifra] = reporte.CIFRAS,
    tablas: Path = config.TABLAS,
) -> tuple[str, list[str]]:
    """Llena las cifras, revisa las figuras y numera las diapositivas.

    Args:
        plantilla: el HTML con las `<section>`.
        base: la carpeta de las rutas relativas de las figuras.
        final: si es verdadero, falla si algo está pendiente.
        cifras: los marcadores y de dónde salen.
        tablas: la carpeta de las tablas.

    Returns:
        El HTML listo y la lista de lo pendiente (cifras y figuras).

    Raises:
        SystemExit: con `final=True`, si queda algo pendiente.
    """
    texto, pendientes = reporte.llenar(plantilla, cifras=cifras, tablas=tablas)
    texto = _PENDIENTE.sub(r'<span class="pendiente">\1</span>', texto)

    def figura(m: re.Match) -> str:
        """La figura si existe; si no, la marca de pendiente."""
        if (base / m.group(1)).exists():
            return m.group(0)
        pendientes.append(m.group(1))
        return f'<span class="pendiente">{m.group(1)}</span>'

    texto = _FIGURA.sub(figura, texto)
    total = texto.count("</section>")
    for n in range(1, total + 1):
        texto = texto.replace("</section>", f'<p class="num">{n} / {total}</p></SECTION>', 1)
    texto = texto.replace("</SECTION>", "</section>")
    if final and pendientes:
        raise SystemExit(f"Faltan {len(pendientes)}: {', '.join(pendientes)}")
    return texto, pendientes


def generar(
    final: bool = False, origen: Path = HTML, salida: Path = PDF, base: Path | None = None
) -> list[str]:
    """Escribe el PDF y devuelve lo pendiente. `base` es la carpeta de las figuras relativas."""
    base = origen.parent if base is None else base
    html, pendientes = armar(origen.read_text(encoding="utf-8"), base, final)
    pdf.escribir(html, salida, base, CSS)
    return pendientes


def main(argv: list[str] | None = None) -> int:
    """Línea de comando: `python -m cafes.diapositivas [--final]`."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--final", action="store_true", help="falla si queda algo pendiente")
    a = p.parse_args(argv)
    pendientes = generar(a.final)
    print(f"PDF generado: {PDF.relative_to(config.RAIZ)}")
    if pendientes:
        print(f"{len(pendientes)} pendientes (resaltados): {', '.join(pendientes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
