"""La presentación: `reports/diapositivas.html` → una página interactiva y un PDF (PLAN.md §15.3).

- **`docs/presentacion.html`** es la que se expone: avanza con las flechas, las gráficas se dibujan al
  entrar a cada diapositiva y el mapa en vivo va dentro. Es un solo archivo, con su tipografía y sus
  imágenes, y se publica junto al mapa.
- **`reports/diapositivas.pdf`** es el respaldo, con todo a la vista.

Cada diapositiva es una `<section>` de 1280 × 720. Los números son los mismos marcadores `{{ nombre }}`
del reporte (`reporte.CIFRAS`), y las gráficas, `[[grafica:nombre]]` (`GRAFICAS`), se dibujan con esas
cifras: nada se copia a mano. Con `--final`, falla si queda algo pendiente.

Uso: `just diapositivas` o `just diapositivas --final`.
"""

import argparse
import base64
import io
import mimetypes
import re
import shutil
import subprocess
from pathlib import Path

from cafes import config, pdf, reporte

HTML = config.RAIZ / "reports" / "diapositivas.html"
PDF = config.RAIZ / "reports" / "diapositivas.pdf"
WEB = config.RAIZ / "docs" / "presentacion.html"

PARTES = ("El problema", "Los datos", "El modelo", "El valor", "El uso")
"""Los capítulos de la historia; el pie de cada diapositiva marca el suyo (`data-parte`)."""

_PENDIENTE = re.compile(r"\[⟦([^⟧]+)⟧\]\{\.pendiente\}")
_FIGURA = re.compile(r'<img src="([^"]+)"[^>]*>')
_GRAFICA = re.compile(r"\[\[grafica:([a-z_]+)\]\]")
_SECCION = re.compile(r"<section([^>]*)>(.*?)</section>", re.DOTALL)

