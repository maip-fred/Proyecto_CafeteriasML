"""Pruebas de la Fase 6 (PLAN.md §13): calificación, dominio, razones, mapa, ficha y PSI."""

import h3
import numpy as np
import pandas as pd
import pytest
from test_modelos import RAPIDO, datos_de_juguete

from cafes import config, ficha, finanzas, mapa, matriz, modelado, modelos, monitoreo, preregistro

S = finanzas.PRELIMINARES_CE2019


@pytest.fixture(scope="module", params=["M1", "M3", "M4a"])
def final(request):
    d = datos_de_juguete(400)
    s = modelos.seleccionar(d, RAPIDO, modelos=(request.param,), comparar_con=())
    return d, s.final


def test_calificar_decide_con_t_estrella(final):
    d, f = final
    c = mapa.calificar(f, d.X, S)
    assert ((c["p"] >= finanzas.umbral(S)) == c["abrir"]).all()
    assert np.allclose(c["ve"], finanzas.ve(c["p"], S))


def test_las_razones_de_la_variable_con_senal(final):
    d, f = final
    contrib, escala = mapa.contribuciones(f, d.X, d.X, d.vars_modelo)
    assert list(contrib.columns) == sorted(d.vars_modelo) and escala in ("log-odds", "probabilidad")
    # dist_metro es la única con señal: debe ser la que más mueve el puntaje en promedio
    assert contrib.abs().mean().idxmax() == "dist_metro"
    r = mapa.razones(contrib, {"dist_metro": "Distancia al Metro"})
    assert r.str.contains("Distancia al Metro").mean() > 0.5
    # en la logística, el valor medio del fondo tiene contribución cero
    if escala == "log-odds" and f.clave == "M1":
        assert np.allclose(contrib.mean(), 0, atol=1e-8)


def test_dominio_marca_lejos_y_fuera_de_rango():
    ref = pd.DataFrame({"lat": [19.40, 19.41], "lon": [-99.15, -99.15]})
    X_ref = pd.DataFrame({"a": np.arange(100.0), "cat": ["x"] * 100}).iloc[:2]
    X_ref = pd.DataFrame({"a": [0.0, 100.0], "cat": ["x", "x"]})
    pts = pd.DataFrame(
        {"lat": [19.405, 19.405, 19.60, 19.405], "lon": [-99.15, -99.15, -99.15, -99.15]}
    )
    X = pd.DataFrame({"a": [50.0, 500.0, 50.0, 50.0], "cat": ["x", "x", "x", "y"]})
    dom = mapa.dominio(pts, X, ref, X_ref, ["a", "cat"])
    assert dom["fuera_soporte"].tolist() == [False, True, True, True]
    assert dom["sin_cafes_cerca"].tolist() == [False, False, True, False]
    assert dom.loc[1, "variables_fuera"] == "a" and dom.loc[3, "variables_fuera"] == "cat"


def test_mapa_html_deterministico_y_con_avisos(final, tmp_path):
    d, f = final
    centro = h3.latlng_to_cell(19.43, -99.13, 9)
    ids = sorted(h3.grid_disk(centro, 3))
    n = len(ids)
    celdas = pd.DataFrame(
        {
            "h3": ids,
            "p": np.linspace(0.3, 0.7, n),
            "ve": finanzas.ve(np.linspace(0.3, 0.7, n), S),
            "abrir": np.linspace(0.3, 0.7, n) >= finanzas.umbral(S),
            "razones": "dist_metro (sube); pob_500 (baja)",
            "alcaldia_nombre": "Cuauhtémoc",
            "fuera_soporte": [i % 7 == 0 for i in range(n)],
        }
    )
    est = pd.DataFrame(
        {"lat": [19.43], "lon": [-99.13], "sistema": ["Metro"], "nombre": ["Zócalo"]}
    )
    a, b = tmp_path / "a.html", tmp_path / "b.html"
    mapa.mapa_html(celdas, est, a, finanzas.umbral(S))
    mapa.mapa_html(celdas, est, b, finanzas.umbral(S))
    assert a.read_bytes() == b.read_bytes()
    texto = a.read_text(encoding="utf-8")
    for aviso in mapa.AVISOS:
        assert aviso in texto
    assert "OpenStreetMap" in texto and "Sin calificación: el modelo no vio zonas así" in texto
    # las razones van una por renglón y en un cuadro que no se sale de la pantalla
    assert r"dist_metro (sube)\u003cbr\u003epob_500 (baja)" in texto  # así escribe folium el <br>
    assert "white-space: normal" in texto
    assert "ficha_tecnica.html" in texto and config.REPOSITORIO in texto
    assert "Tipo de zona" not in texto
    assert "linear-gradient" in texto and "Sin calificación" in texto  # la leyenda
    assert "archivo-local" in texto  # sin los avisos de bloqueo de OpenStreetMap
    c = tmp_path / "c.html"  # [Nv2] con el tipo de zona del notebook 07
    mapa.mapa_html(celdas.assign(nombre_zona="Corredor de oficinas"), est, c, finanzas.umbral(S))
    texto_z = c.read_text(encoding="utf-8")
    assert "Tipo de zona" in texto_z and "Corredor de oficinas" in texto_z


