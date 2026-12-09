"""Pruebas de la armonización del DENUE (PLAN.md §5.4, `test_denue.py`).

Los datos son de juguete, pero las columnas son las reales de cada esquema (verificadas el
2026-12-08 en los zips del INEGI). La última prueba usa los archivos de `data/raw` si existen.
"""

import io
import zipfile

import pandas as pd
import pytest

from cafes import config, denue

ENC_2010 = [
    "Nombre de la unidad económica", "Razón social", "Código de la clase de actividad",
    "Nombre de la clase de actividad", "Personal ocupado (estrato)",
    "Calle, avenida, andador, carretera, manzana u otro", "Número exterior o km",
    "Edificio, piso o nivel", "Número o letra interior",
    "Colonia, fraccionamiento, unidad habitacional o barrio",
    "Corredor industrial, centro comercial o mercado público", "Número de local", "Código postal",
    "Entidad federativa", "Municipio", "Localidad", "Área geoestadística básica", "Manzana",
    "Número de teléfono", "Correo electrónico", "Sitio en Internet", "Tipo de unidad económica",
    "Latitud", "Longitud",
]  # fmt: skip
ENC_2015 = [
    "ID", "Nombre de la Unidad Económica", "Razón social", "Código de la clase de actividad SCIAN",
    "Nombre de clase de la actividad", "Descripcion estrato personal ocupado", "Tipo de vialidad",
    "Nombre de la vialidad", "Código Postal", "Clave entidad", "Entidad federativa",
    "Clave municipio", "Municipio", "Clave localidad", "Localidad", "Área geoestadística básica ",
    "Manzana", "Número de teléfono", "Correo electrónico", "Sitio en Internet",
    "Tipo de establecimiento", "Latitud", "Longitud", "Fecha de incorporación al DENUE",
]  # fmt: skip
ENC_CORTO = [
    "id", "clee", "nom_estab", "raz_social", "codigo_act", "nombre_act", "per_ocu", "tipo_vial",
    "nom_vial", "cod_postal", "cve_ent", "entidad", "cve_mun", "municipio", "cve_loc",
    "localidad", "ageb", "manzana", "telefono", "correoelec", "www", "tipoUniEco", "latitud",
    "longitud", "fecha_alta",
]  # fmt: skip
ENC_MAYUS = [
    "ID", "CLEE", "NOM_ESTAB", "RAZ_SOCIAL", "CODIGO_ACT", "NOMBRE_ACT", "PER_OCU", "TIPO_VIAL",
    "NOM_VIAL", "COD_POSTAL", "CVEGEO", "CVE_ENT", "ENTIDAD", "CVE_MUN", "MUNICIPIO", "CVE_LOC",
    "LOCALIDAD", "CVE_AGEB", "CVE_MZA", "TELEFONO", "CORREOELEC", "WWW", "TIPOUNIECO", "LATITUD",
    "LONGITUD", "FECHA_ALTA",
]  # fmt: skip


def _df(encabezados, filas):
    """Arma un DataFrame de texto con las columnas dadas; lo que no se indica queda vacío."""
    return pd.DataFrame([{c: f.get(c, "") for c in encabezados} for f in filas], dtype=str)


@pytest.fixture
def ediciones():
    """Una cafetería de juguete en cada uno de los cuatro esquemas."""
    return {
        "2010": _df(ENC_2010, [{
            "Nombre de la unidad económica": "CAFE A", "Razón social": "CAFE A SA DE CV",
            "Código de la clase de actividad": "722219", "Personal ocupado (estrato)": "0 A 5 PERSONAS",
            "Municipio": "ÁLVARO OBREGÓN", "Área geoestadística básica": "0699",
            "Número de teléfono": "5555555555", "Tipo de unidad económica": "FIJO",
            "Latitud": "19.36", "Longitud": "-99.19",
        }]),
        "2015": _df(ENC_2015, [{
            "ID": "0715860", "Nombre de la Unidad Económica": "CAFE B",
            "Código de la clase de actividad SCIAN": "722515",
            "Descripcion estrato personal ocupado": "251 y más personas", "Clave municipio": "007",
            "Área geoestadística básica ": "2475", "Correo electrónico": "x@ejemplo.mx",
            "Tipo de establecimiento": "Semifijo", "Latitud": "19.35", "Longitud": "-99.09",
            "Fecha de incorporación al DENUE": "JULIO 2010",
        }]),
        "2020_11": _df(ENC_CORTO, [{
            "id": "8441800", "nom_estab": "CAFE C", "codigo_act": "722515",
            "per_ocu": "6 a 10 personas", "cve_mun": "6", "ageb": "717", "www": "www.ejemplo.mx",
            "tipoUniEco": "Fijo", "latitud": "19.39", "longitud": "-99.11", "fecha_alta": "2017 03",
        }]),
        "2026_11": _df(ENC_MAYUS, [{
            "ID": "12299604", "CLEE": "09017112519000021000000000U5", "NOM_ESTAB": "CAFE D",
            "CODIGO_ACT": "722515", "PER_OCU": "11 a 30 personas", "CVE_MUN": "017",
            "CVE_AGEB": "1204", "TIPOUNIECO": "Fijo", "LATITUD": "19.43", "LONGITUD": "-99.10",
            "FECHA_ALTA": "2026-11",
        }]),
    }  # fmt: skip