CSS = """
* { box-sizing: border-box; }
html { font-family: "Ubuntu Sans", "DejaVu Sans", sans-serif; font-size: 24px; line-height: 1.35; color: #1f2925; }
body { margin: 0; }
section { width: 1280px; height: 720px; padding: 50px 70px 0 70px; position: relative; overflow: hidden; background: #ffffff; }
h1 { font-size: 40px; line-height: 1.17; margin: 0 0 30px 0; color: #016853; max-width: 1120px; font-weight: 700; }
p { margin: 0 0 14px 0; }
strong { color: #12352b; }
img { display: block; }
.fila { display: flex; gap: 56px; align-items: center; }
.fila.arriba { align-items: flex-start; }
.fila > div { flex: 1 1 0; min-width: 0; }
.fila > .ancho { flex: 1.55 1 0; }
.n { font-size: 76px; line-height: 1.05; font-weight: 700; color: #016853; margin: 0 0 2px 0; }
.n.media { font-size: 52px; }
.texto { font-size: 25px; }
.aparte { margin-top: 26px; padding-top: 20px; border-top: 1px solid #cddbd5; }
.clave { background: #eaf3ef; border-left: 5px solid #016853; padding: 16px 22px; margin: 26px 0 0 0; font-size: 25px; }
.fuente { position: absolute; left: 70px; right: 70px; bottom: 56px; font-size: 14px; line-height: 1.3; color: #5f6f68; margin: 0; }
.pie { position: absolute; left: 70px; right: 70px; bottom: 18px; height: 22px; font-size: 14px; line-height: 22px; color: #7d8c85; }
.pie span { display: inline-block; margin-right: 26px; padding-top: 3px; border-top: 3px solid transparent; }
.pie span.actual { color: #016853; font-weight: 700; border-top-color: #016853; }
.num { position: absolute; right: 0; top: 3px; margin: 0; font-size: 14px; }
.pendiente { background: #ffe08a; color: #1d2a33; font-size: 16px; padding: 0 5px; }

.portada { padding: 60px 80px 0 120px; border-left: 46px solid #016853; }
.portada .logo { width: 230px; margin: 0 0 26px 0; }
.portada .materia { font-size: 22px; color: #5f6f68; margin: 0; }
.portada h1 { font-size: 58px; line-height: 1.12; color: #12352b; margin: 44px 0 40px 0; max-width: 880px; }
.portada table { border-collapse: collapse; font-size: 23px; line-height: 1.5; }
.portada td { padding: 0 36px 12px 0; vertical-align: top; }
.portada td:first-child { color: #016853; font-weight: 700; }
.portada .fecha { font-size: 19px; color: #5f6f68; margin: 14px 0 0 0; }
.portada .num { display: none; }

.puntos { display: grid; grid-template-columns: repeat(10, 34px); gap: 9px; }
.puntos i { width: 34px; height: 34px; border-radius: 50%; background: #016853; }
.puntos i.no { background: #ffffff; border: 2.5px solid #b9c7c1; }
.leyenda { font-size: 18px; color: #44544d; margin: 18px 0 0 0; }
.leyenda i { display: inline-block; width: 15px; height: 15px; border-radius: 50%; background: #016853; margin: 0 7px -2px 0; }
.leyenda i.no { background: #ffffff; border: 2px solid #b9c7c1; margin-left: 22px; }

.escala { position: relative; height: 218px; margin: 0 0 18px 0; }
.escala .barra { position: absolute; left: 0; right: 0; top: 92px; height: 44px; background: #016853; }
.escala .pierde { position: absolute; left: 0; top: 92px; height: 44px; background: #d5deda; }
.escala .dentro { position: absolute; top: 92px; height: 44px; line-height: 44px; font-size: 20px; font-weight: 700; }
.escala .marca { position: absolute; width: 2.5px; background: #1f2925; }
.escala .rotulo { position: absolute; width: 360px; font-size: 20px; line-height: 1.25; }
.escala .rotulo strong { font-size: 30px; }

.barras .b { display: flex; align-items: center; margin-bottom: 13px; font-size: 21px; line-height: 1.2; }
.barras .et { flex: 0 0 215px; padding-right: 16px; text-align: right; }
.barras .pista { flex: 1 1 0; position: relative; height: 40px; }
.barras .r { position: absolute; left: 0; top: 0; height: 40px; background: #b9c7c1; }
.barras .r.si { background: #016853; }
.barras .v { position: absolute; top: 0; line-height: 40px; font-weight: 700; padding-left: 11px; }
.alta .barras .b { margin-bottom: 19px; font-size: 22px; }
.alta .barras .pista, .alta .barras .r { height: 52px; }
.alta .barras .v { line-height: 52px; font-size: 24px; }

.saldo { position: relative; }
.saldo .b { display: flex; align-items: center; height: 72px; font-size: 22px; line-height: 1.2; }
.saldo .et { flex: 0 0 225px; padding-right: 18px; text-align: right; }
.saldo .et.si { font-weight: 700; color: #016853; }
.saldo .pista { flex: 1 1 0; position: relative; height: 72px; }
.saldo .cero { position: absolute; top: 0; height: 72px; width: 2px; background: #1f2925; }
.saldo .r { position: absolute; top: 11px; height: 50px; background: #b9c7c1; }
.saldo .r.si { background: #016853; }
.saldo .v { position: absolute; top: 11px; line-height: 50px; font-weight: 700; white-space: nowrap; }
.saldo .v.si { color: #016853; }

.rangos .b { display: flex; align-items: center; height: 88px; font-size: 21px; line-height: 1.25; }
.rangos .et { flex: 0 0 350px; padding-right: 22px; }
.rangos .et small { display: block; font-size: 17px; color: #5f6f68; }
.rangos .pista { flex: 1 1 0; position: relative; height: 88px; border-bottom: 1px solid #e3ebe7; }
.rangos .azar { position: absolute; top: 0; height: 88px; width: 2.5px; background: #1f2925; }
.rangos .linea { position: absolute; top: 42px; height: 5px; background: #7fb0a1; }
.rangos .p { position: absolute; top: 34px; width: 21px; height: 21px; margin-left: -10px; border-radius: 50%; background: #016853; }
.rangos .v { position: absolute; top: 3px; width: 100px; margin-left: -50px; text-align: center; font-weight: 700; color: #016853; font-size: 22px; }
.rangos .eje { display: flex; font-size: 17px; color: #5f6f68; height: 28px; }
.rangos .eje .et { flex: 0 0 350px; }
.rangos .eje .pista { border: none; height: 28px; }
.rangos .eje span { position: absolute; top: 5px; width: 200px; margin-left: -100px; text-align: center; }

table.modelos { flex: 0 0 600px; border-collapse: collapse; font-size: 25px; line-height: 1.2; font-variant-numeric: tabular-nums; }
table.modelos th { padding: 0 16px 14px 16px; text-align: right; font-size: 21px; color: #12352b; border-bottom: 2.5px solid #12352b; }
table.modelos td { padding: 17px 16px; text-align: right; border-bottom: 1px solid #dde5e1; }
table.modelos th:first-child, table.modelos td:first-child { text-align: left; }
table.modelos tr.elegido td { background: #e6f0ec; color: #016853; font-weight: 700; }

.pasos { display: flex; gap: 22px; }
.pasos.bajos > div { min-height: 0; }
.particion { display: flex; gap: 4px; height: 86px; margin-top: 28px; }
.particion > div { display: flex; flex-direction: column; justify-content: center; padding: 0 18px; background: #016853; color: #ffffff; font-size: 19px; line-height: 1.15; white-space: nowrap; overflow: hidden; }
.particion strong { color: #ffffff; font-size: 29px; }
.particion .banda { background: #cddbd5; color: #1f2925; padding: 0 12px; }
.particion .banda strong { color: #1f2925; }
.particion .prueba { background: #12352b; }
.pasos > div { flex: 1 1 0; border-top: 5px solid #016853; background: #f4f8f6; padding: 20px 20px 20px 22px; font-size: 22px; line-height: 1.37; min-height: 256px; }
.pasos .t { font-size: 25px; font-weight: 700; color: #016853; margin: 0 0 10px 0; line-height: 1.2; }
.pasos p { margin: 0 0 8px 0; }

.tiempo { position: relative; display: flex; gap: 34px; padding-top: 44px; }
.tiempo .via { position: absolute; left: 0; right: 0; top: 15px; height: 4px; background: #7fb0a1; }
.tiempo .etapa { flex: 1 1 0; position: relative; font-size: 23px; line-height: 1.38; }
.tiempo .etapa .bola { position: absolute; top: -41px; left: 0; width: 28px; height: 28px; border-radius: 50%; background: #016853; border: 5px solid #ffffff; }
.tiempo .t { font-size: 27px; font-weight: 700; color: #016853; margin: 6px 0 10px 0; }

ol.accion { list-style: none; margin: 0; padding: 0; }
ol.accion li { position: relative; padding: 0 0 0 66px; margin: 0 0 19px 0; font-size: 25px; line-height: 1.32; min-height: 46px; }
ol.accion .i { position: absolute; left: 0; top: 0; width: 44px; height: 44px; line-height: 44px; border-radius: 50%; background: #016853; color: #ffffff; text-align: center; font-weight: 700; }
.fila > .demo { flex: 0 0 880px; }
.demo { position: relative; width: 880px; height: 528px; border: 1px solid #cddbd5; overflow: hidden; background: #ffffff; }
.demo img { height: 590px; margin: -18px auto 0 auto; }
.qr { width: 138px; height: 138px; }
"""

