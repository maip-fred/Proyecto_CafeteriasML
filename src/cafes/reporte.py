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
PIE = "¿Dónde sobrevive una cafetería nueva en la Ciudad de México? · Minería de Datos, ITAM"
TITULO = "¿Dónde sobrevive una cafetería nueva en la Ciudad de México? Reporte final"
CSS_REPORTE = """
@page { margin: 1.9cm 2cm 1.9cm 2cm; @bottom-left { color: #5f6f68; } @bottom-right { color: #5f6f68; } }
@page portada { margin: 0; @bottom-left { content: none; } @bottom-right { content: none; } }
html { font-size: 10pt; line-height: 1.43; color: #1f2925; }
p, li, dd, figcaption, caption, blockquote { text-align: justify; hyphens: auto; hyphenate-limit-chars: 7 3 3; }
p { margin: 0 0 6.5pt 0; orphans: 3; widows: 3; }
li { margin-bottom: 3.5pt; }
a { color: #016853; }
strong { color: #12352b; }
h2 { font-size: 18pt; color: #016853; border-bottom: 1.5pt solid #016853; margin: 0 0 10pt 0; padding-bottom: 4pt; break-before: page; text-align: left; }
h3 { font-size: 12.5pt; color: #016853; margin: 12pt 0 4pt 0; text-align: left; }
code { font-size: 8.8pt; background: #f1f5f3; overflow-wrap: anywhere; }

section.portada { page: portada; break-after: page; height: 279mm; box-sizing: border-box; padding: 34mm 28mm 20mm 34mm; border-left: 12mm solid #016853; position: relative; }
.portada p { text-align: left; hyphens: none; margin: 0; }
.portada .logo { width: 62mm; display: block; margin-bottom: 9mm; }
.portada .institucion { font-size: 14pt; color: #016853; font-weight: 500; }
.portada .materia { font-size: 12pt; color: #5f6f68; margin-top: 2pt; }
.portada h1 { font-size: 31pt; line-height: 1.18; color: #12352b; margin: 34mm 0 7mm 0; }
.portada .subtitulo { font-size: 14pt; color: #5f6f68; }
.portada dl { margin: 22mm 0 0 0; display: grid; grid-template-columns: 30mm 1fr; row-gap: 3pt; font-size: 12.5pt; }
.portada dt { grid-column: 1; color: #016853; font-weight: 700; }
.portada dd { grid-column: 2; margin: 0; text-align: left; }
.portada dt + dd { margin-top: 0; }
.portada dt + dd + dd + dd + dt, .portada dt:last-of-type, .portada dt:last-of-type + dd { padding-top: 5mm; }
.portada .fecha { position: absolute; left: 34mm; bottom: 40mm; font-size: 11.5pt; }
.portada .enlaces { position: absolute; left: 34mm; bottom: 21mm; font-size: 9.2pt; color: #5f6f68; }

nav.indice { break-after: page; }
nav.indice > p { font-size: 18pt; font-weight: 700; color: #016853; border-bottom: 1.5pt solid #016853; padding-bottom: 4pt; margin: 0 0 10pt 0; }
nav.indice ol { list-style: none; margin: 0; padding: 0; }
nav.indice li { margin: 0; text-align: left; }
nav.indice li.n2 { font-weight: 700; margin-top: 3.4pt; line-height: 1.28; }
nav.indice li.n3 { padding-left: 14pt; font-size: 9pt; line-height: 1.23; }
nav.indice a { color: #1f2925; }
nav.indice li.n2 > a { color: #016853; }
nav.indice a::after { content: leader(" . ") target-counter(attr(href), page); font-weight: 400; color: #5f6f68; }

.cifras { margin: 11pt 0 14pt 0; }
.cifras p { display: table; table-layout: fixed; width: 100%; margin: 0; }
.cifras .c { display: table-cell; width: 25%; border-top: 2.5pt solid #016853; padding: 5pt 4mm 0 0; font-size: 8.8pt; line-height: 1.35; text-align: left; hyphens: none; }
.cifras .n { display: block; font-size: 18pt; line-height: 1.2; font-weight: 700; color: #016853; }
.negocio { background: #eaf3ef; border-left: 3pt solid #016853; padding: 8pt 12pt; margin: 12pt 0; break-inside: avoid; }
.negocio p { margin: 0; }

table { break-inside: avoid; font-size: 8.8pt; line-height: 1.36; margin: 8pt 0 12pt 0; }
caption { caption-side: top; text-align: left; hyphens: none; font-size: 8.8pt; color: #44544d; padding-bottom: 4pt; break-after: avoid; }
thead { break-after: avoid; }
th { background: #016853; color: #ffffff; border: none; }
th, td { border: none; border-bottom: 0.6pt solid #cddbd5; padding: 4pt 6pt; text-align: left; hyphens: none; }
th strong { color: #ffffff; }
#anexos ~ table { break-inside: auto; font-size: 8.2pt; line-height: 1.28; }
#anexos ~ table td { padding: 2pt 6pt; }
figure { margin: 8pt 0 12pt 0; break-inside: avoid; }
figure img { max-width: 100%; max-height: 71mm; display: block; margin: 0 auto; }
figure img.mediana { max-height: 98mm; }
figure img.baja { max-height: 60mm; }
figure img.chica { max-height: 60mm; }
figcaption { font-size: 8.8pt; line-height: 1.36; color: #44544d; margin-top: 4pt; }
#refs { font-size: 8.3pt; line-height: 1.3; }
#refs .csl-entry { text-align: left; hyphens: none; margin-bottom: 3pt; }
.pendiente { background: #fff3c4; color: #7a5b00; padding: 0 2pt; border-radius: 2pt; }
"""

