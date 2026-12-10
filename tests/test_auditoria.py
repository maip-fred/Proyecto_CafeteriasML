"""Pruebas de la auditoría del enlace (PLAN.md §5.4, `test_auditoria.py`).

Muestra estratificada con sus cuotas, métricas ponderadas contra un ejemplo hecho a mano, cotas
con los no verificables, cifrado del `id` y protección de los archivos ya publicados.
"""

import numpy as np
import pandas as pd
import pytest

from cafes import archivos, auditoria


def _etiquetas(n_por_estrato):
    """Tabla de etiquetas de juguete con `n` cafeterías por estrato."""
    filas = []
    for e, n in n_por_estrato.items():
        filas += [
            {
                "id": f"{e}-{i}",
                "estrato": e,
                "y_id": 1,
                "y_enlace_rs": 1,
                "y_enlace_rc": 1,
                "y_sitio": 1,
            }
            for i in range(n)
        ]
    df = pd.DataFrame(filas)
    df["estrato"] = pd.Categorical(df["estrato"], categories=["E1", "E2a", "E2b", "E3", "E4"])
    return df


def test_muestra_respeta_cuotas_y_pasa_el_sobrante_a_e4():
    et = _etiquetas({"E1": 500, "E2a": 5, "E2b": 100, "E3": 8, "E4": 1000})
    m = auditoria.muestra_auditoria(et, semilla=1)
    n = m["estrato"].value_counts()
    assert n["E1"] == 60 and n["E2a"] == 5 and n["E2b"] == 35 and n["E3"] == 8
    assert n["E4"] == 80 + 12  # lo que faltó de E3
    assert len(m) == 200 and m["id"].is_unique
    assert abs(m["doble_revision"].sum() - 40) <= 2


def test_misma_semilla_misma_muestra():
    et = _etiquetas({"E1": 300, "E2a": 50, "E2b": 50, "E3": 40, "E4": 400})
    a = auditoria.muestra_auditoria(et, semilla=7)
    b = auditoria.muestra_auditoria(et, semilla=7)
    assert list(a["id"]) == list(b["id"])


def test_metricas_ponderadas_contra_un_ejemplo_a_mano():
    # Estrato A (población 100): 2 casos, ambos aciertos de "sobrevivió".
    # Estrato B (población 10): 2 casos con etiqueta "cerró"; uno cerró de verdad y otro no.
    casos = pd.DataFrame(
        {
            "estrato": ["A", "A", "B", "B"],
            "y_id": [1, 1, 0, 0],
            "estado_real": [
                "opera_mismo_negocio",
                "opera_mismo_negocio",
                "cerro_local_vacio",
                "opera_mismo_negocio",
            ],
        }
    )
    pobl = pd.Series({"A": 100, "B": 10})
    r = auditoria.metricas_auditoria(casos, "y_id", pobl, n_boot=50).set_index("metrica")[
        "estimacion"
    ]
    # pesos: A → 50 por caso; B → 5 por caso
    assert np.isclose(r["precision_cerro"], 5 / 10)
    assert np.isclose(r["recall_cerro"], 1.0)
    assert np.isclose(r["precision_sobrevivio"], 1.0)
    assert np.isclose(r["recall_sobrevivio"], 100 / 105)


def test_no_verificables_dan_cotas():
    casos = pd.DataFrame(
        {
            "estrato": ["A"] * 3,
            "y_id": [1, 1, 0],
            "estado_real": ["opera_mismo_negocio", "no_verificable", "cerro_local_vacio"],
        }
    )
    r = auditoria.metricas_auditoria(casos, "y_id", pd.Series({"A": 3}), n_boot=20).set_index(
        "metrica"
    )
    assert r.loc["precision_sobrevivio", "cota_si_nv_aciertan"] == 1.0
    assert r.loc["precision_sobrevivio", "cota_si_nv_fallan"] == 0.5


def test_sin_sal_no_se_inventa_una(tmp_path, monkeypatch):
    monkeypatch.delenv("CAFES_SAL", raising=False)
    env, pub = tmp_path / ".env", tmp_path / "no_publicada.txt"
    assert auditoria.sal(env, ruta_publicada=pub) is None
    assert not env.exists()
    nueva = auditoria.sal(env, crear=True, ruta_publicada=pub)
    assert auditoria.sal(env, ruta_publicada=pub) == nueva


