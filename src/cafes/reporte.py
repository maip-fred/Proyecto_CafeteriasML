"""El reporte final: llena sus marcadores con las tablas y genera el PDF (PLAN.md §1.4.8, §15.1 y D11).

En `reports/reporte.md`, cada número se escribe como un marcador `{{ nombre }}`, y `CIFRAS` dice de
qué tabla de `reports/tablas/` sale y con qué formato. Ningún número se copia a mano.

- **Borrador** (`just pdf`): una cifra cuya tabla todavía no existe (por ejemplo, las del test)
  sale resaltada como ⟦nombre⟧, y se listan todas las pendientes.
- **Final** (`just pdf --final`): cualquier cifra pendiente detiene la generación.
- En los dos modos, un marcador que no está en `CIFRAS` o un filtro que no encuentra exactamente
  una fila detienen la generación: son errores del reporte, no resultados pendientes.
"""

import argparse
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from cafes import config, pdf

MD = config.RAIZ / "reports" / "reporte.md"
PDF = config.RAIZ / "reports" / "reporte.pdf"
PIE = "Reporte final · ¿Dónde sobrevive una cafetería nueva en la CDMX? · Minería de Datos · ITAM 2026"
TITULO = "¿Dónde sobrevive una cafetería nueva en la CDMX? Reporte final"
EXTRAS_INDICE = ("Resumen ejecutivo", "Anexos", "Referencias")
CSS_EXTRA = """
.pendiente { background: #fff3c4; color: #7a5b00; padding: 0 2pt; border-radius: 2pt; }
figure { margin: 6pt 0 10pt 0; break-inside: avoid; }
figure img { max-width: 100%; }
figcaption { font-size: 7.8pt; color: #5b6b75; margin-top: 2pt; }
"""

MARCADOR = re.compile(r"\{\{\s*([a-z0-9_.]+)\s*\}\}")


@dataclass(frozen=True)
class Cifra:
    """De dónde sale una cifra del reporte.

    Attributes:
        archivo: la tabla en `reports/tablas/` (CSV o JSON).
        columna: la columna del CSV, o la ruta de claves del JSON separada por puntos.
        donde: filtros `(columna, valor)` que deben dejar exactamente una fila del CSV.
        formato: una clave de `FORMATOS`.
    """

    archivo: str
    columna: str
    donde: tuple[tuple[str, str], ...] = ()
    formato: str = "dec3"


def _pesos(x: float) -> str:
    """Pesos redondeados con separador de miles; los negativos con signo de menos, sin "$-0"."""
    v = round(x)
    return f"−${abs(v):,}" if v < 0 else f"${v:,}"


FORMATOS = {
    "entero": lambda x: f"{round(x):,}",
    "dec2": lambda x: f"{x:.2f}",
    "dec3": lambda x: f"{x:.3f}",
    "dec4": lambda x: f"{x:.4f}",
    "pct0": lambda x: f"{100 * x:.0f}%",
    "pct1": lambda x: f"{100 * x:.1f}%",
    "pesos": _pesos,
    "miles": lambda x: f"${x / 1000:,.0f} mil",
    "millones": lambda x: f"${x / 1e6:,.1f} millones",
    "puntos": lambda x: f"{100 * x:.1f} puntos",
    "metros": lambda x: f"{x:,.0f} m",
    "texto": str,
}


def _t(archivo, columna, formato="dec3", **donde) -> Cifra:
    """Atajo para declarar una cifra con sus filtros como argumentos con nombre."""
    return Cifra(archivo, columna, tuple(donde.items()), formato)