def test_ficha_tabla_con_zona_y_perfil_de_la_linea_de_comando():
    f = {
        "p": 0.6,
        "p_rango_90": (0.5, 0.7),
        "ve": 1000.0,
        "t_estrella": 0.53,
        "decision": "conviene abrir",
        "razones": "dist_metro (sube)",
        "fuera_soporte": False,
        "motivo_fuera": "",
    }
    assert "Tipo de zona" not in ficha.como_tabla(f).index
    assert ficha.como_tabla({**f, "zona": "Barrio universitario"}).loc["Tipo de zona", "valor"] == (
        "Barrio universitario"
    )
    a = ficha.argumentos(["--lat", "19.4", "--lon", "-99.1", "--web", "1", "--estrato", "2"])
    assert ficha.perfil_de_argumentos(a) == {"estrato": 2.0, "tiene_web": 1}
    assert ficha.perfil_de_argumentos(ficha.argumentos(["--lat", "19.4", "--lon", "-99.1"])) == {}
    with pytest.raises(SystemExit):
        ficha.argumentos(["--lat", "19.4", "--lon", "-99.1", "--subtipo", "taqueria"])
    base = finanzas.Supuestos(pi=200_000, inversion=500_000)
    propios = ficha.supuestos_de_argumentos(
        ficha.argumentos(["--lat", "19.4", "--lon", "-99.1", "--inversion", "250000"]), base
    )
    assert propios.inversion == 250_000 and propios.pi == 200_000
    assert finanzas.umbral(propios) < finanzas.umbral(base)  # invertir menos baja el umbral
    with pytest.raises(SystemExit):
        ficha.supuestos_de_argumentos(
            ficha.argumentos(["--lat", "19.4", "--lon", "-99.1", "--utilidad", "-1"]), base
        )


def test_remuestreos_dan_un_rango_por_celda(final):
    d, f = final
    est = modelado.estimador_fijo(f)
    r = ficha.remuestreos(f, est, d.X, d.y, d.bloque, d.X.iloc[:20], n=5)
    assert r.shape == (20, 5) and r.notna().all().all()
    assert (r.max(axis=1) - r.min(axis=1) > 0).any()


def test_psi_cero_sin_cambio_y_grande_con_cambio():
    rng = np.random.default_rng(0)
    a = rng.normal(size=5000)
    assert monitoreo.psi(a, a) == pytest.approx(0, abs=1e-9)
    assert monitoreo.psi(a, rng.normal(size=5000)) < monitoreo.ALERTA
    assert monitoreo.psi(a, rng.normal(1, 1, size=5000)) >= monitoreo.ACCION
    assert monitoreo.psi_categorica(
        ["x"] * 50 + ["y"] * 50, ["x"] * 50 + ["y"] * 50
    ) == pytest.approx(0)
    assert monitoreo.nivel(0.3) == "acción" and monitoreo.nivel(0.12) == "alerta"
    t = monitoreo.tabla_psi(
        pd.DataFrame({"a": a, "c": "x"}), pd.DataFrame({"a": a + 1, "c": "x"}), ["a", "c"]
    )
    assert t["variable"].tolist() == ["a", "c"]