_CSS_PDF = """
@page { size: 1280px 720px; margin: 0; }
section { break-after: page; }
section:last-of-type { break-after: auto; }
"""

_CSS_WEB = """
html, body { height: 100%; overflow: hidden; background: #0d1f19; }
#lienzo { position: absolute; left: 50%; top: 50%; width: 1280px; height: 720px; transform-origin: 0 0; overflow: hidden; background: #ffffff; }
section { position: absolute; inset: 0; visibility: hidden; opacity: 0; transition: opacity .35s ease, visibility 0s .35s; }
section.activa { visibility: visible; opacity: 1; transition: opacity .35s ease; }
section [data-paso] { opacity: 0; transform: translateY(12px); transition: opacity .45s ease, transform .45s ease; }
section [data-paso].visto { opacity: 1; transform: none; }
.r, .linea, .pierde { transform: scaleX(0); transform-origin: left; }
.saldo .r.neg { transform-origin: right; }
.linea { transform-origin: center; }
.v, .p, .puntos i.no { opacity: 0; }
.puntos i.no { opacity: 1; background: #016853; border-color: #016853; }
.activa .r, .activa .linea, .activa .pierde { transform: none; transition: transform .8s cubic-bezier(.2,.7,.2,1) calc(var(--i, 0) * .13s + .25s); }
.activa .v, .activa .p { opacity: 1; transition: opacity .4s ease calc(var(--i, 0) * .13s + .75s); }
.activa .puntos i.no { background: #ffffff; border-color: #b9c7c1; transition: background .35s ease calc(var(--i) * .022s + .7s), border-color .35s ease calc(var(--i) * .022s + .7s); }
.demo iframe { position: absolute; left: 0; top: 0; width: 1173px; height: 704px; transform: scale(.75); transform-origin: 0 0; border: 0; opacity: 0; transition: opacity .4s ease; }
.demo iframe.listo { opacity: 1; }
#avance { position: fixed; left: 0; bottom: 0; height: 4px; background: #3fa287; transition: width .3s ease; z-index: 5; }
#reloj { position: fixed; right: 16px; top: 12px; font-size: 22px; padding: 5px 13px; background: #12352b; color: #ffffff; border-radius: 4px; display: none; z-index: 5; font-variant-numeric: tabular-nums; }
#reloj.tarde { background: #a3341f; }
#ayuda { position: fixed; inset: 0; background: rgba(13,31,25,.92); color: #ffffff; display: none; align-items: center; justify-content: center; z-index: 9; font-size: 24px; line-height: 1.9; }
#ayuda.si, #reloj.si { display: flex; }
#ayuda b { display: inline-block; min-width: 190px; color: #9fd6c5; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
@media print {
  @page { size: 1280px 720px; margin: 0; }
  html, body { height: auto; overflow: visible; background: #ffffff; }
  #lienzo { position: static; transform: none !important; height: auto; overflow: visible; }
  section { position: relative; visibility: visible; opacity: 1; break-after: page; }
  section [data-paso], .r, .linea, .pierde, .v, .p { opacity: 1 !important; transform: none !important; }
  .puntos i.no { background: #ffffff !important; border-color: #b9c7c1 !important; }
  .demo iframe, #avance, #reloj, #ayuda { display: none !important; }
}
"""

