"""Pruebas de la lectura de la etiqueta congelada del Gate 0 (PLAN.md §7.5)."""

import pytest

from cafes import etiqueta


def test_pendiente_congelada_y_no_candidata(tmp_path):
    p = tmp_path / "preregistro.md"
    p.write_text("## 3. Etiqueta\n\n**Etiqueta principal:** _(pendiente del Gate 0)_\n", "utf-8")
    assert etiqueta.congelada(p) is None
    p.write_text("**Etiqueta principal:** `y_enlace_rs`\n", "utf-8")
    assert etiqueta.congelada(p) == "y_enlace_rs"
    p.write_text("**Etiqueta principal:** `y_otra`\n", "utf-8")
    with pytest.raises(ValueError, match="no es candidata"):
        etiqueta.congelada(p)
