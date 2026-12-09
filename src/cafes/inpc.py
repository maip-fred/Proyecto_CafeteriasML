"""INPC mensual desde la API oficial del INEGI (PLAN.md §8.2, `data/README.md`).

Uso:

    just inpc        # necesita INEGI_TOKEN en .env; escribe o comprueba data/manual/inpc_mensual.csv

La serie es la **910392** del Banco de Información Económica: Índice Nacional de Precios al
Consumidor, índice general, mensual, base segunda quincena de julio de 2018 = 100 (unidad 1051,
"Índice base 2018=100"; fuente 3371, "INEGI. Índice Nacional de Precios al Consumidor (INPC).
2018"). La serie 628194, con el mismo nombre, dejó de actualizarse en julio de 2024.

El resultado se sube al repositorio, así que para replicar **no hace falta la clave**: solo para
volver a bajarlo. La clave nunca se imprime: se borra de cualquier mensaje de error.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request

import pandas as pd

from cafes import archivos, config

INDICADOR = "910392"
"""Serie del BIE: INPC, índice general, mensual, base 2a quincena de julio de 2018 = 100."""

FRECUENCIA_MENSUAL = "8"
UNIDAD_BASE_2018 = "1051"

DESDE, HASTA = "2018-01", "2024-12"
"""Periodo que se guarda: los años del deflactor (2018, año de referencia del CE 2019, y 2024)."""

URL = (
    "https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/INDICATOR/"
    "{indicador}/es/00/false/BIE-BISE/2.0/{token}?type=json"
)

FORMATO = "%.6f"
"""Decimales del índice en el CSV: la API da más dígitos que los 3 que publica el INEGI."""


def parsear_serie(datos: bytes) -> pd.DataFrame:
    """Pasa la respuesta JSON de la API a una tabla `periodo` (AAAA-MM) e `indice`, en orden.

    Raises:
        ValueError: si la respuesta no es la serie esperada (otro indicador, no mensual o no base 2018).
    """
    serie = json.loads(datos)["Series"][0]
    esperado = {"INDICADOR": INDICADOR, "FREQ": FRECUENCIA_MENSUAL, "UNIT": UNIDAD_BASE_2018}
    distintos = {k: serie.get(k) for k, v in esperado.items() if serie.get(k) != v}
    if distintos:
        raise ValueError(f"La API devolvió otra serie: {distintos}")
    filas = [
        (o["TIME_PERIOD"].replace("/", "-"), float(o["OBS_VALUE"]))
        for o in serie["OBSERVATIONS"]
        if o.get("OBS_VALUE") not in (None, "")
    ]
    return pd.DataFrame(filas, columns=["periodo", "indice"]).sort_values(
        "periodo", ignore_index=True
    )


def recortar(tabla: pd.DataFrame, desde: str = DESDE, hasta: str = HASTA) -> pd.DataFrame:
    """Deja los meses de `desde` a `hasta` (AAAA-MM) y exige que estén todos."""
    out = tabla[(tabla["periodo"] >= desde) & (tabla["periodo"] <= hasta)].reset_index(drop=True)
    esperados = pd.period_range(desde, hasta, freq="M").strftime("%Y-%m").tolist()
    if out["periodo"].tolist() != esperados:
        raise ValueError(f"Faltan meses del INPC entre {desde} y {hasta}")
    return out


def _sin_clave(texto: str, clave: str) -> str:
    """Borra la clave de un texto antes de mostrarlo."""
    return texto.replace(clave, "***") if clave else texto


def bajar(clave: str, indicador: str = INDICADOR) -> bytes:
    """Baja la serie completa de la API del INEGI.

    Raises:
        RuntimeError: si la API responde con error; el mensaje nunca incluye la clave.
    """
    url = URL.format(indicador=indicador, token=clave)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except (urllib.error.URLError, TimeoutError) as e:
        raise RuntimeError(_sin_clave(f"La API del INEGI respondió: {e}", clave)) from None


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de `python -m cafes.inpc` (receta `just inpc`)."""
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args(argv)
    clave = config.variable_entorno("INEGI_TOKEN")
    if not clave:
        print(
            "Falta INEGI_TOKEN en .env (data/README.md). Para replicar no hace falta: el CSV ya está."
        )
        return 1
    tabla = recortar(parsear_serie(bajar(clave)))
    ruta = config.MANUAL / "inpc_mensual.csv"
    estado = archivos.escribir_o_verificar(tabla, ruta, float_format=FORMATO)
    print(f"{ruta.name}: {estado} ({len(tabla)} meses, {DESDE} a {HASTA})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