CSS_SUELTO = """
h1 { font-size: 23pt; line-height: 1.2; color: #12352b; margin: 4mm 0 3mm 0; }
h2 { font-size: 14pt; break-before: auto; margin: 15pt 0 6pt 0; padding-bottom: 2.5pt; border-bottom-width: 1pt; break-after: avoid; }
h3 { font-size: 11.5pt; break-after: avoid; }
.membrete { border-bottom: 1.5pt solid #016853; padding-bottom: 4mm; }
.membrete img { width: 34mm; display: block; }
.membrete p { margin: 2.5mm 0 0 0; color: #5f6f68; font-size: 9.5pt; text-align: left; }
"""

CSS_EXPLICACION = """
html { font-size: 11pt; line-height: 1.48; }
table { font-size: 9.6pt; }
figcaption { font-size: 9.2pt; }
"""

CSS_GUION = """
blockquote { background: #f4f8f6; border-left: 3pt solid #016853; padding: 7pt 12pt; margin: 4pt 0 10pt 0; font-size: 11.2pt; line-height: 1.55; color: #1f2925; text-align: left; hyphens: none; break-inside: avoid; }
blockquote p { text-align: left; hyphens: none; margin: 0; }
blockquote em { color: #5f6f68; font-size: 9.6pt; }
.clic { background: #016853; color: #ffffff; font-size: 7.6pt; font-weight: 700; padding: 1pt 4pt; border-radius: 2pt; white-space: nowrap; }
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


def _signo(texto: str) -> str:
    """Un número ya redondeado, con signo de menos tipográfico y sin "-0.0"."""
    return texto.lstrip("-") if float(texto) == 0 else texto.replace("-", "−")


FORMATOS = {
    "entero": lambda x: f"{round(x):,}",
    "dec2": lambda x: _signo(f"{x:.2f}"),
    "dec3": lambda x: _signo(f"{x:.3f}"),
    "dec4": lambda x: _signo(f"{x:.4f}"),
    "pct0": lambda x: f"{100 * x:.0f}%",
    "pct1": lambda x: f"{100 * x:.1f}%",
    "resto_pct1": lambda x: f"{100 * (1 - x):.1f}%",
    "pesos": _pesos,
    "miles": lambda x: f"${x / 1000:,.0f} mil",
    "millones": lambda x: f"{'−' if x < 0 else ''}${abs(x) / 1e6:,.1f} millones",
    "dec1": lambda x: _signo(f"{x:.1f}"),
    "puntos": lambda x: f"{_signo(f'{100 * x:.1f}')} puntos",
    "metros": lambda x: f"{x:,.0f} m",
    "texto": str,
}


def _t(archivo, columna, formato="dec3", **donde) -> Cifra:
    """Atajo para declarar una cifra con sus filtros como argumentos con nombre."""
    return Cifra(archivo, columna, tuple(donde.items()), formato)


N_FILAS = "n_filas"
"""Como `columna` de una `Cifra`: en lugar de un valor, cuenta las filas que cumplen los filtros."""

SUMA = "suma:"
"""Prefijo de la `columna` de una `Cifra`: suma esa columna en las filas que cumplen los filtros."""


CIFRAS: dict[str, Cifra] = {
    # --- Fase 1: el negocio (01_negocio) ---
    "negocio.pi": _t("supuestos_financieros.csv", "valor_base", "miles", concepto="π, utilidad económica anual"),
    "negocio.inversion": _t("supuestos_financieros.csv", "valor_base", "miles", concepto="I, inversión inicial"),
    "negocio.g": _t("supuestos_financieros.csv", "valor_base", "miles", concepto="G, valor presente de la utilidad"),
    "negocio.r": _t("supuestos_financieros.csv", "valor_base", "pct0", concepto="r, tasa de descuento"),
    "negocio.t_estrella": _t("supuestos_financieros.csv", "valor_base", "dec3", concepto="t*, umbral de decisión"),
    "negocio.t_estrella_pct": _t("supuestos_financieros.csv", "valor_base", "pct1", concepto="t*, umbral de decisión"),
    "negocio.dve_meta": _t("negocio_impacto.csv", "delta_ve_por_inversionista", "miles", escenario="la meta de N1"),
    "negocio.aperturas": _t("negocio_impacto.csv", "aperturas_por_anio", "entero", escenario="la meta de N1"),
    "negocio.impacto_meta": _t("negocio_impacto.csv", "impacto_anual", "millones", escenario="la meta de N1"),
    "negocio.mde_n1": _t("negocio_mde.csv", "efecto_minimo_80", "puntos", muestra="test, 20% de A"),
    "negocio.mde_n": _t("negocio_mde.csv", "n", "entero", muestra="test, 20% de A"),
    "negocio.poder_meta": _t("negocio_mde.csv", "poder_meta_10_puntos", "dec2", muestra="test, 20% de A"),
    "negocio.t_i_bajo": _t("negocio_sensibilidad_t.csv", "t_extremo_bajo", "dec2", supuesto="I, inversión inicial"),
    "negocio.t_i_alto": _t("negocio_sensibilidad_t.csv", "t_extremo_alto", "dec2", supuesto="I, inversión inicial"),
    "negocio.t_r_bajo": _t("negocio_sensibilidad_t.csv", "t_extremo_bajo", "dec2", supuesto="r, tasa real"),
    "negocio.t_r_alto": _t("negocio_sensibilidad_t.csv", "t_extremo_alto", "dec2", supuesto="r, tasa real"),
    "negocio.t_sin_trabajo": _t("negocio_sensibilidad_t.csv", "t_extremo_alto", "dec2", supuesto="Trabajo no pagado"),
    # --- Fase 2: la cohorte y la etiqueta (02_enlace_etiqueta) ---
    "cohorte.clase": _t("gate0_embudo.csv", "quedan", "entero", paso="1"),
    "cohorte.fijas": _t("gate0_embudo.csv", "quedan", "entero", paso="2"),
    "cohorte.en_cdmx": _t("gate0_embudo.csv", "quedan", "entero", paso="3"),
    "cohorte.sin_cadenas": _t("gate0_embudo.csv", "quedan", "entero", paso="4"),
    "cohorte.entrantes": _t("gate0_embudo.csv", "quedan", "entero", paso="5"),
    "cohorte.n": _t("gate0_embudo.csv", "quedan", "entero", paso="6"),
    "etiqueta.r_estrella": _t("gate0_enlace.csv", "r_estrella", "metros", etiqueta="y_id"),
    "etiqueta.cierre_y_id": _t("gate0_enlace.csv", "tasa_cierre", "pct1", etiqueta="y_id"),
    "etiqueta.sobrevive_y_id": _t("gate0_enlace.csv", "tasa_cierre", "resto_pct1", etiqueta="y_id"),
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
    # --- Fase 2: la auditoría (02_enlace_etiqueta) ---
    **{
        f"auditoria.{m}": _t("gate0_condicion1.csv", "estimacion", "dec3", metrica=m, etiqueta="y_id")
        for m in ("precision_cerro", "recall_cerro", "precision_sobrevivio", "recall_sobrevivio")
    },
    **{
        f"auditoria.{m}_inf": _t("gate0_condicion1.csv", "ic_inf", "dec3", metrica=m, etiqueta="y_id")
        for m in ("precision_cerro", "recall_cerro", "precision_sobrevivio", "recall_sobrevivio")
    },
    **{
        f"auditoria.{m}_peor": _t("gate0_condicion1.csv", "cota_si_nv_fallan", "dec3", metrica=m, etiqueta="y_id")
        for m in ("precision_cerro", "recall_cerro", "precision_sobrevivio", "recall_sobrevivio")
    },
    "auditoria.no_verificables": _t("gate0_condicion1.csv", "no_verificables", "entero", metrica="precision_cerro", etiqueta="y_id"),
    "auditoria.regla": _t("gate0_regla_reemplazo.csv", "regla", "texto"),
    "auditoria.regla_n": _t("gate0_regla_reemplazo.csv", "n_decidir", "entero"),
    "gate0.n": _t("gate0_decision.csv", "valor", "texto", condicion="2. Al menos 1,000 entrantes independientes"),
    "gate0.cierre": _t("gate0_decision.csv", "valor", "texto", condicion="3. Tasa de cierre entre 20% y 80%"),
    # --- Fase 2: calidad (03_eda_calidad) ---
    "calidad.fuera_2020": _t("calidad_dato.csv", "fuera_cdmx", "entero", edicion="2020_11"),
    "calidad.filas_2020": _t("calidad_dato.csv", "filas", "entero", edicion="2020_11"),
    "calidad.dup_registros": _t("calidad_duplicados.csv", "valor", "texto", indicador="Registros con el mismo nombre y las mismas coordenadas"),
    "calidad.dup_mercado": _t("calidad_duplicados.csv", "valor", "texto", indicador="Registros en un mercado, plaza o centro comercial"),
    "calidad.cafes_compartido": _t("calidad_puntos_aproximados.csv", "valor", "texto", indicador="Comparten el punto con 3 o más negocios"),
    # --- Fase 2: EDA (03_eda_calidad §7) ---
    **{
        f"eda.{h.lower()}{s}": _t("eda_diferencias.csv", c, "puntos" if h != "H4" else "dec3", hipotesis=h)
        for h in ("H1", "H2", "H4")
        for s, c in (("", "dif"), ("_inf", "ic_inf"), ("_sup", "ic_sup"))
    },
    "eda.h1_250": _t("eda_h1.csv", "cierre", "pct1", grupo="≤ 250 m"),
    "eda.h1_500": _t("eda_h1.csv", "cierre", "pct1", grupo="250–500 m"),
    "eda.h1_1000": _t("eda_h1.csv", "cierre", "pct1", grupo="500 m–1 km"),
    "eda.h1_2000": _t("eda_h1.csv", "cierre", "pct1", grupo="1–2 km"),
    "eda.h1_lejos": _t("eda_h1.csv", "cierre", "pct1", grupo="> 2 km"),
    **{
        f"eda.h3_{v.split('_')[1]}{s}": _t("eda_h3.csv", c, "puntos", variable=v)
        for v in ("tiene_tel", "tiene_correo", "tiene_web")
        for s, c in (("", "dif"), ("_inf", "ic_inf"), ("_sup", "ic_sup"))
    },
    **{f"eda.h6{s}": _t("eda_h6.csv", c, "puntos", grupo="Todas") for s, c in (("", "dif"), ("_inf", "ic_inf"), ("_sup", "ic_sup"))},
    "eda.sup_b": _t("eda_supervivencia_cohortes.csv", "supervivencia", "pct1", grupo="B (2014 → 2019)"),
    "eda.sup_a": _t("eda_supervivencia_cohortes.csv", "supervivencia", "pct1", grupo="A, entrenamiento (2019 → 2025)"),
    **{
        f"desc.{v}_{s}": _t("eda_por_clase.csv", c, f, variable=v)
        for v, f in (
            ("dist_indep", "metros"),
            ("dist_cadena", "metros"),
            ("dist_mb", "metros"),
            ("comp_indep_a1", "entero"),
            ("pob_diurna_500", "entero"),
            ("pob_500", "entero"),
            ("escolaridad_500", "dec1"),
        )
        for s, c in (("sobrevivio", "mediana_sobrevivio"), ("cerro", "mediana_cerro"))
    },
    # --- Fase 2: los tipos de zona con K-Means [Nv2] (07_zonas) ---
    "zonas.k": _t("zonas_k.csv", "k", "entero", elegida="True"),
    "zonas.silueta": _t("zonas_k.csv", "silueta", "dec2", elegida="True"),
    **{
        f"zonas.{k}_{s}": _t("zonas_cierre.csv", c, f, nombre=nombre)
        for k, nombre in (
            ("escolaridad", "Residencial de escolaridad alta"),
            ("periferia", "Periferia poco poblada, lejos del Metro"),
            ("densidad", "Residencial de alta densidad"),
            ("oficinas", "Corredor de oficinas"),
        )
        for s, c, f in (("n", "n", "entero"), ("cierre", "cierre", "pct1"), ("inf", "ic_inf", "pct1"), ("sup", "ic_sup", "pct1"))
    },
    # --- Fase 3: los vacíos del entrenamiento (04_variables §4) ---
    "vacios.cierre_hist": _t("variables_resumen.csv", "vacios", "entero", variable="cierre_hist_500"),
    "vacios.censo": _t("variables_resumen.csv", "vacios", "entero", variable="escolaridad_500"),
    # --- Fase 3: la selección de variables (04_variables §14) ---
    "seleccion.candidatas": _t("seleccion_variables.csv", N_FILAS, "entero"),
    "seleccion.entran": _t("seleccion_variables.csv", N_FILAS, "entero", entra="True"),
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
    "test.log_loss_b0": _t("test_metricas.csv", "valor", "dec4", cifra="log_loss_B0"),
    "test.auc_t_inf": _t("test_metricas.csv", "ic_t_inf", "dec3", cifra="auc_modelo"),
    "test.auc_t_sup": _t("test_metricas.csv", "ic_t_sup", "dec3", cifra="auc_modelo"),
    "test.auc_limite_t4": _t("test_metricas.csv", "limite_t", "dec4", cifra="auc_modelo"),
    "test.dve10_t_inf": _t("test_metricas.csv", "ic_t_inf", "pesos", cifra="delta_ve10_modelo"),
    "test.dve10_t_sup": _t("test_metricas.csv", "ic_t_sup", "pesos", cifra="delta_ve10_modelo"),
    "test.ve_azar": _t("test_metricas.csv", "valor", "pesos", cifra="ve_azar"),
    **{
        f"test.{k}{suf}": _t("test_metricas.csv", col, fmt, cifra=f"{c}_modelo")
        for k, c, fmt in (("ve_top10", "ve_top10", "pesos"), ("dve20", "delta_ve20", "pesos"), ("p_top20", "p_top20", "pct1"))
        for suf, col in (("", "valor"), ("_t_inf", "ic_t_inf"), ("_t_sup", "ic_t_sup"))
    },
    **{f"test.auc_{b.lower()}": _t("test_metricas.csv", "valor", "dec3", cifra=f"auc_{b}") for b in ("B1", "B1b", "B2a", "B2b")},
    **{f"test.ve_top10_{b.lower()}": _t("test_metricas.csv", "valor", "pesos", cifra=f"ve_top10_{b}") for b in ("B1", "B2a", "B2b")},
    "test.h5": _t("test_metricas.csv", "valor", "dec3", cifra="h5_dif_auc_B2a"),
    "test.h5_t_inf": _t("test_metricas.csv", "ic_t_inf", "dec3", cifra="h5_dif_auc_B2a"),
    "test.h5_t_sup": _t("test_metricas.csv", "ic_t_sup", "dec3", cifra="h5_dif_auc_B2a"),
    "test.n_top10": _t("test_confusion.csv", "abiertas", "entero", punto="top 10%"),
    # la matriz de confusión con la regla "abrir si p ≥ t*", y lo que vale (06 §2.1 y §3)
    **{f"confusion.{c.lower()}": _t("test_confusion.csv", c, "entero", punto="t*") for c in ("TP", "FP", "FN", "TN", "abiertas")},
    "confusion.gana": _t("finanzas_estado_resultados.csv", "total", "millones", celda="TP"),
    "confusion.pierde": _t("finanzas_estado_resultados.csv", "total", "millones", celda="FP"),
    "confusion.neto": _t("finanzas_estado_resultados.csv", SUMA + "total", "millones", cuenta="suma"),
    **{
        f"clasificacion.{k}_{m}": _t("test_clasificacion.csv", c, "dec2", fila=fila, punto="t*")
        for k, fila in (("cierra", "cierra"), ("sobrevive", "sobrevive"), ("macro", "macro avg"), ("ponderado", "weighted avg"))
        for m, c in (("precision", "precision"), ("recall", "recall"), ("f1", "f1-score"))
    },
    "clasificacion.accuracy": _t("test_clasificacion.csv", "precision", "dec2", fila="accuracy", punto="t*"),
    **{f"test.pr_auc_{m.lower()}": _t("test_pr_auc.csv", "pr_auc_cierre", "dec3", modelo=m) for m in ("modelo", "B0")},
    "test.brier": _t("test_metricas.csv", "valor", "dec3", cifra="brier_modelo"),
    **{f"test.lift{d}": _t("test_deciles.csv", "lift", "dec2", decil=str(d)) for d in (1, 10)},
    "test.decil9": _t("test_deciles.csv", "supervivencia", "pct1", decil="9"),
    "test.decil10": _t("test_deciles.csv", "supervivencia", "pct1", decil="10"),
    **{
        f"tornado.{k}_{lado}": _t("finanzas_tornado.csv", f"ve_extremo_{lado}", "pesos", supuesto=nombre)
        for k, nombre in (("i", "I, inversión inicial"), ("pi", "π, utilidad anual"), ("r", "r, tasa real"))
        for lado in ("bajo", "alto")
    },
    "robustez.sin_alcaldia": _t("robustez.csv", "auc", "dec3", variante="sin la alcaldía"),
    "robustez.cafe": _t("robustez.csv", "auc", "dec3", variante="solo cafeterías por palabras clave (subtipo café)"),
    "robustez.cafe_n": _t("robustez.csv", "n", "entero", variante="solo cafeterías por palabras clave (subtipo café)"),
    "robustez.p500": _t("robustez.csv", "auc", "dec3", variante="«251 y más» con 500 personas"),
    "robustez.rs": _t("robustez.csv", "auc", "dec3", variante="etiqueta y_enlace_rs"),
    "robustez.rc": _t("robustez.csv", "auc", "dec3", variante="etiqueta y_enlace_rc"),
    "robustez.cierre_nuevas": _t("robustez_cohorte_completa.csv", "cierre", "pct1", grupo="solo las nuevas (la cohorte A)"),
    "robustez.cierre_viejas": _t("robustez_cohorte_completa.csv", "cierre", "pct1", grupo="solo las que ya existían"),
    "importancia_test.dist_indep": Cifra("importancia_test.csv", "test", (("", "dist_indep"),), "dec4"),
    "importancia_test.estrato": Cifra("importancia_test.csv", "test", (("", "estrato"),), "dec4"),
    **{
        f"etica.{q.lower()}_{k}": _t("etica_escolaridad.csv", col, "pct0", quintil_escolaridad=nombre)
        for q, nombre in (("Q1", "Q1 (menor)"), ("Q3", "Q3"), ("Q4", "Q4"), ("Q5", "Q5 (mayor)"))
        for k, col in (("rec", "recomienda"), ("p", "p_media"), ("obs", "observada"))
    },
    **{f"etica.cuauhtemoc_{k}": _t("etica_alcaldia.csv", c, f, alcaldia="Cuauhtémoc") for k, c, f in (("p", "p_media", "pct0"), ("obs", "observada", "pct0"), ("n", "n", "entero"), ("rec", "recomienda", "pct0"))},
    **{
        f"backtest.{k}{suf}": _t("backtest.csv", col, fmt, clave=clave)
        for k, clave, fmt in (("auc", "auc_modelo", "dec3"), ("dve10", "delta_ve10_modelo", "pesos"), ("ece", "ece_modelo", "dec3"), ("b1", "auc_B1", "dec3"), ("b2a", "auc_B2a", "dec3"), ("auc_2020", "auc_modelo_2020", "dec3"))
        for suf, col in (("", "valor"), ("_inf", "ic_inf"), ("_sup", "ic_sup"), ("_limite_t", "limite_t"))
    },
    "backtest.deriva": _t("backtest.csv", "valor", "puntos", clave="deriva"),
    "edn.a_cierre": _t("edn_validacion.csv", "cierre_anual", "pct1", referencia="Cohorte A completa (2019 → 2025)"),
    "edn.b_cierre": _t("edn_validacion.csv", "cierre_anual", "pct1", referencia="Cohorte B (2014 → 2019)"),
    "edn.inegi_2023": _t("edn_validacion.csv", "cierre_anual", "pct1", referencia="EDN 2023: servicios privados no financieros, nacional"),
    "edn.primer_anio": _t("edn_validacion.csv", "cierre_anual", "pct1", referencia="Primer año de vida: 64% sobrevive, servicios"),
    **{
        f"dml.{k}{suf}": _t(archivo, col, "puntos", analisis=nombre)
        for k, archivo, nombre in (
            ("principal", "dml_principal.csv", "principal (LightGBM, 250 m)"),
            ("placebo", "dml_placebo.csv", "placebo (cadena a 1–2 km, ninguna a 1 km)"),
            ("r200", "dml_sensibilidad.csv", "radio 200 m"),
            ("r300", "dml_sensibilidad.csv", "radio 300 m"),
            ("competencia", "dml_sensibilidad.csv", "con la competencia independiente"),
        )
        for suf, col in (("", "theta"), ("_inf", "ic_inf"), ("_sup", "ic_sup"))
    },
    "dml.ingenua": _t("dml_principal.csv", "ingenua", "puntos", analisis="principal (LightGBM, 250 m)"),
    "dml.recortadas": _t("dml_principal.csv", "recortadas", "pct0", analisis="principal (LightGBM, 250 m)"),
    **{
        f"mapa.{k}": _t("mapa_resumen.csv", "valor", f, cifra=c)
        for k, c, f in (("celdas", "celdas", "entero"), ("con_soporte", "con_soporte", "entero"), ("fuera", "fuera_de_soporte", "pct0"), ("conviene", "conviene", "pct1"), ("conviene_n", "conviene_n", "entero"), ("punto_celdas", "comparten_punto_celdas", "entero"), ("punto_cohorte", "comparten_punto_cohorte", "pct0"))
    },
    "mapa.cuauhtemoc": _t("mapa_alcaldias_con_soporte.csv", "conviene", "pct0", alcaldia_nombre="Cuauhtémoc"),
    "mapa.sens_spearman": _t("malla_sensibilidad_2026.csv", "spearman", "dec2", celdas="con soporte"),
    "mapa.sens_cambia": _t("malla_sensibilidad_2026.csv", "cambia_decision", "pct1", celdas="con soporte"),
    "psi.estables": _t("psi_cohorte_a.csv", N_FILAS, "entero", nivel_entrantes="estable"),
    "psi.alerta": _t("psi_cohorte_a.csv", N_FILAS, "entero", nivel_entrantes="alerta"),
    "psi.accion": _t("psi_cohorte_a.csv", N_FILAS, "entero", nivel_entrantes="acción"),
    "estabilidad.t0_pasa": _t("test_estabilidad_semillas.csv", "pasa", "pct0", criterio="T0"),
    "estabilidad.t0_mediano": _t("test_estabilidad_semillas.csv", "mediano", "dec4", criterio="T0"),
    "estabilidad.n1_max": _t("test_estabilidad_semillas.csv", "maximo", "pesos", criterio="N1"),
    "estabilidad.t0_min": _t("test_estabilidad_semillas.csv", "minimo", "dec4", criterio="T0"),
    "estabilidad.t0_max": _t("test_estabilidad_semillas.csv", "maximo", "dec4", criterio="T0"),
    "estabilidad.n1_pasa": _t("test_estabilidad_semillas.csv", "pasa", "pct0", criterio="N1"),
    "estabilidad.n1_min": _t("test_estabilidad_semillas.csv", "minimo", "pesos", criterio="N1"),
    **{f"meta.{c.lower()}": _t("test_criterios.csv", "meta", "texto", criterio=c) for c in ("N1", "N2", "N3", "T1", "T3", "T4")},
    **{
        f"criterio.{c.lower()}": _t("test_criterios.csv", "minimo", "texto", criterio=c)
        for c in ("T0", "N1", "N2", "N3", "T1", "T2", "H5", "T3", "T4")
    },
    "cv.auc": _t("cv_anidada_resumen.csv", "valor", "dec3", cifra="auc_modelo"),
    "cv.auc_limite_t": _t("cv_anidada_resumen.csv", "limite_t", "dec3", cifra="auc_modelo"),
    "cv.dve10": _t("cv_anidada_resumen.csv", "valor", "pesos", cifra="delta_ve10_modelo"),
    "cv.dve10_limite_t": _t("cv_anidada_resumen.csv", "limite_t", "pesos", cifra="delta_ve10_modelo"),
    "cv.auc_t_inf": _t("cv_anidada_resumen.csv", "ic_t_inf", "dec3", cifra="auc_modelo"),
    "cv.auc_t_sup": _t("cv_anidada_resumen.csv", "ic_t_sup", "dec3", cifra="auc_modelo"),
    "cv.dve10_t_inf": _t("cv_anidada_resumen.csv", "ic_t_inf", "pesos", cifra="delta_ve10_modelo"),
    "cv.dve10_t_sup": _t("cv_anidada_resumen.csv", "ic_t_sup", "pesos", cifra="delta_ve10_modelo"),
    "cv.log_loss": _t("cv_anidada_resumen.csv", "valor", "dec3", cifra="log_loss_modelo"),
    "cv.supervivencia": _t("cv_anidada_resumen.csv", "valor", "pct1", cifra="supervivencia"),
    "cv.p_top10": _t("cv_anidada_resumen.csv", "valor", "pct1", cifra="p_top10_modelo"),
    "cv.ve_azar": _t("cv_anidada_resumen.csv", "valor", "pesos", cifra="ve_azar"),
    "cv.ve_top10": _t("cv_anidada_resumen.csv", "valor", "pesos", cifra="ve_top10_modelo"),
    "cv.ve_top10_t_inf": _t("cv_anidada_resumen.csv", "ic_t_inf", "pesos", cifra="ve_top10_modelo"),
    "cv.ve_top10_t_sup": _t("cv_anidada_resumen.csv", "ic_t_sup", "pesos", cifra="ve_top10_modelo"),
    # La CV espacial de la selección (05 §3): "" filtra por la primera columna, el nombre del modelo
    **{
        f"seleccion.{m.lower()}.{k}": Cifra("modelos_cv.csv", col, (("", m),), fmt)
        for m in ("B0", "B1", "B1b", "B2a", "B2b", "M1", "M2", "M3", "M4a", "M4b")
        for k, col, fmt in (("log_loss", "log_loss", "dec4"), ("ee", "log_loss_ee", "dec4"), ("auc", "auc", "dec3"))
    },
    **{
        f"calibrador.m3.{k.replace(' ', '_')}": Cifra("modelos_calibracion.csv", f"log_loss_{k}", (("", "M3"),), "dec4")
        for k in ("sin calibrar", "platt", "isotonica")
    },
    "importancia.dist_indep": _t("importancia_cv.csv", "importancia", "dec4", variable="dist_indep"),
    "importancia.dist_cadena": _t("importancia_cv.csv", "importancia", "dec4", variable="dist_cadena"),
    "fugas.dist_indep.spearman": _t("auditoria_fugas.csv", "spearman", "dec3", variable="dist_indep"),
    "fugas.dist_indep.dauc": _t("auditoria_fugas.csv", "dauc_max", "dec4", variable="dist_indep"),
    # Qué mide dist_indep (06 §6.1, solo el entrenamiento)
    "punto.comparte": _t("punto_compartido.csv", "fraccion", "pct0", grupo="comparte"),
    "punto.comparte_plaza": _t("punto_compartido.csv", "en_plaza", "pct1", grupo="comparte"),
    "punto.resto_plaza": _t("punto_compartido.csv", "en_plaza", "pct1", grupo="no comparte"),
    "punto.comparte_superv": _t("punto_compartido.csv", "supervivencia", "pct1", grupo="comparte"),
    "punto.resto_superv": _t("punto_compartido.csv", "supervivencia", "pct1", grupo="no comparte"),
    "punto.sin_plaza_superv": _t("punto_compartido.csv", "supervivencia", "pct1", grupo="comparte, sin plaza ni mercado"),
    "punto.dif": _t("punto_compartido.csv", "supervivencia", "puntos", grupo="comparte - no comparte"),
    "punto.dif_inf": _t("punto_compartido.csv", "ic_inf", "puntos", grupo="comparte - no comparte"),
    "punto.dif_sup": _t("punto_compartido.csv", "ic_sup", "puntos", grupo="comparte - no comparte"),
    "modelo.max_features": _t("modelo_final.csv", "max_features", "texto"),
    "modelo.min_samples_leaf": _t("modelo_final.csv", "min_samples_leaf", "texto"),
    "modelo.elegido": _t("modelo_final.csv", "modelo", "texto"),
    "modelo.calibrador": _t("modelo_final.csv", "calibrador", "texto"),
    "modelo.n_variables": _t("modelo_final.csv", "variables", "entero"),
}  # fmt: skip
"""Cada marcador del reporte y de dónde sale."""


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


def crudo(
    nombre: str, cifras: dict[str, Cifra] = CIFRAS, tablas: Path = config.TABLAS
) -> float | str:
    """El valor de la cifra `nombre`, sin redondear (texto, si su formato es `texto`).

    Raises:
        KeyError: si `nombre` no está en `cifras`.
        Pendiente: si su tabla, su columna o su fila todavía no existen.
        ValueError: si los filtros dejan más de una fila, o el valor no es un número.
    """
    c = cifras[nombre]
    datos = _leer(c.archivo, tablas)
    if isinstance(datos, dict):
        dato = datos
        for k in c.columna.split("."):
            if not isinstance(dato, dict) or k not in dato:
                raise Pendiente(f"{c.archivo}: {c.columna}")
            dato = dato[k]
    else:
        filas = datos
        for col, v in c.donde:
            col = col or filas.columns[0]  # "" = la primera columna (el índice guardado)
            if col not in filas.columns:
                raise ValueError(f"{nombre}: {c.archivo} no tiene la columna {col!r}")
            filas = filas[filas[col] == v]
        if c.columna == N_FILAS:  # cuántas filas cumplen los filtros
            return float(len(filas))
        if c.columna.startswith(SUMA) and len(filas):
            return float(filas[c.columna.removeprefix(SUMA)].astype(float).sum())
        if c.columna.removeprefix(SUMA) not in datos.columns:
            raise Pendiente(f"{c.archivo}: {c.columna}")
        if len(filas) == 0:
            raise Pendiente(f"{c.archivo}: {dict(c.donde)}")
        if len(filas) > 1:
            raise ValueError(f"{nombre}: los filtros dejan {len(filas)} filas en {c.archivo}")
        dato = filas[c.columna].iloc[0]
    if c.formato == "texto":
        return str(dato)
    x = float(dato)
    if math.isnan(x):
        raise Pendiente(f"{c.archivo}: {nombre} vacío")
    return x


def valor(nombre: str, cifras: dict[str, Cifra] = CIFRAS, tablas: Path = config.TABLAS) -> str:
    """La cifra `nombre` ya con formato. Falla igual que `crudo`."""
    return FORMATOS[cifras[nombre].formato](crudo(nombre, cifras, tablas))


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


DEFINICION = re.compile(r"^(?:!\[Figura|: Tabla) \{((?:fig|tab):[a-z0-9_]+)\}", re.MULTILINE)
REFERENCIA = re.compile(r"\{((?:fig|tab):[a-z0-9_]+)\}")


def numerar(texto: str) -> str:
    """Numera las figuras y las tablas en el orden en que aparecen, y sus menciones en el texto.

    Una figura se define con `![Figura {fig:clave}. Pie](ruta)` y una tabla con
    `: Tabla {tab:clave}. Título`; en el texto se mencionan como `Figura {fig:clave}`.

    Raises:
        ValueError: si una clave se define dos veces, se menciona sin definir o no se menciona.
    """
    definidas = DEFINICION.findall(texto)
    if len(definidas) != len(set(definidas)):
        raise ValueError("Hay figuras o tablas definidas dos veces")
    menciones = REFERENCIA.findall(texto)
    if sin_definir := sorted(set(menciones) - set(definidas)):
        raise ValueError(f"Se mencionan y no existen: {', '.join(sin_definir)}")
    numeros, cuenta = {}, {"fig": 0, "tab": 0}
    for clave in definidas:
        tipo = clave.split(":")[0]
        cuenta[tipo] += 1
        numeros[clave] = cuenta[tipo]
    return REFERENCIA.sub(lambda m: str(numeros[m.group(1)]), texto)


def indice(cuerpo: str) -> str:
    """El índice con las secciones y subsecciones; la hoja de estilo pone el número de página."""
    items = []
    for nivel, ident, titulo in re.findall(
        r'<h([23])[^>]*? id="([^"]+)"[^>]*>(.*?)</h\1>', cuerpo, flags=re.DOTALL
    ):
        nombre = re.sub(r"<[^>]+>", "", titulo).strip()
        items.append(f'<li class="n{nivel}"><a href="#{ident}">{nombre}</a></li>')
    return f'<nav class="indice"><p>Índice</p><ol>{"".join(items)}</ol></nav>'


def a_html(texto: str, titulo: str = TITULO) -> str:
    """El HTML completo, a partir del Markdown ya lleno, con el índice donde diga `<!-- TOC -->`."""
    cuerpo = pdf.a_html(numerar(texto), desde_texto=True)
    return (
        f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>{titulo}</title></head>'
        f"<body>{cuerpo.replace('<!-- TOC -->', indice(cuerpo))}</body></html>"
    )


@dataclass(frozen=True)
class Documento:
    """Un documento en PDF que se llena con las cifras de las tablas.

    Attributes:
        md: el Markdown con los marcadores.
        pdf: dónde se escribe.
        titulo: el título del archivo.
        pie: el texto del pie de página.
        css: los estilos, además de los comunes.
    """

    md: Path
    pdf: Path
    titulo: str
    pie: str
    css: str = CSS_REPORTE


_REPORTS = config.RAIZ / "reports"
DOCUMENTOS = {
    "reporte": Documento(MD, PDF, TITULO, PIE),
    "guion": Documento(
        _REPORTS / "exposicion.md",
        _REPORTS / "guion.pdf",
        "Guion de la presentación",
        "Guion de la presentación · Minería de Datos, ITAM",
        CSS_REPORTE + CSS_SUELTO + CSS_GUION,
    ),
    "explicacion": Documento(
        _REPORTS / "explicacion.md",
        _REPORTS / "explicacion.pdf",
        "El proyecto, explicado en palabras simples",
        "El proyecto, explicado en palabras simples · Minería de Datos, ITAM",
        CSS_REPORTE + CSS_SUELTO + CSS_EXPLICACION,
    ),
}
"""Los documentos que genera `just pdf`."""


def generar(final: bool = False, doc: Documento = DOCUMENTOS["reporte"]) -> list[str]:
    """Llena un documento y escribe su PDF. Devuelve las cifras pendientes."""
    lleno, pendientes = llenar(doc.md.read_text(encoding="utf-8"), final)
    pdf.escribir(a_html(lleno, doc.titulo), doc.pdf, doc.md.parent, pdf.css(doc.pie, doc.css))
    return pendientes


def main(argv: list[str] | None = None) -> int:
    """Línea de comando: `python -m cafes.reporte [--final] [--solo NOMBRE]`."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--final", action="store_true", help="falla si queda alguna cifra pendiente")
    p.add_argument("--solo", choices=list(DOCUMENTOS), help="genera solo ese documento")
    a = p.parse_args(argv)
    for nombre, doc in DOCUMENTOS.items():
        if a.solo not in (None, nombre):
            continue
        pendientes = generar(a.final, doc)
        print(f"PDF generado: {doc.pdf.relative_to(config.RAIZ)}")
        if pendientes:
            print(f"{len(pendientes)} cifras pendientes (resaltadas): {', '.join(pendientes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
