"""Pruebas de la hoja de auditoría en Excel (PLAN.md §7.4).

Se arma un archivo por revisión; las listas desplegables y los enlaces existen; las respuestas se
leen y se combinan sin borrar nunca una respuesta ya capturada.
"""

import pandas as pd
import pytest
from openpyxl import load_workbook

from cafes import auditoria, hoja_auditoria


def _hoja():
    """Hoja de juguete: 3 casos, el segundo con doble revisión."""
    filas = []
    for orden, idc, doble in [(1, "a" * 16, False), (2, "b" * 16, True), (3, "c" * 16, False)]:
        for rev in (1, 2) if doble else (1,):
            filas.append(
                {
                    "orden": orden,
                    "id_cifrado": idc,
                    "nombre_2020": f"CAFE {orden}",
                    "lat_2020": 19.4 + orden / 1000,
                    "lon_2020": -99.1,
                    "direccion_2020": f"CALLE {orden} 10, COLONIA CENTRO",
                    "en_plaza_o_mercado": "no",
                    "revision": rev,
                }
            )
    return pd.DataFrame(filas)


def _plantilla(hoja):
    """La plantilla vacía de respuestas, como la publica el notebook 02."""
    return hoja[["id_cifrado", "revision"]].reindex(columns=auditoria.COLUMNAS_RESPUESTA)


def _llenar(ruta, valores):
    """Escribe respuestas en la pestaña de revisiones, como lo haría una persona."""
    wb = load_workbook(ruta)
    ws = wb["Revisiones"]
    cols = {c.value: c.column for c in ws[1]}
    for fila, respuesta in valores.items():
        for col, v in respuesta.items():
            ws.cell(row=fila + 1, column=cols[col]).value = v
    wb.save(ruta)


def test_un_archivo_por_revision_con_listas_y_enlaces(tmp_path):
    hoja = _hoja()
    assert hoja_auditoria.exportar(hoja, tmp_path / "r1.xlsx", 1) == 3
    assert hoja_auditoria.exportar(hoja, tmp_path / "r2.xlsx", 2) == 1
    wb = load_workbook(tmp_path / "r1.xlsx")
    ws = wb["Revisiones"]
    assert [c.value for c in ws[1]] == hoja_auditoria.COLUMNAS
    sv = hoja_auditoria.COLUMNAS.index("street_view") + 1
    assert "map_action=pano" in ws.cell(row=2, column=sv).hyperlink.target
    listas = [dv.formula1 for dv in ws.data_validations.dataValidation if dv.type == "list"]
    assert any("opera_mismo_negocio" in f for f in listas)
    assert "Instrucciones" in wb.sheetnames
    r2 = load_workbook(tmp_path / "r2.xlsx")["Revisiones"]
    assert r2.cell(row=2, column=2).value == "b" * 16  # solo el caso de doble revisión


def test_importar_llena_vacias_y_no_borra_capturadas(tmp_path):
    hoja = _hoja()
    ruta = tmp_path / "r1.xlsx"
    hoja_auditoria.exportar(hoja, ruta, 1)
    _llenar(
        ruta,
        {
            1: {
                "revisor": "A",
                "estado_real": "opera_mismo_negocio",
                "confianza": "alta",
                "anio_imagen_inicial": 2019,
                "anio_imagen_final": 2024,
            }
        },
    )
    leidas = hoja_auditoria.leer_excel(ruta)
    combinado = hoja_auditoria.combinar(_plantilla(hoja), leidas)
    assert combinado["estado_real"].notna().sum() == 1
    assert int(combinado.loc[0, "anio_imagen_final"]) == 2024
    # Una segunda importación con otra respuesta para el mismo caso es error...
    _llenar(ruta, {1: {"estado_real": "cerro_local_vacio"}})
    with pytest.raises(ValueError):
        hoja_auditoria.combinar(combinado, hoja_auditoria.leer_excel(ruta))
    # ...salvo con forzar.
    forzado = hoja_auditoria.combinar(combinado, hoja_auditoria.leer_excel(ruta), forzar=True)
    assert forzado.loc[0, "estado_real"] == "cerro_local_vacio"


