import numpy as np
import pandas as pd

from cafes import auditoria


def _etiquetas(n_por_estrato):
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


def test_cifrado_depende_de_la_sal():
    ids = pd.Series(["123", "456"])
    assert (auditoria.cifrar_id(ids, "a") != auditoria.cifrar_id(ids, "b")).all()
    assert auditoria.cifrar_id(ids, "a").str.len().eq(16).all()
