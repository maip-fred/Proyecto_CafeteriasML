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


def _con_red(monkeypatch, origen):
    """Sustituye la descarga por una copia del archivo `origen`."""

    def bajar(_url, destino):
        """Escribe el archivo parcial, como `descarga._bajar`."""
        tmp = destino.with_name(destino.name + ".parcial")
        tmp.write_bytes(origen.read_bytes())
        return tmp

    monkeypatch.setattr(descarga, "_bajar", bajar)


def test_una_descarga_igual_a_la_registrada_no_cambia_el_manifest(tmp_path, monkeypatch):
    destino = tmp_path / "x.zip"
    fuente = config.Fuente("x", ("https://ejemplo.invalid/x.zip",), destino, "lic", "cita", "2020")
    origen = _zip(tmp_path / "origen.zip", {"a.csv": "x"})
    _con_red(monkeypatch, origen)
    previa = {"fuente": "x", "fecha_descarga": "2026-12-08", "sha256": descarga.sha256(origen)}
    assert descarga.descargar(fuente, {"x": previa}) == previa  # conserva la fecha original
    assert destino.exists()


def test_una_descarga_distinta_a_la_registrada_es_error(tmp_path, monkeypatch):
    destino = tmp_path / "x.zip"
    fuente = config.Fuente("x", ("https://ejemplo.invalid/x.zip",), destino, "lic", "cita", "2020")
    _con_red(monkeypatch, _zip(tmp_path / "origen.zip", {"a.csv": "otro contenido"}))
    with pytest.raises(RuntimeError, match="cambió"):
        descarga.descargar(fuente, {"x": {"sha256": "registrado"}})
    assert not destino.exists()
    nueva = descarga.descargar(fuente, {"x": {"sha256": "registrado"}}, forzar=True)
    assert nueva["sha256"] == descarga.sha256(destino)


def test_el_manifest_y_las_fuentes_coinciden():
    """`just datos` baja todo lo que `just verificar` revisa (si no, un clon limpio falla)."""
    assert set(descarga.leer_manifest()) == {f.clave for f in config.FUENTES}
    assert all(f.nivel <= config.CAFES_NIVEL for f in config.FUENTES)


def test_los_modelos_solo_se_guardan_con_el_sha_del_preregistro(tmp_path, monkeypatch):
    from cafes import particion, preregistro

    origen = _zip(tmp_path / "origen.zip", {"a.csv": "x"})
    _con_red(monkeypatch, origen)
    bueno = descarga.sha256(origen)
    monkeypatch.setattr(particion, "hash_registrado", lambda: bueno)
    monkeypatch.setattr(preregistro, "hash_modelo_b", lambda: bueno)
    carpeta = tmp_path / "models"
    carpeta.mkdir()
    assert all("bajado" in x for x in descarga.bajar_modelos(carpeta))
    assert all("ya estaba" in x for x in descarga.bajar_modelos(carpeta))
    monkeypatch.setattr(preregistro, "hash_modelo_b", lambda: "otro")
    with pytest.raises(RuntimeError, match="preregistro"):
        descarga.bajar_modelos(carpeta)