_JS = """
(() => {
  const L = document.getElementById("lienzo"), S = [...document.querySelectorAll("section")];
  const avance = document.getElementById("avance"), reloj = document.getElementById("reloj"), ayuda = document.getElementById("ayuda");
  let n = 0, paso = 0, inicio = null;
  const total = s => Math.max(0, ...[...s.querySelectorAll("[data-paso]")].map(e => +e.dataset.paso));
  const escala = () => {
    const k = Math.min(innerWidth / 1280, innerHeight / 720);
    L.style.transform = `scale(${k}) translate(-50%, -50%)`;
  };
  const mapa = () => {
    const d = document.querySelector(".demo[data-mapa]");
    if (!d || d.querySelector("iframe")) return;
    const f = document.createElement("iframe");
    f.title = "Mapa interactivo"; f.src = d.dataset.mapa;
    // Sin conexión el mapa no carga: se quita y queda la imagen fija de abajo.
    f.addEventListener("load", () => {
      try {
        const w = f.contentWindow, m = w && Object.keys(w).find(k => /^map_/.test(k) && w[k] && w[k].setView);
        if (!m) { f.remove(); return; }
        w.document.querySelectorAll(".leaflet-control-layers-expanded").forEach(e => e.classList.remove("leaflet-control-layers-expanded"));
        w.document.querySelectorAll("ul").forEach(e => { e.style.display = "none"; });
        w[m].invalidateSize(); w[m].setView([19.395, -99.15], 12);
      } catch (e) { /* abierto como archivo, el navegador no deja tocar el mapa: se muestra tal cual */ }
      f.classList.add("listo");
    });
    d.append(f);
  };
  const ver = () => {
    S.forEach((s, i) => s.classList.toggle("activa", i === n));
    S[n].querySelectorAll("[data-paso]").forEach(e => e.classList.toggle("visto", +e.dataset.paso <= paso));
    avance.style.width = `${100 * n / (S.length - 1)}%`;
    history.replaceState(null, "", `#${n + 1}`);
    const demo = S.findIndex(s => s.querySelector(".demo[data-mapa]"));
    if (demo >= 0 && n >= demo - 2) mapa();
  };
  const ir = (i, p = 0) => { n = Math.min(S.length - 1, Math.max(0, i)); paso = p === "fin" ? total(S[n]) : p; ver(); };
  const sigue = () => { if (inicio === null) inicio = Date.now(); if (paso < total(S[n])) { paso++; ver(); } else if (n < S.length - 1) ir(n + 1); };
  const antes = () => { if (paso > 0) { paso--; ver(); } else if (n > 0) ir(n - 1, "fin"); };
  addEventListener("keydown", e => {
    const k = e.key;
    if (["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"].includes(k)) { e.preventDefault(); sigue(); }
    else if (["ArrowLeft", "ArrowUp", "PageUp", "Backspace"].includes(k)) { e.preventDefault(); antes(); }
    else if (k === "Home") ir(0);
    else if (k === "End") ir(S.length - 1);
    else if (k === "f" || k === "F") document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    else if (k === "t" || k === "T") reloj.classList.toggle("si");
    else if (k === "r" || k === "R") { inicio = null; reloj.textContent = "0:00"; reloj.classList.remove("tarde"); }
    else if (k === "?" || k === "h" || k === "H") ayuda.classList.toggle("si");
    else if (k === "Escape") ayuda.classList.remove("si");
  });
  L.addEventListener("click", e => { if (!e.target.closest("a, .demo")) (e.clientX < innerWidth * .2 ? antes : sigue)(); });
  let x0 = null;
  addEventListener("touchstart", e => { x0 = e.touches[0].clientX; }, { passive: true });
  addEventListener("touchend", e => { const d = e.changedTouches[0].clientX - x0; if (Math.abs(d) > 60) (d < 0 ? sigue : antes)(); });
  addEventListener("blur", () => setTimeout(() => { if (document.activeElement.tagName === "IFRAME") document.querySelector(".demo").classList.add("usando"); }, 0));
  document.querySelectorAll(".demo").forEach(d => d.addEventListener("mouseleave", () => { if (document.activeElement.tagName === "IFRAME") { document.activeElement.blur(); window.focus(); } }));
  setInterval(() => {
    if (inicio === null) return;
    const s = Math.floor((Date.now() - inicio) / 1000);
    reloj.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    reloj.classList.toggle("tarde", s >= 600);
  }, 500);
  addEventListener("resize", escala);
  addEventListener("hashchange", () => ir((parseInt(location.hash.slice(1)) || 1) - 1));
  escala();
  ir((parseInt(location.hash.slice(1)) || 1) - 1);
})();
"""

