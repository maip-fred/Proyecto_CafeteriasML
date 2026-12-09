"""Pruebas de la decisión del Gate 0 (PLAN.md §7.4 y §7.5), con auditorías de juguete.

En cada prueba se sabe de antemano qué debe salir: desacuerdos, resoluciones, regla de "posible
reemplazo" (incluido el empate), etiqueta principal (incluido el empate de F1) y condición 1.
"""

import numpy as np
import pandas as pd
import pytest

from cafes import auditoria

ESTRATOS = {"E1": 60, "E2a": 20, "E2b": 20, "E3": 20, "E4": 80}


def _casos(verdad_e2a="otro_negocio_en_el_local"):
    """200 casos: E2a son posibles reemplazos (rs = 1, rc = 0); el resto, etiquetas sin ruido."""
    filas, k = [], 0
    for e, n in ESTRATOS.items():
        for _ in range(n):
            k += 1
            vive = e in ("E1", "E3")
            filas.append(
                {
                    "id_cifrado": f"{k:016d}",
                    "estrato": e,
                    "y_id": int(vive or e == "E2a"),
                    "y_enlace_rs": int(vive or e == "E2a"),
                    "y_enlace_rc": int(vive),
                    "y_sitio": int(vive),
                    "estado_real": "opera_mismo_negocio" if vive else "cerro_local_vacio",
                    "cafeteria_en_sitio_final": "si" if vive else "no",
                }
            )
    c = pd.DataFrame(filas)
    c.loc[c["estrato"] == "E2a", "estado_real"] = verdad_e2a
    return c


def _respuestas(casos, dobles=40, cambiar=()):
    """Respuestas: revisión 1 = la verdad; revisión 2 igual, salvo los `id` en `cambiar`."""
    r1 = casos[["id_cifrado", "estado_real", "cafeteria_en_sitio_final"]].assign(revision=1)
    # Los dobles se reparten entre estratos, como en la muestra real.
    r2 = r1.iloc[:: len(r1) // dobles].assign(revision=2)
    r2.loc[r2["id_cifrado"].isin(cambiar), "estado_real"] = "no_verificable"
    return pd.concat([r1, r2], ignore_index=True)


def test_desacuerdo_es_en_sobrevivio_o_cerro():
    c = _casos()
    r = _respuestas(c, cambiar=[c["id_cifrado"].iloc[0]])
    # Mismo veredicto con otra categoría no es desacuerdo.
    r.loc[(r["revision"] == 2) & (r["id_cifrado"] == c["id_cifrado"].iloc[5]), "estado_real"] = (
        "cambio_nombre_mismo_negocio"
    )
    assert list(auditoria.desacuerdos(r)) == [c["id_cifrado"].iloc[0]]


def test_sin_resolucion_no_hay_decision_y_con_ella_se_usa():
    c = _casos()
    uno = c["id_cifrado"].iloc[0]
    r = _respuestas(c, cambiar=[uno])
    with pytest.raises(ValueError):
        auditoria.casos_resueltos(r)
    res = pd.DataFrame({"id_cifrado": [uno], "revision": [3], "estado_real": ["se_mudo"]})
    out = auditoria.casos_resueltos(r, res)
    assert out.set_index("id_cifrado").loc[uno, "estado_real"] == "se_mudo"
    assert len(out) == 200


def test_regla_de_reemplazo_sigue_a_la_mitad_que_decide():
    assert auditoria.regla_reemplazo(_casos("otro_negocio_en_el_local"))["regla"] == "cierre"
    r = auditoria.regla_reemplazo(_casos("opera_mismo_negocio"))
    assert r["regla"] == "supervivencia" and r["variante"] == "y_enlace_rs"
    assert r["acierto_medir"] == 1.0 and r["n_decidir"] + r["n_medir"] == 20


def test_regla_en_empate_es_cierre():
    c = _casos("otro_negocio_en_el_local").sort_values("id_cifrado").reset_index(drop=True)
    mitad = auditoria.mitades(c)
    dec = c.index[(c["estrato"] == "E2a") & (mitad == "decidir")]
    c.loc[dec[: len(dec) // 2], "estado_real"] = "opera_mismo_negocio"
    assert len(dec) % 2 == 0
    r = auditoria.regla_reemplazo(c)
    assert r["sobrevivio_decidir"] == 0.5 and r["regla"] == auditoria.REGLA_EN_EMPATE == "cierre"


def _met(f1):
    return pd.DataFrame(
        [{"etiqueta": e, "metrica": "f1_cerro", "estimacion": v} for e, v in f1.items()]
    )


def test_etiqueta_principal_y_su_empate():
    assert (
        auditoria.elegir_etiqueta(_met({"y_id": 0.80, "y_enlace": 0.81, "y_sitio": 0.7})) == "y_id"
    )
    assert (
        auditoria.elegir_etiqueta(_met({"y_id": 0.80, "y_enlace": 0.83, "y_sitio": 0.7}))
        == "y_enlace"
    )
    assert (
        auditoria.elegir_etiqueta(_met({"y_id": 0.5, "y_enlace": 0.6, "y_sitio": 0.9})) == "y_sitio"
    )


def test_decision_completa_con_una_auditoria_sin_errores():
    c = _casos("otro_negocio_en_el_local")
    etiquetas = c[["id_cifrado", "estrato", "y_id", "y_enlace_rs", "y_enlace_rc", "y_sitio"]]
    poblacion = pd.Series({"E1": 1199, "E2a": 248, "E2b": 152, "E3": 83, "E4": 1663})
    d = auditoria.decidir_gate0(_respuestas(c), etiquetas, poblacion, n_boot=50)
    assert d["regla"]["regla"] == "cierre"
    assert d["etiqueta"] == "y_enlace"  # y_id falla en E2a; y_enlace (rc) acierta todo
    assert d["cumple"] and np.allclose(d["condicion_1"]["estimacion"], 1.0)
    assert d["kappa"]["kappa_binario"] == 1.0
    assert d["y_sitio"]["coincide"] == 1.0
