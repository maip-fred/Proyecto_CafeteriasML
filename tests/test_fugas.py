"""Pruebas de la auditoría de fugas y de la matriz X completa (PLAN.md §10.3 y §10.5).

Usan el barrio de juguete de `test_variables`, las dos AGEB de `test_censo` y las estaciones de
`test_movilidad`: los tres están centrados en el mismo punto.
"""

import numpy as np
import pandas as pd
import pytest
import test_censo
import test_movilidad
import test_variables as tv

from cafes import censo, fugas, matriz, movilidad, variables


def contexto_de_juguete() -> matriz.Contexto:
    """Un contexto completo y pequeño, con resultados conocidos (ver los tres módulos de prueba)."""
    ant = tv._anterior()
    return matriz.Contexto(
        t0=tv._t0(),
        anterior=ant,
        anios=5.75,
        y_hist=pd.Series([1, 0], index=ant.index[:2]),
        r_hist=100.0,
        ageb=test_censo._ageb(),
        estaciones=movilidad.abiertas_en_t0_a(test_movilidad._estaciones(), 2019),
    )


def test_x_solo_trae_las_columnas_del_diccionario():
    ctx = contexto_de_juguete()
    X = matriz.construir(tv._puntos(), ctx)
    assert list(X.columns) == matriz.columnas()
    assert not any(c.startswith("y_") for c in X.columns)
    with pytest.raises(ValueError, match="sobran"):
        matriz.verificar_columnas(X.assign(y_id=1))  # una etiqueta no puede colarse
    with pytest.raises(ValueError, match="orden"):
        matriz.verificar_columnas(X[X.columns[::-1]])


def test_la_matriz_es_la_suma_de_sus_partes():
    """`construir` no calcula nada nuevo: junta las tres familias, así que train y test coinciden."""
    ctx, p = contexto_de_juguete(), tv._puntos()
    partes = (
        variables.construir_variables(p, ctx.t0, ctx.anterior, ctx.anios, ctx.y_hist)
        .join(censo.interpolar(p, ctx.ageb).drop(columns="cobertura_500"))
        .join(movilidad.variables_movilidad(p, ctx.estaciones))
    )
    pd.testing.assert_frame_equal(matriz.construir(p, ctx), partes[matriz.columnas()])


def _con_marca(id_, dlat, nombre):
    e = tv._est(id_, dlat, "722515")
    e.update({"nom_estab": nombre, "raz_social": ""})
    return e


def test_universo_con_bajas():
    t0 = pd.DataFrame(
        [_con_marca(f"M{i}", 0.001 * i, "CAFE LA MARCA") for i in range(4)]
        + [_con_marca("Q", 0.01, "CAFE QUEDA")]
    )
    previa = pd.DataFrame(
        [
            _con_marca("M0", 0.0, "CAFE LA MARCA"),  # sigue en t0: no se duplica
            _con_marca("B1", 0.02, "CAFE LA MARCA"),  # salió del directorio: vuelve
            _con_marca("OTRA", 0.03, "OTRO NEGOCIO"),  # sigue en la edición con otra clase
        ]
    )
    u = fugas.universo_con_bajas(t0, previa, ids_t0=[*t0["id"], "OTRA"])
    assert sorted(u["id"]) == ["B1", "M0", "M1", "M2", "M3", "Q"]
    # Con la baja, la marca llega a 5 unidades y se vuelve a marcar como cadena.
    assert u.set_index("id").loc[["M0", "B1"], "es_cadena"].all()
    assert not u.set_index("id").loc["Q", "es_cadena"]


def test_registro_previo():
    p = tv._puntos()
    previa = pd.DataFrame(
        {"id": ["P"], "per_ocu": ["6 a 10 personas"], "tiene_tel": [False], "nom_estab": ["X"]}
    )
    r = fugas.registro_previo(p, previa, campos=("per_ocu", "tiene_tel", "nom_estab"))
    assert r.loc[0, "per_ocu"] == "6 a 10 personas" and not r.loc[0, "tiene_tel"]
    assert r.loc[0, "tiene_web"] == p.loc[0, "tiene_web"]  # lo que no se pide no cambia
    sin = fugas.registro_previo(p, previa.assign(id="OTRO"))
    pd.testing.assert_frame_equal(sin, p)  # si no estaba en la edición previa, se queda igual


def test_estaciones_alternativas():
    est = pd.DataFrame(
        {
            "sistema": ["Metrobús"] * 3,
            "linea": ["04", "04", "04"],
            "nombre": ["La Merced", "Norte", "Eje Central"],
            "regla_t0_a": ["manual: si", "año del archivo", "sin verificar"],
        }
    )
    abiertas = est.iloc[:2]
    alt = fugas.estaciones_alternativas(est, abiertas)
    assert sorted(alt["nombre"]) == ["Eje Central", "Norte"]


def test_auc_univariada_y_alarma():
    rng = np.random.default_rng(0)
    y = pd.Series(np.tile([0, 1], 50))
    X = pd.DataFrame(
        {
            "fuga": y * 10.0,  # predice perfecto: la alarma suena
            "al_reves": -y.astype(float),  # perfecto, pero al revés: también suena
            "ruido": rng.normal(size=100),
            "con_vacios": np.where(np.arange(100) < 10, np.nan, rng.normal(size=100)),
            "subtipo": "cafe",  # no numérica: no entra
        }
    )
    auc = fugas.auc_univariada(X, pd.DataFrame({"y": y}))
    assert set(auc.index) == {"fuga", "al_reves", "ruido", "con_vacios"}
    assert auc.loc["fuga", "y"] == 1 and auc.loc["al_reves", "y"] == 0
    assert fugas.alarma(auc).to_dict() == {
        "fuga": True,
        "al_reves": True,
        "ruido": False,
        "con_vacios": False,
    }


def test_comparar():
    y = pd.DataFrame({"y": np.tile([0, 1], 10)})
    base = pd.DataFrame({"id": range(20), "v": np.arange(20.0), "subtipo": ["cafe"] * 20})
    otra = base.copy()
    otra.loc[0, "v"] = 0.5  # cambia un valor sin cambiar el orden
    otra.loc[1, "subtipo"] = "jugos"
    c = fugas.comparar(base, otra, y)
    assert c.loc["v", "cambia"] == pytest.approx(0.05)
    assert c.loc["v", "spearman"] == pytest.approx(1)
    assert c.loc["v", "dauc_max"] == pytest.approx(0)
    assert c.loc["subtipo", "cambia"] == pytest.approx(0.05)
    assert np.isnan(c.loc["subtipo", "spearman"])


def test_la_tabla_cubre_el_diccionario_y_cita_pruebas_que_existen():
    dic = variables.diccionario()
    t = fugas.tabla(dic, {}, pd.DataFrame())
    assert t["variable"].tolist() == dic["variable"].tolist()
    assert set(dic["familia"]) <= set(fugas.REGLAS)
    assert set(fugas.AJUSTES) <= set(dic["variable"])
    citadas = {p for ps in t["pruebas"] for p in ps.split("; ")}
    assert citadas <= fugas.pruebas_existentes(), citadas - fugas.pruebas_existentes()