_AYUDA = (
    "<div><b>→ o espacio</b>avanzar<br><b>←</b>regresar<br><b>F</b>pantalla completa<br>"
    "<b>T</b>mostrar el cronómetro<br><b>R</b>poner el cronómetro en cero<br>"
    "<b>H</b>esta ayuda</div>"
)


class _Lector:
    """Da las cifras a las gráficas: su valor crudo y su texto, desde las mismas tablas."""

    def __init__(self, cifras: dict[str, reporte.Cifra], tablas: Path):
        self.cifras, self.tablas = cifras, tablas

    def x(self, nombre: str) -> float:
        """El valor sin redondear."""
        return float(reporte.crudo(nombre, self.cifras, self.tablas))

    def t(self, nombre: str) -> str:
        """El texto, con el formato del reporte."""
        return reporte.valor(nombre, self.cifras, self.tablas)


def _puntos(v: _Lector) -> str:
    """Cien cafeterías; las vacías son las que cerraron."""
    cierran = round(100 * v.x("etiqueta.cierre_y_id"))
    sobreviven = 100 - cierran
    bolas = "<i></i>" * sobreviven + "".join(
        f'<i class="no" style="--i:{i}"></i>' for i in range(cierran)
    )
    return (
        f'<div class="puntos">{bolas}</div>'
        f'<p class="leyenda"><i></i>{sobreviven} siguen <i class="no"></i>{cierran} ya no están</p>'
    )


def _umbral(v: _Lector) -> str:
    """La probabilidad de 0 a 100%: dónde se pierde, dónde se gana y dónde está el promedio."""
    t = 100 * v.x("negocio.t_estrella")
    p = 100 * (1 - v.x("etiqueta.cierre_y_id"))
    return (
        '<div class="escala"><div class="barra"></div>'
        f'<div class="pierde" style="width:{t:.2f}%"></div>'
        '<div class="dentro" style="left:18px;color:#44544d">se pierde dinero en promedio</div>'
        '<div class="dentro" style="right:18px;color:#ffffff">se gana en promedio</div>'
        f'<div class="marca" style="left:{p:.2f}%;top:80px;height:68px"></div>'
        f'<div class="rotulo" style="right:{100 - p:.2f}%;top:152px;text-align:right">'
        f"<strong>{v.t('etiqueta.sobrevive_y_id')}</strong><br>el promedio de la ciudad</div>"
        f'<div class="marca" style="left:{t:.2f}%;top:66px;height:82px"></div>'
        f'<div class="rotulo" style="left:{t:.2f}%;top:0">'
        f"<strong>{v.t('negocio.t_estrella_pct')}</strong><br>el umbral para abrir</div></div>"
    )