def test_detecta_los_cuatro_esquemas(ediciones):
    esperado = {"2010": "2010", "2015": "2015", "2020_11": "corto", "2026_11": "mayusculas"}
    for ed, df in ediciones.items():
        assert denue.detectar_esquema(list(df.columns)) == esperado[ed]


def test_los_cuatro_esquemas_dan_mismas_columnas_y_tipos(ediciones):
    salidas = [denue.armonizar(df, ed) for ed, df in ediciones.items()]
    referencia = salidas[0].dtypes
    for s in salidas[1:]:
        assert list(s.columns) == list(salidas[0].columns)
        pd.testing.assert_series_equal(s.dtypes, referencia)


def test_sin_pii_no_hay_datos_personales(ediciones):
    for ed, df in ediciones.items():
        out = denue.armonizar(df, ed, con_pii=False)
        assert not set(denue.COLUMNAS_PII) & set(out.columns)
        out_pii = denue.armonizar(df, ed, con_pii=True)
        assert set(denue.COLUMNAS_PII) <= set(out_pii.columns)


def test_indicadores_de_contacto_se_conservan_sin_pii(ediciones):
    out = {ed: denue.armonizar(df, ed).iloc[0] for ed, df in ediciones.items()}
    assert out["2010"]["tiene_tel"] and not out["2010"]["tiene_correo"]
    assert out["2015"]["tiene_correo"] and not out["2015"]["tiene_tel"]
    assert out["2020_11"]["tiene_web"]


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("JULIO 2010", "2010-07"),
        ("DICIEMBRE 2014", "2014-12"),
        ("2010-07", "2010-07"),
        ("2017 03", "2017-03"),
        ("06/10/2023", "2023-10"),
    ],
)
def test_fecha_alta(texto, esperado):
    out = denue.parsear_fecha_alta(pd.Series([texto]))
    assert out.iloc[0] == pd.Period(esperado, freq="M")


def test_fecha_alta_no_reconocida_queda_vacia():
    out = denue.parsear_fecha_alta(pd.Series(["", "SIN FECHA", "2010-13"]))
    assert out.isna().all()


def test_claves_y_estratos(ediciones):
    out = {ed: denue.armonizar(df, ed).iloc[0] for ed, df in ediciones.items()}
    assert out["2010"]["cve_mun"] == "010"  # por nombre, con acentos
    assert out["2020_11"]["cve_mun"] == "006"  # sin ceros a la izquierda en el original
    assert out["2020_11"]["ageb"] == "0717"
    assert out["2015"]["id"] == "715860"  # sin ceros a la izquierda
    assert pd.isna(out["2010"]["id"])
    assert out["2010"]["per_ocu"] == "0 a 5 personas" and out["2010"]["per_ocu_medio"] == 3.0
    assert out["2015"]["per_ocu"] == "251 y más personas" and out["2015"]["per_ocu_medio"] == 300.0
    assert out["2010"]["tipo_unidad"] == "Fijo"
    assert out["2026_11"]["clee"] == "09017112519000021000000000U5"


def test_estrato_no_especificado_es_nan():
    out = denue.normalizar_estrato(pd.Series(["NO ESPECIFICADO", "6 A 10 PERSONAS"]))
    assert pd.isna(out.iloc[0]) and out.iloc[1] == "6 a 10 personas"
    assert out.cat.ordered


def test_leer_csv_zip_ignora_el_diccionario(tmp_path):
    ruta = tmp_path / "denue.zip"
    with zipfile.ZipFile(ruta, "w") as zf:
        zf.writestr(
            "diccionario_de_datos/denue_diccionario_de_datos.csv",
            "DICCIONARIO DE DATOS DENUE (25/11/2026),,\n",
        )
        texto = io.StringIO()
        _df(ENC_CORTO, [{"id": "1", "nom_estab": "CAFÉ"}]).to_csv(texto, index=False)
        zf.writestr("conjunto_de_datos/denue_inegi_09_.csv", texto.getvalue().encode("latin-1"))
    df = denue.leer_csv_zip(ruta, "latin-1")
    assert df.loc[0, "nom_estab"] == "CAFÉ"


@pytest.mark.datos
@pytest.mark.skipif(not (config.RAW / "denue" / "2020_11").exists(), reason="sin data/raw")
def test_edicion_real_2020_11():
    df = denue.leer_edicion("2020_11")
    assert len(df) == 474_328  # PLAN.md §4.1
    assert df["fecha_alta"].isna().sum() == 0
    assert df["cve_mun"].str.len().eq(3).all()
    assert (df["codigo_act"] == "722515").sum() == 9_226
