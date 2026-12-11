"""Las diapositivas: cifras y figuras desde los archivos, y lo pendiente a la vista."""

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
