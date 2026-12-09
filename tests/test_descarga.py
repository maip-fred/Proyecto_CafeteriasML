"""Pruebas de la descarga y del manifest, sin red (PLAN.md §6.3)."""

import zipfile

import pytest

from cafes import config, descarga


def _zip(ruta, archivos):
    """Escribe un zip con los archivos dados ({nombre: contenido})."""
    with zipfile.ZipFile(ruta, "w") as zf:
        for nombre, contenido in archivos.items():
            zf.writestr(nombre, contenido)
    return ruta


def test_la_pagina_html_de_error_no_cuenta_como_zip(tmp_path):
    html = tmp_path / "denue_09_9999_csv.zip"
    html.write_text("<!DOCTYPE html><html><body>No encontrado</body></html>")
    assert not descarga.es_zip(html)
    assert descarga.es_zip(_zip(tmp_path / "ok.zip", {"a.csv": "x"}))


def test_fecha_del_diccionario_denue(tmp_path):
    z = _zip(
        tmp_path / "d.zip",
        {
            "diccionario_de_datos/denue_diccionario_de_datos.csv": "DICCIONARIO DE DATOS DENUE (25/11/2026),,,,\n"
        },
    )
    assert descarga.fecha_diccionario_denue(z) == "11/2026"
    assert (
        descarga.fecha_diccionario_denue(_zip(tmp_path / "s.zip", {"DenueCSV09.csv": "x"})) is None
    )


def test_manifest_ida_y_vuelta(tmp_path):
    filas = {"b": {"fuente": "b", "sha256": "2"}, "a": {"fuente": "a", "sha256": "1"}}
    ruta = tmp_path / "manifest.csv"
    descarga.escribir_manifest(filas, ruta)
    leido = descarga.leer_manifest(ruta)
    assert list(leido) == ["a", "b"]
    assert leido["a"]["sha256"] == "1" and leido["a"]["url"] == ""


def test_archivo_existente_se_registra_y_luego_no_se_vuelve_a_bajar(tmp_path, monkeypatch):
    destino = _zip(tmp_path / "x.zip", {"a.csv": "x"})
    fuente = config.Fuente("x", ("https://ejemplo.invalid/x.zip",), destino, "lic", "cita", "2020")

    def sin_red(*_args, **_kwargs):
        """Sustituye la descarga: si se llama, la prueba falla."""
        raise AssertionError("no debería intentar bajar nada")

    monkeypatch.setattr(descarga, "_bajar", sin_red)
    fila = descarga.descargar(fuente, {})
    assert fila["sha256"] == descarga.sha256(destino)
    assert descarga.descargar(fuente, {"x": fila}) == fila


def test_archivo_que_cambio_respecto_al_manifest_es_error(tmp_path):
    destino = _zip(tmp_path / "x.zip", {"a.csv": "x"})
    fuente = config.Fuente("x", ("https://ejemplo.invalid/x.zip",), destino, "lic", "cita", "2020")
    with pytest.raises(RuntimeError, match="no coincide"):
        descarga.descargar(fuente, {"x": {"sha256": "otro"}})


def test_las_claves_de_fuentes_son_unicas():
    claves = [f.clave for f in config.FUENTES]
    assert len(claves) == len(set(claves))