def _barras(filas: list[tuple[str, float, str, bool]], maximo: float) -> str:
    """Barras horizontales desde cero: etiqueta, valor, texto y si se destaca."""
    partes = []
    for i, (etiqueta, x, texto, destaca) in enumerate(filas):
        ancho = 100 * x / maximo
        partes.append(
            f'<div class="b"><div class="et">{etiqueta}</div><div class="pista">'
            f'<div class="r{" si" if destaca else ""}" style="width:{ancho:.2f}%;--i:{i}"></div>'
            f'<div class="v" style="left:{ancho:.2f}%;--i:{i}">{texto}</div></div></div>'
        )
    return f'<div class="barras">{"".join(partes)}</div>'


def _embudo(v: _Lector) -> str:
    """De todo el directorio a las cafeterías que se siguieron."""
    pasos = (
        ("En el directorio del INEGI, 2020", "cohorte.clase", False),
        ("Fijas, en la ciudad y sin cadenas", "cohorte.sin_cadenas", False),
        ("Nuevas: abrieron de 2016 a 2019", "cohorte.n", True),
    )
    return _barras([(e, v.x(c), v.t(c), d) for e, c, d in pasos], 1.2 * v.x("cohorte.clase"))


def _distancia(v: _Lector) -> str:
    """El cierre según la distancia a la cadena más cercana: forma de U."""
    grupos = (
        ("250 m o menos", "eda.h1_250", True),
        ("250 a 500 m", "eda.h1_500", False),
        ("500 m a 1 km", "eda.h1_1000", False),
        ("1 a 2 km", "eda.h1_2000", False),
        ("Más de 2 km", "eda.h1_lejos", True),
    )
    return _barras([(e, v.x(c), v.t(c), d) for e, c, d in grupos], 0.78)


def _rangos(v: _Lector) -> str:
    """El AUC de las tres pruebas con su intervalo de 95%, contra el azar."""
    izq, der = 0.46, 0.64

    def pos(x: float) -> float:
        """De AUC a porcentaje del ancho."""
        return 100 * (x - izq) / (der - izq)

    pruebas = (
        ("Validación cruzada anidada", "dentro del entrenamiento", "cv.auc", "cv.auc_t"),
        ("Prueba final", f"{v.t('particion.test')} cafeterías, una sola vez", "test.auc", "test.auc_t"),
        ("Otra época", "aprende de 2010–2014, se prueba en 2016–2019", "backtest.auc", "backtest.auc"),
    )  # fmt: skip
    filas = []
    for i, (nombre, nota, centro, rango) in enumerate(pruebas):
        a, b, c = v.x(f"{rango}_inf"), v.x(f"{rango}_sup"), v.x(centro)
        filas.append(
            f'<div class="b"><div class="et"><strong>{nombre}</strong><small>{nota}</small></div>'
            f'<div class="pista"><div class="azar" style="left:{pos(0.5):.2f}%"></div>'
            f'<div class="linea" style="left:{pos(a):.2f}%;width:{pos(b) - pos(a):.2f}%;--i:{i}"></div>'
            f'<div class="p" style="left:{pos(c):.2f}%;--i:{i}"></div>'
            f'<div class="v" style="left:{pos(c):.2f}%;--i:{i}">{v.t(centro)}</div></div></div>'
        )
    eje = "".join(
        f'<span style="left:{pos(x):.2f}%">{t}</span>'
        for x, t in ((0.5, "0.50, el azar"), (0.55, "0.55"), (0.6, "0.60"))
    )
    return (
        f'<div class="rangos">{"".join(filas)}<div class="eje"><div class="et"></div>'
        f'<div class="pista">{eje}</div></div></div>'
    )


