"""Pruebas de `comparar`: el redondeo no es un cambio, y un resultado distinto sí se reporta."""

import subprocess

import pandas as pd
import pytest

from cafes import comparar

TABLA = pd.DataFrame(
    {"variable": ["a", "b", "c"], "entra": ["True", "False", "True"], "valor": ["0.1", "", "90925"]}
)


def test_el_redondeo_no_es_un_cambio():
    otra = TABLA.assign(valor=["0.10000000000000002", "", "90925.00000000001"])
    cambios, mayor = comparar.diferencias(TABLA, otra)
    assert cambios == []
    assert 0 < mayor < 1e-12


@pytest.mark.parametrize(
    ("columna", "valores"),
    [
        ("valor", ["0.11", "", "90925"]),
        ("valor", ["0.1", "0.2", "90925"]),  # apareció un número donde no había
        ("valor", ["0.1", "", "90926"]),
        ("entra", ["True", "True", "True"]),
        ("variable", ["a", "b", "d"]),
    ],
)
def test_un_resultado_distinto_si_se_reporta(columna, valores):
    cambios, _ = comparar.diferencias(TABLA, TABLA.assign(**{columna: valores}))
    assert len(cambios) == 1
    assert f"«{columna}», 1 de 3 filas" in cambios[0]


def test_otra_forma_es_un_cambio():
    assert comparar.diferencias(TABLA, TABLA.iloc[:2])[0]
    assert comparar.diferencias(TABLA, TABLA.rename(columns={"valor": "otro"}))[0]


def test_compara_la_carpeta_con_el_ultimo_commit(tmp_path):
    def git(*args):
        autor = ["-c", "user.name=prueba", "-c", "user.email=prueba@example.com"]
        subprocess.run(["git", *autor, *args], cwd=tmp_path, check=True, capture_output=True)

    tablas = tmp_path / "reports" / "tablas"
    tablas.mkdir(parents=True)
    (tmp_path / "data" / "manual").mkdir(parents=True)
    for nombre in ("igual", "redondeo", "cambia", "falta"):
        (tablas / f"{nombre}.csv").write_text("x\n0.5\n", encoding="utf-8")
    git("init")
    git("add", ".")
    git("-c", "commit.gpgsign=false", "commit", "-m", "tablas")
    (tablas / "redondeo.csv").write_text("x\n0.5000000000000001\n", encoding="utf-8")
    (tablas / "cambia.csv").write_text("x\n0.6\n", encoding="utf-8")
    (tablas / "falta.csv").unlink()

    n, cambios, mayor = comparar.comparar(tmp_path)
    assert n == 4
    assert set(cambios) == {"reports/tablas/cambia.csv", "reports/tablas/falta.csv"}
    assert 0 < mayor < 1e-12