CIFRAS: dict[str, Cifra] = {
    # --- Fase 1: el negocio (01_negocio) ---
    "negocio.pi": _t("supuestos_financieros.csv", "valor_base", "miles", concepto="π, utilidad económica anual"),
    "negocio.inversion": _t("supuestos_financieros.csv", "valor_base", "miles", concepto="I, inversión inicial"),
    "negocio.g": _t("supuestos_financieros.csv", "valor_base", "miles", concepto="G, valor presente de la utilidad"),
    "negocio.r": _t("supuestos_financieros.csv", "valor_base", "pct0", concepto="r, tasa de descuento"),
    "negocio.t_estrella": _t("supuestos_financieros.csv", "valor_base", "dec3", concepto="t*, umbral de decisión"),
    "negocio.dve_meta": _t("negocio_impacto.csv", "delta_ve_por_inversionista", "miles", escenario="la meta de N1"),
    "negocio.aperturas": _t("negocio_impacto.csv", "aperturas_por_anio", "entero", escenario="la meta de N1"),
    "negocio.impacto_meta": _t("negocio_impacto.csv", "impacto_anual", "millones", escenario="la meta de N1"),
    "negocio.mde_n1": _t("negocio_mde.csv", "efecto_minimo_80", "puntos", muestra="test, 20% de A"),
    "negocio.mde_n": _t("negocio_mde.csv", "n", "entero", muestra="test, 20% de A"),
    "negocio.poder_meta": _t("negocio_mde.csv", "poder_meta_10_puntos", "dec2", muestra="test, 20% de A"),
    # --- Fase 2: la cohorte y la etiqueta (02_enlace_etiqueta) ---
    "cohorte.clase": _t("gate0_embudo.csv", "quedan", "entero", paso="1"),
    "cohorte.fijas": _t("gate0_embudo.csv", "quedan", "entero", paso="2"),
    "cohorte.en_cdmx": _t("gate0_embudo.csv", "quedan", "entero", paso="3"),
    "cohorte.sin_cadenas": _t("gate0_embudo.csv", "quedan", "entero", paso="4"),
    "cohorte.entrantes": _t("gate0_embudo.csv", "quedan", "entero", paso="5"),
    "cohorte.n": _t("gate0_embudo.csv", "quedan", "entero", paso="6"),
    "etiqueta.r_estrella": _t("gate0_enlace.csv", "r_estrella", "metros", etiqueta="y_id"),
    "etiqueta.cierre_y_id": _t("gate0_enlace.csv", "tasa_cierre", "pct1", etiqueta="y_id"),
    "etiqueta.cierre_rs": _t("gate0_enlace.csv", "tasa_cierre", "pct1", etiqueta="y_enlace_rs"),
    "etiqueta.cierre_rc": _t("gate0_enlace.csv", "tasa_cierre", "pct1", etiqueta="y_enlace_rc"),
    "etiqueta.cierre_sitio": _t("gate0_enlace.csv", "tasa_cierre", "pct1", etiqueta="y_sitio"),
    **{
        f"estrato.{e.lower()}": _t("gate0_enlace.csv", "n", "entero", tipo="estrato", estrato=e)
        for e in ("E1", "E2a", "E2b", "E3", "E4")
    },
    "robustez.rs_2024": _t("gate0_robustez.csv", "coincide_con_05_2025", "pct1", edicion="2024_11", etiqueta="y_enlace_rs"),
    "robustez.rs_2026": _t("gate0_robustez.csv", "coincide_con_05_2025", "pct1", edicion="2026_11", etiqueta="y_enlace_rs"),
    "gate0.condicion1": _t("gate0_decision.csv", "cumple", "texto", condicion="1. Precision y recall ≥ 0.90 (las cuatro cifras)"),
    # --- Fase 3: la partición (04_variables) ---
    "particion.train": Cifra("particion_resumen.json", "n_train", (), "entero"),
    "particion.test": Cifra("particion_resumen.json", "n_test", (), "entero"),
    "particion.banda": Cifra("particion_resumen.json", "n_banda", (), "entero"),
    "particion.banda_m": Cifra("particion_resumen.json", "radio_banda_m", (), "metros"),
    "particion.fraccion_test": Cifra("particion_resumen.json", "fraccion_test", (), "pct1"),
    "malla.celdas": _t("malla_resumen.csv", "celdas", "entero", **{"": "celdas_con_centro_en_la_cdmx"}),
    "malla.urbanas": _t("malla_resumen.csv", "celdas", "entero", **{"": "tocan_ageb_urbana"}),
    # --- Fase 4: la calibración del bootstrap (05_modelado §0) ---
    "calibracion.percentil_max": Cifra("calibracion_bootstrap.csv", "tasa", (("metodo", "percentil"), ("prueba", "T0"), ("score", "independiente"), ("etiqueta", "y_id")), "pct1"),
    # --- Fases 4 y 5: resultados (se llenan al congelar la etiqueta y abrir el test) ---
    "test.auc": _t("test_metricas.csv", "valor", "dec3", cifra="auc_modelo"),
    "test.auc_inf": _t("test_metricas.csv", "ic_inf", "dec3", cifra="auc_modelo"),
    "test.auc_sup": _t("test_metricas.csv", "ic_sup", "dec3", cifra="auc_modelo"),
    "test.auc_limite_t": _t("test_metricas.csv", "limite_t", "dec3", cifra="auc_modelo"),
    "test.supervivencia": _t("test_metricas.csv", "valor", "pct1", cifra="supervivencia"),
    "test.p_top10": _t("test_metricas.csv", "valor", "pct1", cifra="p_top10_modelo"),
    "test.dve10": _t("test_metricas.csv", "valor", "pesos", cifra="delta_ve10_modelo"),
    "test.dve10_limite_t": _t("test_metricas.csv", "limite_t", "pesos", cifra="delta_ve10_modelo"),
    "test.ece": _t("test_metricas.csv", "valor", "dec3", cifra="ece_modelo"),
    "test.log_loss": _t("test_metricas.csv", "valor", "dec4", cifra="log_loss_modelo"),
    **{
        f"criterio.{c.lower()}": _t("test_criterios.csv", "minimo", "texto", criterio=c)
        for c in ("T0", "N1", "N2", "N3", "T1", "T2", "H5", "T3", "T4")
    },
    "cv.auc": _t("cv_anidada_resumen.csv", "valor", "dec3", cifra="auc_modelo"),
    "cv.auc_limite_t": _t("cv_anidada_resumen.csv", "limite_t", "dec3", cifra="auc_modelo"),
    "cv.dve10": _t("cv_anidada_resumen.csv", "valor", "pesos", cifra="delta_ve10_modelo"),
    "cv.dve10_limite_t": _t("cv_anidada_resumen.csv", "limite_t", "pesos", cifra="delta_ve10_modelo"),
    "modelo.elegido": _t("modelo_final.csv", "modelo", "texto"),
    "modelo.calibrador": _t("modelo_final.csv", "calibrador", "texto"),
    "modelo.n_variables": _t("modelo_final.csv", "variables", "entero"),
}  # fmt: skip
"""Cada marcador del reporte y de dónde sale. Las del test no existen hasta abrirlo (D22)."""


