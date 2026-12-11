"""La presentación: cifras, gráficas y figuras desde los archivos, y el guion a su medida."""

import re

import pandas as pd
import pytest

from cafes import diapositivas, reporte

CIFRAS = {
    "a.hay": reporte.Cifra("t.csv", "x", (), "entero"),
    "a.falta": reporte.Cifra("no_existe.csv", "x", (), "entero"),
}


@pytest.fixture
def carpeta(tmp_path):
    """Una tabla y una figura que existen."""
    pd.DataFrame({"x": [1234]}).to_csv(tmp_path / "t.csv", index=False)
    (tmp_path / "si.png").write_bytes(b"png")
    return tmp_path


def test_llena_numera_y_avisa_lo_pendiente(carpeta):
    html = (
        '<section>{{ a.hay }}<img src="si.png" alt="x"></section>'
        '<section>{{ a.falta }}<img src="no.png" alt="y"></section>'
    )
    texto, pendientes = diapositivas.armar(html, carpeta, cifras=CIFRAS, tablas=carpeta)
    assert "1,234" in texto and '<img src="si.png" alt="x">' in texto
    assert pendientes == ["a.falta", "no.png"]
    assert texto.count('class="pendiente"') == 2 and "⟦" not in texto
    assert "1 / 2</p></section>" in texto and "2 / 2</p></section>" in texto


def test_final_falla_si_falta_algo(carpeta):
    diapositivas.armar("<section>{{ a.hay }}</section>", carpeta, True, CIFRAS, carpeta)
    with pytest.raises(SystemExit, match="no.png"):
        diapositivas.armar(
            '<section><img src="no.png" alt=""></section>', carpeta, True, CIFRAS, carpeta
        )


def test_la_plantilla_se_arma_completa():
    plantilla = diapositivas.HTML.read_text(encoding="utf-8")
    html, pendientes = diapositivas.armar(plantilla, diapositivas.HTML.parent)
    assert pendientes == []
    assert "[[" not in html and "{{" not in html
    assert set(diapositivas._GRAFICA.findall(plantilla)) == set(diapositivas.GRAFICAS)
    for parte in range(1, len(diapositivas.PARTES) + 1):  # la historia pasa por los cinco capítulos
        assert f'data-parte="{parte}"' in plantilla


def test_las_barras_miden_lo_que_dicen():
    html = diapositivas._barras([("a", 50, "50", True), ("b", 25, "25", False)], 100)
    assert 'style="width:50.00%' in html and 'style="width:25.00%' in html


def test_el_saldo_pone_las_perdidas_a_la_izquierda_del_cero():
    lector = diapositivas._Lector(reporte.CIFRAS, diapositivas.config.TABLAS)
    html = diapositivas._saldo(lector)
    cero = float(re.search(r'class="cero" style="left:([\d.]+)%', html).group(1))
    negativas = re.findall(r'class="r neg" style="left:([\d.]+)%;width:([\d.]+)%', html)
    positivas = re.findall(r'class="r si" style="left:([\d.]+)%', html)
    assert len(negativas) == 4 and len(positivas) == 1
    assert all(abs(float(a) + float(b) - cero) < 0.02 for a, b in negativas)
    assert float(positivas[0]) == cero


def test_la_pagina_va_en_un_solo_archivo(carpeta):
    html = '<title>T</title><section>x<img src="si.png" alt="x"></section>'
    web = diapositivas.a_web(html, carpeta)
    assert 'src="data:image/png;base64,' in web
    assert "si.png" not in web
    assert '<div id="lienzo"><section>' in web


def test_el_guion_coincide_con_las_diapositivas_y_cabe_en_el_tiempo():
    """Una entrada por diapositiva, sin huecos, hasta 10:25 (decisión del equipo); tantos clics como avances."""
    guion = (diapositivas.HTML.parent / "exposicion.md").read_text(encoding="utf-8")
    secciones = diapositivas._SECCION.findall(diapositivas.HTML.read_text(encoding="utf-8"))
    partes = re.findall(
        r"^### (\d+)\. .*? · \w+ · (\d+):(\d+) a (\d+):(\d+)\n\n> (.*)$", guion, flags=re.MULTILINE
    )
    assert [int(p[0]) for p in partes] == list(range(1, len(secciones) + 1))
    fin = 0
    for (n, m0, s0, m1, s1, texto), (_, html) in zip(partes, secciones, strict=True):
        inicio, siguiente = int(m0) * 60 + int(s0), int(m1) * 60 + int(s1)
        assert inicio == fin, n
        palabras = len(re.sub(r"\[clic\]\{\.clic\}|\*\(.*?\)\*", "", texto).split())
        assert 60 * palabras / (siguiente - inicio) <= 155, n
        avances = max([0, *map(int, re.findall(r'data-paso="(\d)"', html))])
        ultimo = int(n) == len(secciones)
        assert texto.count("[clic]") == avances + (0 if ultimo else 1), n
        fin = siguiente
    assert fin <= 625