def test_psi_cuenta_los_vacios_como_un_bin():
    ref = pd.Series([1.0, 2, 3, 4, np.nan] * 100)
    assert monitoreo.psi(ref, ref) == pytest.approx(0, abs=1e-9)
    assert monitoreo.psi(ref, pd.Series([1.0, 2, 3, 4, 5] * 100)) > monitoreo.ALERTA


def test_sin_contribuciones_no_inventa_razones():
    c = pd.DataFrame({"a": [0.0, 0.2], "b": [0.0, -0.5]})
    r = mapa.razones(c)
    assert r.iloc[0].startswith("ninguna") and r.iloc[1] == "b (baja); a (sube)"


def test_sensibilidad_igual_e_invertida():
    p = np.linspace(0.1, 0.9, 100)
    base = pd.DataFrame({"p": p, "abrir": p >= 0.5})
    soporte = np.arange(100) < 40  # ninguna de estas pasa de 0.5
    igual = mapa.sensibilidad(base, base, soporte).set_index("celdas")
    assert igual.loc["todas", "n"] == 100 and igual.loc["con soporte", "n"] == 40
    assert igual["spearman"].round(9).eq(1).all() and igual["top10_en_comun"].eq(1).all()
    assert igual["cambia_decision"].eq(0).all() and igual["dif_abs_p95"].eq(0).all()
    otra = pd.DataFrame({"p": p[::-1], "abrir": p[::-1] >= 0.5})
    inv = mapa.sensibilidad(base, otra, soporte).set_index("celdas")
    assert inv.loc["todas", "spearman"] == pytest.approx(-1)
    assert inv.loc["todas", "top10_en_comun"] == 0 and inv.loc["todas", "cambia_decision"] == 1
    with pytest.raises(ValueError):
        mapa.sensibilidad(base, otra.iloc[:5], soporte)


def test_las_razones_se_entienden_sin_conocer_el_proyecto():
    nombres = ficha.nombres_razones()
    for v in preregistro.variables_congeladas():  # todas las del modelo tienen nombre claro
        assert v in ficha.NOMBRES_CLAROS, v
        assert not any(j in nombres[v] for j in ("anillo", "familia", "log(", "t0", "722515")), v
    c = pd.DataFrame({"educ_a2": [0.2], "dist_mb": [-0.1]})
    r = mapa.razones(c, nombres, direccion=ficha.DIRECCION).iloc[0]
    assert r == (
        "Escuelas a entre 250 y 500 m (a favor); "
        "Qué tan lejos está la estación de Metrobús más cercana (en contra)"
    )


def test_la_ficha_cabe_en_la_terminal_y_dice_una_razon_por_renglon():
    f = {
        "p": 0.54,
        "p_rango_90": (0.47, 0.62),
        "ve": -10431.0,
        "t_estrella": 0.528,
        "decision": "no conviene abrir",
        "razones": "Qué tan lejos está la cafetería independiente más cercana (en contra); Hoteles (a favor)",
        "zona": "Corredor de oficinas",
        "fuera_soporte": False,
        "motivo_fuera": "",
    }
    texto = ficha.como_texto(f)
    assert max(map(len, texto.splitlines())) <= 88
    assert "−$10,431" in texto and "\n" + " " * 10 in texto
    assert any(r.strip().startswith("Hoteles") for r in texto.splitlines())


def test_el_contexto_guardado_no_lleva_nombres_ni_razon_social(tmp_path, monkeypatch):
    import joblib

    u = pd.DataFrame({"id": ["1"], "nom_estab": ["x"], "raz_social": ["y"], "rs_norm": ["y"]})
    ctx = matriz.Contexto(u, u.copy(), 4.5, pd.Series([1]), 100.0, None, pd.DataFrame())
    monkeypatch.setattr(matriz, "contexto_despliegue", lambda: ctx)
    ficha.contexto_guardado(tmp_path)
    (ruta,) = tmp_path.glob("*.joblib")
    guardado = joblib.load(ruta)
    assert list(guardado.t0.columns) == ["id"] and list(guardado.anterior.columns) == ["id"]
