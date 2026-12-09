"""Pruebas de nombres y cadenas (PLAN.md §5.4, `test_nombres.py`).

La normalización quita acentos, puntuación y sufijos societarios; los nombres genéricos no cuentan
como cadena; la revisión manual manda sobre las reglas automáticas.
"""

import pandas as pd

from cafes import nombres


def test_normalizar_quita_acentos_puntuacion_y_sufijos():
    assert nombres.normalizar("  Café   La Ñora!! ") == "cafe la nora"
    assert nombres.normalizar("CAFÉ S.A. DE C.V.", quitar_sufijos=True) == "cafe"
    assert (
        nombres.normalizar("Grupo Fénix, S. de R.L. de C.V.", quitar_sufijos=True) == "grupo fenix"
    )
    assert nombres.normalizar(None) == "" and nombres.normalizar(pd.NA) == ""


def test_persona_moral():
    assert nombres.es_persona_moral("CAFES DEL SUR SA DE CV")
    assert nombres.es_persona_moral("Comercializadora X, S.A.P.I. de C.V.")
    assert not nombres.es_persona_moral("JUAN PEREZ LOPEZ")
    assert not nombres.es_persona_moral(None)


def test_los_genericos_no_cuentan_como_cadena():
    df = pd.DataFrame(
        {
            "nom_estab": ["Jugos y Licuados"] * 6 + ["Café Marca"] * 5 + ["Café Único"],
            "raz_social": [None] * 12,
        }
    )
    out = nombres.marcar_cadenas(df, nombres.GENERICOS_BASE)
    assert not out["es_cadena"].iloc[:6].any()
    assert out["es_cadena"].iloc[6:11].all() and set(out["motivo_cadena"].iloc[6:11]) == {"marca"}
    assert not out["es_cadena"].iloc[11]


def test_cadena_por_razon_social_y_por_lista():
    df = pd.DataFrame(
        {
            "nom_estab": [f"Sucursal {i}" for i in range(5)] + ["STARBUCKS COFFEE"],
            "raz_social": ["OPERADORA CAFE SA DE CV"] * 5 + [None],
        }
    )
    out = nombres.marcar_cadenas(df, nombres.GENERICOS_BASE)
    assert out["es_cadena"].all()
    assert list(out["motivo_cadena"]) == ["razon_social"] * 5 + ["lista"]


def test_revision_manual_manda():
    df = pd.DataFrame({"nom_estab": ["La Michoacana"] * 6, "raz_social": [None] * 6})
    rev = pd.DataFrame({"marca_normalizada": ["la michoacana"], "es_cadena": ["no"]})
    out = nombres.marcar_cadenas(df, nombres.GENERICOS_BASE, revisadas=rev)
    assert not out["es_cadena"].any() and set(out["motivo_cadena"]) == {"revision_manual"}


def test_subtipo():
    assert nombres.subtipo("cafe la luna") == "cafe"
    assert nombres.subtipo("paleteria la michoacana") == "neveria_paleteria"
    assert nombres.subtipo("jugos dona mary") == "jugos_licuados"
    assert nombres.subtipo("la esquina") == "otro"


def test_nombres_hechos_solo_de_palabras_del_giro_son_genericos():
    g = nombres.GENERICOS_BASE
    for n in [
        "puesto de jugos y licuados sin nombre",
        "cooperativa escolar",
        "venta de desayunos",
        "jugueria",
    ]:
        assert nombres.es_generico(n, g), n
    for n in ["jugos y licuados mary", "paleteria la michoacana", "cielito querido cafe"]:
        assert not nombres.es_generico(n, g), n