def test_la_sal_publicada_se_usa_sin_env_y_debe_coincidir(tmp_path, monkeypatch):
    monkeypatch.delenv("CAFES_SAL", raising=False)
    env, pub = tmp_path / ".env", tmp_path / "auditoria_sal.txt"
    pub.write_text("# publicada al cerrar el Gate 0\nabc123\n", encoding="utf-8")
    assert auditoria.sal(env, ruta_publicada=pub) == "abc123"
    assert auditoria.sal(env, crear=True, ruta_publicada=pub) == "abc123"  # no crea otra
    assert not env.exists()
    env.write_text("CAFES_SAL=otra\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no es la publicada"):
        auditoria.sal(env, ruta_publicada=pub)


def test_un_archivo_publicado_no_se_sobrescribe(tmp_path):
    ruta = tmp_path / "auditoria_enlace.csv"
    df = pd.DataFrame({"id_cifrado": ["0a1b", "ff00"], "y_id": [1, 0]})
    assert archivos.escribir_o_verificar(df, ruta) == "escrito"
    assert archivos.escribir_o_verificar(df.copy(), ruta) == "coincide"
    with pytest.raises(ValueError):
        archivos.escribir_o_verificar(df.assign(y_id=[0, 0]), ruta)
    assert pd.read_csv(ruta)["y_id"].tolist() == [1, 0]


def test_cifrado_depende_de_la_sal():
    ids = pd.Series(["123", "456"])
    assert (auditoria.cifrar_id(ids, "a") != auditoria.cifrar_id(ids, "b")).all()
    assert auditoria.cifrar_id(ids, "a").str.len().eq(16).all()


def test_la_direccion_va_con_su_cafeteria():
    """Cada fila de la hoja lleva la dirección de su propia cafetería, aunque se reordene."""
    et = _etiquetas({"E1": 300, "E2a": 50, "E2b": 50, "E3": 40, "E4": 400})
    et["id"] = (np.arange(len(et)) + 1000).astype(str)  # texto, como en el DENUE armonizado
    et["nom_estab"] = "CAFE " + et["id"].astype(str)
    et["lat"], et["lon"] = 19.4, -99.1
    m = auditoria.muestra_auditoria(et, semilla=3)
    dirs = pd.DataFrame(
        {"id": et["id"], "direccion": "CALLE " + et["id"].astype(str), "en_plaza_o_mercado": False}
    )
    _, hoja, _ = auditoria.archivos_auditoria(m, et, "sal-de-prueba", direcciones=dirs)
    sufijo = hoja["nombre_2020"].str.removeprefix("CAFE ")
    assert (hoja["direccion_2020"].str.removeprefix("CALLE ") == sufijo).all()
    assert set(hoja["en_plaza_o_mercado"]) == {"no"}


def test_armar_direccion():
    from cafes import denue

    fila = pd.Series(
        {
            "tipo_vial": "CALLE",
            "nom_vial": "MORELOS",
            "numero_ext": "12",
            "letra_ext": "A",
            "numero_int": "0",
            "tipo_asent": "COLONIA",
            "nomb_asent": "CENTRO",
            "cod_postal": "06000",
            "municipio": "Cuauhtémoc",
            "tipocencom": "MERCADO",
            "nom_cencom": "SAN JUAN",
            "num_local": "45",
        }
    )
    assert (
        denue.armar_direccion(fila)
        == "CALLE MORELOS 12A, COLONIA CENTRO, C.P. 06000, Cuauhtémoc, en MERCADO SAN JUAN, local 45"
    )
    assert (
        denue.armar_direccion(pd.Series({"nom_vial": "REFORMA", "numero_ext": "SN"}))
        == "REFORMA s/n"
    )


def test_si_falta_una_direccion_es_error():
    et = _etiquetas({"E1": 300, "E2a": 50, "E2b": 50, "E3": 40, "E4": 400})
    et["id"] = (np.arange(len(et)) + 1000).astype(str)
    et["nom_estab"], et["lat"], et["lon"] = "CAFE", 19.4, -99.1
    m = auditoria.muestra_auditoria(et, semilla=3)
    dirs = pd.DataFrame({"id": [1000], "direccion": ["CALLE 1"], "en_plaza_o_mercado": [False]})
    with pytest.raises(ValueError):
        auditoria.archivos_auditoria(m, et, "sal-de-prueba", direcciones=dirs)
