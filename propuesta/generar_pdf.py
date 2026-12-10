"""Genera el PDF de la propuesta a partir del Markdown (fuente única de verdad).

Uso, desde la carpeta del proyecto: `just propuesta`.

Las citas se escriben en el Markdown como `[@clave]` y pandoc las resuelve con
`referencias.bib` y el estilo APA 7 (`estilos/apa.csl`). La lista de referencias
se genera en el bloque `::: {#refs}` del final. Si una cita no existe en el .bib,
pandoc emite una advertencia y `--fail-if-warnings` detiene la generación.
La conversión es la de `cafes.pdf`, la misma del reporte final.

Edita siempre el .md y vuelve a correr este script; no edites el PDF.
"""

from pathlib import Path

from cafes import pdf

AQUI = Path(__file__).resolve().parent
MD = AQUI / "Propuesta_v2_Cafeterias_CDMX.md"
PDF = AQUI / "Propuesta_v2_Cafeterias_CDMX.pdf"

PIE = "Propuesta de proyecto final (v2) · Minería de Datos · ITAM 2026"


def main():
    """Genera el PDF de la propuesta con su índice y sus referencias."""
    html = pdf.documento(pdf.a_html(MD), "Propuesta de proyecto final (v2)")
    pdf.escribir(html, PDF, AQUI, pdf.css(PIE))
    print(f"PDF generado: {PDF}")


if __name__ == "__main__":
    main()
