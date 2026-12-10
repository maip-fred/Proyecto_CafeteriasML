"""Pruebas de lo que se congela en el preregistro: se escribe una vez y no se reemplaza."""

import pandas as pd
import pytest

from cafes import etiqueta, particion, preregistro

PLANTILLA = f"""# Preregistro

## 3. Etiqueta

{preregistro.PENDIENTE_ETIQUETA}

## 7. Variables

{preregistro.PENDIENTE_VARIABLES}

{preregistro.PENDIENTE_HASH_VARIABLES}

## 13. Hash

{preregistro.PENDIENTE_HASH_MODELO}
"""


@pytest.fixture
def rutas(tmp_path):
    ruta = tmp_path / "preregistro.md"
    ruta.write_text(PLANTILLA, encoding="utf-8")
    tabla = tmp_path / "seleccion_variables.csv"
    pd.DataFrame(
        {"variable": ["dist_metro", "cadena_250", "auto_500"], "entra": [True, True, False]}
    ).to_csv(tabla, index=False)
    return ruta, tabla


def test_la_etiqueta_se_escribe_una_vez_y_no_se_cambia(rutas):
    ruta, _ = rutas
    assert etiqueta.congelada(ruta) is None
    assert preregistro.escribir_etiqueta("y_enlace_rs", ruta)
    assert etiqueta.congelada(ruta) == "y_enlace_rs"
    assert not preregistro.escribir_etiqueta("y_enlace_rs", ruta)  # mismo valor: nada
    with pytest.raises(ValueError, match="otra etiqueta"):
        preregistro.escribir_etiqueta("y_id", ruta)
    with pytest.raises(ValueError, match="candidata"):
        preregistro.escribir_etiqueta("y_inventada", ruta)


def test_la_lista_de_variables_se_congela_con_el_hash_de_la_tabla(rutas):
    ruta, tabla = rutas
    assert preregistro.variables_congeladas(tabla, ruta) is None
    assert preregistro.escribir_variables(tabla, ruta)
    assert preregistro.variables_congeladas(tabla, ruta) == ["dist_metro", "cadena_250"]
    assert "**Variables del modelo (2):** `dist_metro`, `cadena_250`" in ruta.read_text(
        encoding="utf-8"
    )
    assert not preregistro.escribir_variables(tabla, ruta)
    # si alguien cambia la tabla después de congelarla, se detecta
    pd.DataFrame({"variable": ["dist_metro"], "entra": [True]}).to_csv(tabla, index=False)
    with pytest.raises(ValueError, match="cambió"):
        preregistro.variables_congeladas(tabla, ruta)
    with pytest.raises(ValueError, match="otra lista"):
        preregistro.escribir_variables(tabla, ruta)


def test_el_hash_del_modelo_abre_el_candado_solo_si_coincide(rutas, tmp_path):
    ruta, _ = rutas
    modelo = tmp_path / "modelo.joblib"
    modelo.write_bytes(b"modelo de juguete")
    assert particion.hash_registrado(ruta) is None
    assert preregistro.escribir_hash_modelo(modelo, ruta)
    assert particion.hash_registrado(ruta) == preregistro.sha256(modelo)
    modelo.write_bytes(b"otro modelo")
    with pytest.raises(ValueError, match="otro modelo"):
        preregistro.escribir_hash_modelo(modelo, ruta)


def test_el_preregistro_real_tiene_las_lineas_pendientes_una_vez():
    texto = preregistro.RUTA.read_text(encoding="utf-8")
    hay_etiqueta = etiqueta.congelada() is not None
    for linea, congelada in (
        (preregistro.PENDIENTE_ETIQUETA, hay_etiqueta),
        (preregistro.PENDIENTE_VARIABLES, preregistro.variables_congeladas() is not None),
        (preregistro.PENDIENTE_HASH_MODELO, particion.hash_registrado() is not None),
    ):
        assert texto.count(linea) == (0 if congelada else 1), linea


def test_el_hash_de_la_tabla_no_cambia_con_finales_crlf(rutas):
    ruta, tabla = rutas
    preregistro.escribir_variables(tabla, ruta)
    tabla.write_bytes(tabla.read_bytes().replace(b"\n", b"\r\n"))  # como en un clon de Windows
    assert preregistro.variables_congeladas(tabla, ruta) == ["dist_metro", "cadena_250"]


def test_el_hash_del_modelo_b_se_escribe_una_vez(tmp_path):
    ruta = tmp_path / "preregistro.md"
    ruta.write_text("## 12\n\n" + preregistro.PENDIENTE_HASH_MODELO_B + "\n", encoding="utf-8")
    m1, m2 = tmp_path / "b1.joblib", tmp_path / "b2.joblib"
    m1.write_bytes(b"uno")
    m2.write_bytes(b"dos")
    assert preregistro.hash_modelo_b(ruta) is None
    assert preregistro.escribir_hash_modelo_b(m1, ruta)
    assert not preregistro.escribir_hash_modelo_b(m1, ruta)
    assert preregistro.hash_modelo_b(ruta) == preregistro.sha256(m1)
    with pytest.raises(ValueError, match="otro modelo del backtest"):
        preregistro.escribir_hash_modelo_b(m2, ruta)


def test_reiniciar_devuelve_todo_a_pendiente(tmp_path):
    ruta = tmp_path / "preregistro.md"
    h = "a" * 64
    ruta.write_text(
        "**Etiqueta principal:** `y_id`\n\n"
        "**Variables del modelo (2):** `a`, `b`\n\n"
        f"**SHA-256 de `reports/tablas/seleccion_variables.csv`:** `{h}`\n\n"
        f"**SHA-256 de `models/modelo_b.joblib`:** `{h}`\n\n"
        f"**SHA-256 de `models/modelo_final.joblib`:** `{h}`\n",
        encoding="utf-8",
    )
    preregistro.reiniciar(ruta)
    texto = ruta.read_text(encoding="utf-8")
    for pendiente in (
        preregistro.PENDIENTE_ETIQUETA,
        preregistro.PENDIENTE_VARIABLES,
        preregistro.PENDIENTE_HASH_VARIABLES,
        preregistro.PENDIENTE_HASH_MODELO,
        preregistro.PENDIENTE_HASH_MODELO_B,
    ):
        assert pendiente in texto
    assert h not in texto and "`y_id`" not in texto
    with pytest.raises(ValueError, match="copia del ensayo"):
        preregistro.reiniciar(preregistro.RUTA)