def _saldo(v: _Lector) -> str:
    """El valor esperado por cafetería de cada forma de elegir, alrededor de cero."""
    formas = (
        ("Donde hay más gente", "test.ve_top10_b1"),
        ("El método publicado", "test.ve_top10_b2a"),
        ("Al azar", "test.ve_azar"),
        ("Donde ya hay cadenas", "test.ve_top10_b2b"),
        ("Nuestro modelo", "test.ve_top10"),
    )
    x = [v.x(c) for _, c in formas]
    izq, der = min(x) * 2.45, max(x) * 1.6
    ancho = der - izq
    cero = 100 * -izq / ancho
    filas = []
    for i, ((nombre, clave), valor) in enumerate(zip(formas, x, strict=True)):
        largo = 100 * abs(valor) / ancho
        si = " si" if clave == "test.ve_top10" else ""
        if valor < 0:
            barra = f'<div class="r neg" style="left:{cero - largo:.2f}%;width:{largo:.2f}%;--i:{i}"></div>'
            texto = f'<div class="v" style="right:{100 - cero + largo + 1.5:.2f}%;--i:{i}">{v.t(clave)}</div>'
        else:
            barra = f'<div class="r{si}" style="left:{cero:.2f}%;width:{largo:.2f}%;--i:{i}"></div>'
            texto = f'<div class="v{si}" style="left:{cero + largo + 1.5:.2f}%;--i:{i}">+{v.t(clave)}</div>'
        filas.append(
            f'<div class="b"><div class="et{si}">{nombre}</div><div class="pista">{barra}'
            f'<div class="cero" style="left:{cero:.2f}%"></div>{texto}</div></div>'
        )
    return f'<div class="saldo">{"".join(filas)}</div>'


def _particion(v: _Lector) -> str:
    """Cómo se partieron las cafeterías: entrenamiento, franja y prueba final, a escala."""
    partes = (
        ("con estas aprende", "particion.train", "ent"),
        ("franja", "particion.banda", "banda"),
        ("prueba final, una vez", "particion.test", "prueba"),
    )
    total = sum(v.x(c) for _, c, _ in partes)
    return (
        '<div class="particion">'
        + "".join(
            f'<div class="{k}" style="width:{100 * v.x(c) / total:.2f}%"><strong>{v.t(c)}</strong>{e}</div>'
            for e, c, k in partes
        )
        + "</div>"
    )


def _mercados(v: _Lector) -> str:
    """La supervivencia de las que comparten el punto con otra independiente y del resto."""
    grupos = (
        ("Comparten el punto con otra", "punto.comparte_superv", True),
        ("Las demás", "punto.resto_superv", False),
    )
    return _barras([(e, v.x(c), v.t(c), d) for e, c, d in grupos], 0.82)


GRAFICAS = {
    "puntos": _puntos,
    "umbral": _umbral,
    "embudo": _embudo,
    "distancia": _distancia,
    "rangos": _rangos,
    "saldo": _saldo,
    "mercados": _mercados,
    "particion": _particion,
}
"""Las gráficas de la presentación, por el nombre con que se piden en el HTML."""


def _pie(parte: str | None, n: int, total: int) -> str:
    """El pie: los capítulos, con el actual marcado, y el número de la diapositiva."""
    num = f'<p class="num">{n} / {total}</p>'
    if parte is None:
        return num
    capitulos = "".join(
        f'<span class="{"actual" if str(i) == parte else "otro"}">{nombre}</span>'
        for i, nombre in enumerate(PARTES, 1)
    )
    return f'<div class="pie">{capitulos}{num}</div>'


def armar(
    plantilla: str,
    base: Path,
    final: bool = False,
    cifras: dict[str, reporte.Cifra] = reporte.CIFRAS,
    tablas: Path = config.TABLAS,
) -> tuple[str, list[str]]:
    """Llena las cifras, dibuja las gráficas, revisa las figuras y numera las diapositivas.

    Args:
        plantilla: el HTML con las `<section>`.
        base: la carpeta de las rutas relativas de las figuras.
        final: si es verdadero, falla si algo está pendiente.
        cifras: los marcadores y de dónde salen.
        tablas: la carpeta de las tablas.

    Returns:
        El HTML listo y la lista de lo pendiente (cifras, gráficas y figuras).

    Raises:
        SystemExit: con `final=True`, si queda algo pendiente.
    """
    texto, pendientes = reporte.llenar(plantilla, cifras=cifras, tablas=tablas)
    texto = _PENDIENTE.sub(r'<span class="pendiente">\1</span>', texto)
    lector = _Lector(cifras, tablas)

    def grafica(m: re.Match) -> str:
        """La gráfica, o la marca de pendiente si le falta una cifra."""
        try:
            return GRAFICAS[m.group(1)](lector)
        except reporte.Pendiente:
            pendientes.append(m.group(1))
            return f'<span class="pendiente">{m.group(1)}</span>'

    def figura(m: re.Match) -> str:
        """La figura si existe; si no, la marca de pendiente."""
        if (base / m.group(1)).exists():
            return m.group(0)
        pendientes.append(m.group(1))
        return f'<span class="pendiente">{m.group(1)}</span>'

    texto = _FIGURA.sub(figura, _GRAFICA.sub(grafica, texto))
    total = len(_SECCION.findall(texto))
    cuenta = iter(range(1, total + 1))

    def seccion(m: re.Match) -> str:
        """La diapositiva con su pie."""
        parte = re.search(r'data-parte="(\d)"', m.group(1))
        pie = _pie(parte.group(1) if parte else None, next(cuenta), total)
        return f"<section{m.group(1)}>{m.group(2)}{pie}</section>"

    texto = _SECCION.sub(seccion, texto)
    if final and pendientes:
        raise SystemExit(f"Faltan {len(pendientes)}: {', '.join(pendientes)}")
    return texto, pendientes


