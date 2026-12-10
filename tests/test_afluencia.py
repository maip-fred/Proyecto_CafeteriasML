"""Pruebas de la afluencia del Metro [Nv2] (PLAN.md §10.2): las tablas del STC solo se usan si cuadran."""

import pandas as pd
import pytest

from cafes import afluencia

EQ = {"tecnologico": "ecatepec"}


def _pagina(bloques: list[dict[str, dict[str, int]]], gran: list[int] | None = None) -> str:
    """Una página como la del STC: un bloque por periodo, con dos líneas en grupos de 3 columnas."""
    html = []
    for k, bloque in enumerate(bloques):
        lineas = list(bloque)
        filas = [
            "<tr>" + "".join(f'<td colspan="2">LÍNEA {li}</td><td></td>' for li in lineas) + "</tr>"
        ]
        n = max(len(v) for v in bloque.values())
        for i in range(n):
            celdas = []
            for li in lineas:
                est = list(bloque[li].items())
                nombre, valor = est[i] if i < len(est) else ("", "")
                celdas.append(
                    f"<td>{nombre}</td><td>{'' if valor == '' else f'{valor:,}'}</td><td></td>"
                )
            filas.append("<tr>" + "".join(celdas) + "</tr>")
        filas.append(
            "<tr>"
            + "".join(
                f"<td>TOTAL</td><td>{sum(bloque[li].values()):,}</td><td></td>" for li in lineas
            )
            + "</tr>"
        )
        total = sum(sum(v.values()) for v in bloque.values()) if gran is None else gran[k]
        filas.append(f"<tr><td></td><td></td><td></td><td>GRAN TOTAL</td><td>{total:,}</td></tr>")
        html.append("<table>" + "".join(filas) + "</table>")
    return "<html><body>" + "".join(html) + "</body></html>"


def _trimestre(f: float) -> dict[str, dict[str, int]]:
    return {
        "1": {"Pantitlán": int(100 * f), "Zaragoza": int(50 * f)},
        "B": {"Tecnológico": int(30 * f)},
    }


def test_cuatro_trimestres_se_suman_y_los_nombres_se_llevan_a_la_capa(tmp_path):
    ruta = tmp_path / "p.html"
    ruta.write_text(
        _pagina([_trimestre(1), _trimestre(2), _trimestre(3), _trimestre(4)]), encoding="utf-8"
    )
    t = afluencia.anual_stc(ruta, 2019, EQ).set_index(["linea", "estacion"])
    assert t.loc[("1", "pantitlan"), "afluencia_anual"] == 1000
    assert t.loc[("B", "ecatepec"), "afluencia_anual"] == 300  # Tecnológico → Ecatepec
    assert (t["dias"] == 365).all()


def test_el_bloque_anual_debe_ser_la_suma_de_los_trimestres(tmp_path):
    ruta = tmp_path / "p.html"
    trimestres = [_trimestre(1)] * 4
    anual = _trimestre(4)
    ruta.write_text(_pagina([anual, *trimestres]), encoding="utf-8")
    t = afluencia.anual_stc(ruta, 2014, EQ).set_index(["linea", "estacion"])
    assert t.loc[("1", "zaragoza"), "afluencia_anual"] == 200
    malo = dict(anual, **{"1": {"Pantitlán": 500, "Zaragoza": 100}})  # mismos totales, otro reparto
    ruta.write_text(_pagina([malo, *trimestres]), encoding="utf-8")
    with pytest.raises(ValueError, match="suma de los trimestres"):
        afluencia.anual_stc(ruta, 2014, EQ)


def test_una_tabla_que_no_cuadra_con_su_gran_total_se_rechaza(tmp_path):
    ruta = tmp_path / "p.html"
    ruta.write_text(_pagina([_trimestre(1)] * 4, gran=[180, 180, 180, 181]), encoding="utf-8")
    with pytest.raises(ValueError, match="no cuadran"):
        afluencia.leer_stc(ruta)


def test_una_estacion_que_falta_en_un_trimestre_es_error(tmp_path):
    ruta = tmp_path / "p.html"
    corto = {"1": {"Pantitlán": 100}, "B": {"Tecnológico": 30}}
    ruta.write_text(_pagina([_trimestre(1), _trimestre(1), _trimestre(1), corto]), encoding="utf-8")
    with pytest.raises(ValueError, match="cuatro trimestres"):
        afluencia.anual_stc(ruta, 2019, EQ)


def test_reparar_y_normalizar():
    assert afluencia.reparar("AragÃ³n") == "Aragón"
    assert afluencia.reparar("Aragón") == "Aragón"
    assert afluencia.normalizar("Garibaldi/Lagunilla") == "garibaldi lagunilla"
    assert afluencia.canonico("Tecnológico", EQ) == "ecatepec"


def test_el_archivo_diario_y_el_cero_como_faltante(tmp_path):
    fechas = pd.date_range("2024-01-01", "2024-12-31").strftime("%Y-%m-%d")
    filas = []
    for f in fechas:
        filas += [(f, 2024, "LÃ\xadnea 1", "PantitlÃ¡n", 10), (f, 2024, "Linea 1", "Sevilla", 0)]
    csv = tmp_path / "diario.csv"
    pd.DataFrame(filas, columns=["fecha", "anio", "linea", "estacion", "afluencia"]).to_csv(
        csv, index=False
    )
    t = afluencia.anual_ckan(csv, 2024, {})
    assert set(t["estacion"]) == {"pantitlan", "sevilla"} and set(t["linea"]) == {"1"}
    assert (t["dias"] == 366).all()
    tabla = tmp_path / "anual.csv"
    t.to_csv(tabla, index=False)
    s = afluencia.por_estacion(2024, tabla)
    assert s["pantitlan"] == pytest.approx(10.0)
    assert pd.isna(s["sevilla"])  # cerrada todo el año: no es "cero demanda"
    with pytest.raises(ValueError, match="días"):
        afluencia.anual_ckan(csv, 2023, {})