def test_rechaza_categorias_que_no_son_de_la_lista(tmp_path):
    ruta = tmp_path / "r1.xlsx"
    hoja_auditoria.exportar(_hoja(), ruta, 1)
    _llenar(ruta, {2: {"estado_real": "abierto"}})
    with pytest.raises(ValueError):
        hoja_auditoria.leer_excel(ruta)


def test_lee_filas_recortadas_como_las_exporta_google(tmp_path):
    from openpyxl import Workbook

    wb = Workbook()
    wb.active.title = "Instrucciones"
    ws = wb.create_sheet("Revisiones")
    ws.append(hoja_auditoria.COLUMNAS)
    ws.append([1, "aaaaaaaaaaaaaaaa", 1, "CAFE 1"])  # sin respuestas: fila recortada
    ws.append(
        [
            2,
            "bbbbbbbbbbbbbbbb",
            1,
            "CAFE 2",
            "CALLE 2",
            "no",
            "Mapa",
            "Street View",
            "A",
            None,
            2019,
            2024,
            "cerro_local_vacio",
            "no",
            "alta",
        ]
    )
    ruta = tmp_path / "google.xlsx"
    wb.save(ruta)
    df = hoja_auditoria.leer_excel(ruta)
    assert len(df) == 2 and df["estado_real"].isna().iat[0]
    assert df["estado_real"].iat[1] == "cerro_local_vacio"


def test_un_id_convertido_en_numero_es_error(tmp_path):
    from openpyxl import Workbook

    wb = Workbook()
    wb.active.title = "Instrucciones"
    ws = wb.create_sheet("Revisiones")
    ws.append(hoja_auditoria.COLUMNAS)
    ws.append([1, 1.2e40, 1, "CAFE 1"])
    ruta = tmp_path / "danado.xlsx"
    wb.save(ruta)
    with pytest.raises(ValueError):
        hoja_auditoria.leer_excel(ruta)


def test_la_direccion_lleva_enlace_de_busqueda(tmp_path):
    ruta = tmp_path / "r1.xlsx"
    hoja_auditoria.exportar(_hoja(), ruta, 1)
    ws = load_workbook(ruta)["Revisiones"]
    c = hoja_auditoria.COLUMNAS.index("direccion_2020") + 1
    assert ws.cell(row=2, column=c).value == "CALLE 1 10, COLONIA CENTRO"
    assert "query=CALLE+1+10" in ws.cell(row=2, column=c).hyperlink.target


def test_una_segunda_importacion_no_cambia_los_bytes_de_lo_ya_congelado(tmp_path):
    hoja = _hoja()
    csv = tmp_path / "respuestas.csv"
    r1, r2 = tmp_path / "r1.xlsx", tmp_path / "r2.xlsx"
    hoja_auditoria.exportar(hoja, r1, 1)
    hoja_auditoria.exportar(hoja, r2, 2)
    _llenar(r1, {1: {"estado_real": "opera_mismo_negocio", "anio_imagen_inicial": 2019,
                     "anio_imagen_final": 2024}})  # fmt: skip
    _llenar(r2, {1: {"estado_real": "cerro_local_vacio", "anio_imagen_inicial": 2020,
                     "anio_imagen_final": 2025}})  # fmt: skip
    hoja_auditoria.combinar(_plantilla(hoja), hoja_auditoria.leer_excel(r1)).to_csv(
        csv, index=False
    )
    antes = csv.read_text(encoding="utf-8").splitlines()
    hoja_auditoria.combinar(
        hoja_auditoria.leer_respuestas(csv), hoja_auditoria.leer_excel(r2)
    ).to_csv(csv, index=False)
    despues = csv.read_text(encoding="utf-8").splitlines()
    assert ",2019,2024," in antes[1]
    cambiaron = [(a, b) for a, b in zip(antes, despues, strict=True) if a != b]
    assert len(cambiaron) == 1 and ",2," in cambiaron[0][1]  # solo la fila de la revisión 2
