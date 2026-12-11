"""El reporte: cada marcador sale de una tabla, y lo que falta se marca o detiene la generación."""

import json

import pandas as pd
import pytest

from cafes import config, reporte
from cafes.reporte import Cifra


@pytest.fixture
def tablas(tmp_path):
    """Una carpeta de tablas chica: un CSV con filas repetidas y un JSON anidado."""
    pd.DataFrame(
        {"cifra": ["auc", "dve", "dve"], "valor": [0.61234, -1234.4, 5.0], "grupo": ["a", "a", "b"]}
    ).to_csv(tmp_path / "metricas.csv", index=False)
    (tmp_path / "resumen.json").write_text(json.dumps({"n": 690, "cierre": {"y": 0.5}}))
    return tmp_path


CIFRAS = {
    "auc": Cifra("metricas.csv", "valor", (("cifra", "auc"),), "dec3"),
    "dve_a": Cifra("metricas.csv", "valor", (("cifra", "dve"), ("grupo", "a")), "pesos"),
    "dve": Cifra("metricas.csv", "valor", (("cifra", "dve"),), "pesos"),
    "n": Cifra("resumen.json", "n", (), "entero"),
    "cierre": Cifra("resumen.json", "cierre.y", (), "pct1"),
    "falta": Cifra("no_existe.csv", "valor", (), "dec3"),
    "sin_fila": Cifra("metricas.csv", "valor", (("cifra", "ece"),), "dec3"),
    "n_dve": Cifra("metricas.csv", reporte.N_FILAS, (("cifra", "dve"),), "entero"),
    "suma_dve": Cifra("metricas.csv", reporte.SUMA + "valor", (("cifra", "dve"),), "pesos"),
    "n_todas": Cifra("metricas.csv", reporte.N_FILAS, (), "entero"),
}


def test_valor_lee_csv_y_json_con_formato(tablas):
    assert reporte.valor("auc", CIFRAS, tablas) == "0.612"
    assert reporte.valor("dve_a", CIFRAS, tablas) == "−$1,234"
    assert reporte.valor("n", CIFRAS, tablas) == "690"
    assert reporte.valor("cierre", CIFRAS, tablas) == "50.0%"
    assert reporte.valor("n_dve", CIFRAS, tablas) == "2"  # cuenta filas, sin exigir una sola
    assert reporte.valor("n_todas", CIFRAS, tablas) == "3"
    assert reporte.valor("suma_dve", CIFRAS, tablas) == "−$1,229"


def test_lo_que_no_existe_es_pendiente_y_lo_ambiguo_es_error(tablas):
    with pytest.raises(reporte.Pendiente):
        reporte.valor("falta", CIFRAS, tablas)
    with pytest.raises(reporte.Pendiente):
        reporte.valor("sin_fila", CIFRAS, tablas)
    with pytest.raises(ValueError, match="2 filas"):
        reporte.valor("dve", CIFRAS, tablas)
    with pytest.raises(KeyError):
        reporte.valor("otra", CIFRAS, tablas)


def test_formatos_sin_menos_cero():
    assert reporte.FORMATOS["pesos"](-0.4) == "$0"
    assert reporte.FORMATOS["pesos"](93219.5) == "$93,220"
    assert reporte.FORMATOS["miles"](492607.7) == "$493 mil"
    assert reporte.FORMATOS["puntos"](0.1442) == "14.4 puntos"
    assert reporte.FORMATOS["metros"](1000) == "1,000 m"
    assert reporte.FORMATOS["puntos"](-0.0001) == "0.0 puntos"
    assert reporte.FORMATOS["puntos"](-0.098) == "−9.8 puntos"
    assert reporte.FORMATOS["millones"](-26.1e6) == "−$26.1 millones"


def test_llenar_marca_las_pendientes_y_la_final_falla(tablas):
    texto = "AUC {{ auc }}, n {{n}}, ECE {{ falta }} y otra vez {{ falta }}."
    lleno, pendientes = reporte.llenar(texto, cifras=CIFRAS, tablas=tablas)
    assert lleno == "AUC 0.612, n 690, ECE [⟦falta⟧]{.pendiente} y otra vez [⟦falta⟧]{.pendiente}."
    assert pendientes == ["falta"]
    with pytest.raises(SystemExit, match="falta"):
        reporte.llenar(texto, final=True, cifras=CIFRAS, tablas=tablas)
    with pytest.raises(KeyError, match="desconocida"):
        reporte.llenar("{{ desconocida }}", cifras=CIFRAS, tablas=tablas)


def test_numera_figuras_y_tablas_en_orden_de_aparicion():
    texto = (
        "Ver Figura {fig:b} y Tabla {tab:t}.\n\n![Figura {fig:a}. Uno](a.png)\n\n"
        "![Figura {fig:b}. Dos](b.png)\n\n: Tabla {tab:t}. Tres\n"
    )
    assert reporte.numerar(texto) == (
        "Ver Figura 2 y Tabla 1.\n\n![Figura 1. Uno](a.png)\n\n"
        "![Figura 2. Dos](b.png)\n\n: Tabla 1. Tres\n"
    )
    with pytest.raises(ValueError, match="fig:z"):
        reporte.numerar(texto + "Figura {fig:z}")
    with pytest.raises(ValueError, match="dos veces"):
        reporte.numerar(texto + "\n![Figura {fig:a}. Otra](a.png)")


def test_cada_figura_y_tabla_del_reporte_se_menciona_en_el_texto():
    texto = reporte.MD.read_text(encoding="utf-8")
    menciones = reporte.REFERENCIA.findall(texto)
    definidas = reporte.DEFINICION.findall(texto)
    anexos = {"tab:glosario", "tab:repositorio"}
    assert len(definidas) > 25
    assert not [d for d in definidas if menciones.count(d) < 2 and d not in anexos]


def test_el_indice_lleva_secciones_y_subsecciones():
    html = '<h2 id="a">1. Uno</h2><h3 id="b">1.1 <em>Dos</em></h3><h4 id="c">No</h4>'
    indice = reporte.indice(html)
    assert '<li class="n2"><a href="#a">1. Uno</a></li>' in indice
    assert '<li class="n3"><a href="#b">1.1 Dos</a></li>' in indice
    assert "No" not in indice


@pytest.mark.parametrize(
    "archivo", ["reporte.md", "exposicion.md", "explicacion.md", "diapositivas.html"]
)
def test_cada_marcador_del_reporte_y_la_exposicion_esta_registrado(archivo):
    texto = (reporte.MD.parent / archivo).read_text(encoding="utf-8")
    marcadores = set(reporte.MARCADOR.findall(texto))
    assert marcadores, f"{archivo} no tiene marcadores"
    assert marcadores <= set(reporte.CIFRAS)


def test_las_cifras_con_tabla_ya_existente_se_resuelven():
    # una tabla que ya existe con un filtro o una columna mal escritos daría Pendiente o error
    for nombre, c in reporte.CIFRAS.items():
        if (config.TABLAS / c.archivo).exists():
            assert reporte.valor(nombre), nombre