def _tipografia() -> str:
    """Ubuntu Sans recortada al español, dentro del CSS; vacío si esta computadora no la tiene."""
    if not shutil.which("fc-match"):
        return ""
    ruta = subprocess.run(
        ["fc-match", "-f", "%{family}|%{file}", "Ubuntu Sans"], capture_output=True, text=True
    ).stdout
    familia, _, archivo = ruta.partition("|")
    if "Ubuntu Sans" not in familia or not Path(archivo).exists():
        return ""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    fuente = TTFont(archivo, recalcTimestamp=False)  # para que dos corridas den el mismo archivo
    opciones = subset.Options()
    opciones.layout_features = ["kern", "liga", "tnum", "mark"]
    recorte = subset.Subsetter(opciones)
    letras = [*range(0x20, 0x7F), *range(0xA0, 0x100), *range(0x2010, 0x2027), 0x2190, 0x2192]
    recorte.populate(unicodes=[*letras, 0x2212])
    recorte.subset(fuente)
    recortada = io.BytesIO()
    fuente.save(recortada)
    recortada.seek(0)
    fuente = TTFont(recortada, recalcTimestamp=False)
    ejes = {e.axisTag for e in fuente["fvar"].axes} if "fvar" in fuente else set()
    if limites := {k: v for k, v in (("wdth", 100), ("wght", (400, 700))) if k in ejes}:
        fuente = instancer.instantiateVariableFont(fuente, limites)
    fuente.flavor = "woff2"
    salida = io.BytesIO()
    fuente.save(salida)
    datos = base64.b64encode(salida.getvalue()).decode()
    return (
        '@font-face { font-family: "Ubuntu Sans"; font-weight: 400 700; '
        f"src: url(data:font/woff2;base64,{datos}) format('woff2'); }}\n"
    )


def a_web(html: str, base: Path) -> str:
    """La página interactiva en un solo archivo: estilos, tipografía, imágenes y controles dentro."""

    def incrustar(m: re.Match) -> str:
        """La imagen como `data:`."""
        ruta = base / m.group(1)
        tipo = mimetypes.guess_type(ruta.name)[0]
        datos = base64.b64encode(ruta.read_bytes()).decode()
        return m.group(0).replace(m.group(1), f"data:{tipo};base64,{datos}")

    titulo = re.search(r"<title>(.*?)</title>", html).group(1)
    secciones = "".join(m.group(0) for m in _SECCION.finditer(_FIGURA.sub(incrustar, html)))
    return (
        '<!DOCTYPE html>\n<html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{titulo}</title><style>{_tipografia()}{CSS}{_CSS_WEB}</style></head>"
        f'<body><div id="lienzo">{secciones}</div><div id="avance"></div>'
        f'<div id="reloj">0:00</div><div id="ayuda">{_AYUDA}</div>'
        f"<script>{_JS}</script></body></html>\n"
    )


def generar(
    final: bool = False,
    origen: Path = HTML,
    salida: Path = PDF,
    web: Path | None = WEB,
    base: Path | None = None,
) -> list[str]:
    """Escribe el PDF y la página, y devuelve lo pendiente.

    Args:
        final: falla si queda algo pendiente.
        origen: la plantilla.
        salida: el PDF.
        web: la página interactiva; `None` para no escribirla.
        base: la carpeta de las figuras relativas; por omisión, la de la plantilla.
    """
    base = origen.parent if base is None else base
    html, pendientes = armar(origen.read_text(encoding="utf-8"), base, final)
    pdf.escribir(html, salida, base, CSS + _CSS_PDF)
    if web is not None and not pendientes:
        web.write_text(a_web(html, base), encoding="utf-8")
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
    else:
        print(f"Presentación interactiva: {WEB.relative_to(config.RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