class Pendiente(Exception):
    """La tabla de una cifra todavía no existe: el resultado está pendiente."""


def _leer(archivo: str, tablas: Path):
    """Lee una tabla de `tablas` (CSV con todo como texto, o JSON).

    Raises:
        Pendiente: si el archivo no existe.
    """
    ruta = tablas / archivo
    if not ruta.exists():
        raise Pendiente(archivo)
    if ruta.suffix == ".json":
        return json.loads(ruta.read_text(encoding="utf-8"))
    return pd.read_csv(ruta, dtype=str, keep_default_na=False)


def valor(nombre: str, cifras: dict[str, Cifra] = CIFRAS, tablas: Path = config.TABLAS) -> str:
    """La cifra `nombre` ya con formato.

    Raises:
        KeyError: si `nombre` no está en `cifras`.
        Pendiente: si su tabla, su columna o su fila todavía no existen.
        ValueError: si los filtros dejan más de una fila, o el valor no es un número.
    """
    c = cifras[nombre]
    datos = _leer(c.archivo, tablas)
    if isinstance(datos, dict):
        crudo = datos
        for k in c.columna.split("."):
            if not isinstance(crudo, dict) or k not in crudo:
                raise Pendiente(f"{c.archivo}: {c.columna}")
            crudo = crudo[k]
    else:
        filas = datos
        for col, v in c.donde:
            col = col or filas.columns[0]  # "" = la primera columna (el índice guardado)
            if col not in filas.columns:
                raise ValueError(f"{nombre}: {c.archivo} no tiene la columna {col!r}")
            filas = filas[filas[col] == v]
        if c.columna not in datos.columns:
            raise Pendiente(f"{c.archivo}: {c.columna}")
        if len(filas) == 0:
            raise Pendiente(f"{c.archivo}: {dict(c.donde)}")
        if len(filas) > 1:
            raise ValueError(f"{nombre}: los filtros dejan {len(filas)} filas en {c.archivo}")
        crudo = filas[c.columna].iloc[0]
    if c.formato == "texto":
        return str(crudo)
    x = float(crudo)
    if math.isnan(x):
        raise Pendiente(f"{c.archivo}: {nombre} vacío")
    return FORMATOS[c.formato](x)


def llenar(
    texto: str, final: bool = False, cifras: dict[str, Cifra] = CIFRAS, tablas: Path = config.TABLAS
) -> tuple[str, list[str]]:
    """Sustituye los marcadores de `texto`.

    Returns:
        El texto lleno y la lista de cifras pendientes (sin repetir, en orden de aparición).

    Raises:
        KeyError: si hay un marcador desconocido.
        SystemExit: con `final=True`, si queda alguna pendiente.
    """
    desconocidos = sorted({m for m in MARCADOR.findall(texto) if m not in cifras})
    if desconocidos:
        raise KeyError(f"Marcadores sin entrada en CIFRAS: {', '.join(desconocidos)}")
    pendientes: list[str] = []

    def sustituir(m: re.Match) -> str:
        """Un marcador → su valor, o la marca de pendiente."""
        nombre = m.group(1)
        try:
            return valor(nombre, cifras, tablas)
        except Pendiente:
            if nombre not in pendientes:
                pendientes.append(nombre)
            return f"[⟦{nombre}⟧]{{.pendiente}}"

    lleno = MARCADOR.sub(sustituir, texto)
    if final and pendientes:
        raise SystemExit(f"Cifras pendientes en la versión final: {', '.join(pendientes)}")
    return lleno, pendientes


def generar(final: bool = False, md: Path = MD, salida: Path = PDF) -> list[str]:
    """Llena el reporte y escribe su PDF. Devuelve las cifras pendientes."""
    lleno, pendientes = llenar(md.read_text(encoding="utf-8"), final)
    html = pdf.documento(pdf.a_html(lleno, desde_texto=True), TITULO, EXTRAS_INDICE)
    pdf.escribir(html, salida, md.parent, pdf.css(PIE, CSS_EXTRA))
    return pendientes


def main(argv: list[str] | None = None) -> int:
    """Línea de comando: `python -m cafes.reporte [--final]`."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--final", action="store_true", help="falla si queda alguna cifra pendiente")
    a = p.parse_args(argv)
    pendientes = generar(a.final)
    print(f"PDF generado: {PDF.relative_to(config.RAIZ)}")
    if pendientes:
        print(f"{len(pendientes)} cifras pendientes (resaltadas): {', '.join(pendientes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
