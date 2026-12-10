"""Afluencia del Metro por estación, para la variable `afluencia_metro` [Nv2] (PLAN.md §10.2).

`afluencia_metro` es la afluencia diaria promedio, en el año de t0, de la estación de Metro abierta
más cercana: las entradas por torniquete de todas sus líneas en el año, entre los días del año.

| Uso | t0 | Año | Fuente |
|---|---|---|---|
| Cohorte A | 2019-12-31 | 2019 | STC, *Afluencia de estación por línea 2019* (tablas trimestrales) |
| Cohorte B | 2014-12-31 | 2014 | STC, *Afluencia de estación por línea 2014* (tabla anual) |
| Despliegue | 2025-05-31 | 2024 | Portal de Datos Abiertos de la CDMX, afluencia diaria (2021 en adelante) |

El conjunto del portal empieza en 2021, así que 2014 y 2019 salen de las tablas que publica el
Sistema de Transporte Colectivo en su sitio. Las dos fuentes cuentan lo mismo, las entradas por
torniquete en cada estación y línea; no hay un año común para compararlas (supuesto declarado).

Cada tabla del STC se valida antes de usarla: en cada bloque (trimestre o año), la suma de las
estaciones debe ser igual a la suma de los totales por línea y al gran total publicado. Los nombres
se normalizan y se llevan a los de la capa de estaciones con `data/manual/afluencia_nombres.csv`
(abreviaturas y cambios de nombre; en 2019 hubo cambios a mitad de año).

Uso: `just afluencia` baja las fuentes a `data/raw/metro_afluencia/`, las registra en el manifest y
escribe `data/manual/afluencia_metro_anual.csv`, que es lo que usan las variables.
"""

import argparse
import calendar
import json
import re
import unicodedata
import urllib.request
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path

import pandas as pd

from cafes import config

ANIOS = {"A": 2019, "B": 2014, "despliegue": 2024}
"""Año de la afluencia de cada uso: el año calendario de t0 (el de despliegue, el último completo)."""

ANIOS_CKAN = (2024, 2025)
"""Años que salen del archivo diario: el del despliegue y el de la sensibilidad con el DENUE 11/2026."""

URL_STC = "https://metro.cdmx.gob.mx/afluencia-de-estacion-por-linea-{anio}"
CKAN = "https://datos.cdmx.gob.mx/api/3/action/package_show?id=afluencia-diaria-del-metro-cdmx"
RECURSO_CKAN = "Afluencia Diaria del Metro (Simple)"
CARPETA = config.RAW / "metro_afluencia"
RUTA_TABLA = config.MANUAL / "afluencia_metro_anual.csv"
RUTA_NOMBRES = config.MANUAL / "afluencia_nombres.csv"
_AGENTE = "Mozilla/5.0 (X11; Linux x86_64)"  # genérico: no se manda ningún dato del equipo
_LINEA = re.compile(r"L[ÍI]NEA\s*(\w+)", re.I)


def reparar(texto) -> str:
    """Repara el texto UTF-8 leído como Latin-1 ("AragÃ³n" → "Aragón"); el bien escrito no cambia."""
    s = str(texto)
    if "Ã" not in s and "Â" not in s:
        return s
    try:
        return s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def normalizar(nombre) -> str:
    """Nombre en minúsculas, sin acentos ni signos y con espacios simples.

    Por ejemplo, "Garibaldi/Lagunilla" → "garibaldi lagunilla".
    """
    s = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def equivalencias(ruta: Path = RUTA_NOMBRES) -> dict[str, str]:
    """Nombre normalizado de la fuente → nombre normalizado de la capa de estaciones."""
    t = pd.read_csv(ruta, dtype=str)
    return dict(
        zip(t["nombre_fuente"].map(normalizar), t["nombre_capa"].map(normalizar), strict=True)
    )


def canonico(nombre, eq: dict[str, str] | None = None) -> str:
    """El nombre de la estación como en la capa: normalizado y con las equivalencias aplicadas."""
    n = normalizar(nombre)
    return (eq if eq is not None else equivalencias()).get(n, n)


class _Tablas(HTMLParser):
    """Las filas de todas las tablas de una página, con cada celda repetida según su `colspan`."""

    def __init__(self):
        """Empieza sin tablas."""
        super().__init__()
        self.tablas: list[list[list[str]]] = []
        self._fila: list[str] | None = None
        self._celda: list[str] = []
        self._en_celda = False
        self._colspan = 1

    def handle_starttag(self, tag, attrs):
        """Abre una tabla, una fila o una celda."""
        if tag == "table":
            self.tablas.append([])
        elif tag == "tr" and self.tablas:
            self._fila = []
        elif tag in ("td", "th") and self._fila is not None:
            self._en_celda, self._celda = True, []
            self._colspan = int(dict(attrs).get("colspan") or 1)

    def handle_endtag(self, tag):
        """Cierra una celda o una fila."""
        if tag in ("td", "th") and self._en_celda:
            texto = re.sub(r"\s+", " ", "".join(self._celda).replace("\xa0", " ")).strip()
            self._fila.extend([texto] + [""] * (self._colspan - 1))
            self._en_celda = False
        elif tag == "tr" and self._fila is not None:
            if self._fila:
                self.tablas[-1].append(self._fila)
            self._fila = None

    def handle_data(self, data):
        """Junta el texto de la celda abierta."""
        if self._en_celda:
            self._celda.append(data)


def _numero(texto: str) -> int | None:
    """Un número de la tabla con comas de miles ("1,234,567" → 1234567), o None si no lo es."""
    return int(texto.replace(",", "")) if re.fullmatch(r"\d[\d,]*", texto or "") else None


def leer_stc(ruta: Path) -> pd.DataFrame:
    """Lee una página del STC: una fila por bloque, línea y estación, con su afluencia.

    Un bloque es un periodo (un trimestre o el año) y termina en su fila "GRAN TOTAL". Las líneas
    van en grupos de tres columnas (estación, afluencia y un separador), con su encabezado "LÍNEA n".

    Returns:
        Columnas `bloque`, `linea`, `estacion` y `afluencia`; en `attrs["gran_total"]`, el gran
        total publicado de cada bloque.

    Raises:
        ValueError: si en algún bloque la suma de las estaciones no es igual a la suma de los totales
            por línea y al gran total publicado.
    """
    p = _Tablas()
    p.feed(Path(ruta).read_text(encoding="utf-8", errors="replace"))
    filas, totales, gran = [], [], []
    bloque = 0
    for tabla in p.tablas:
        columnas: dict[int, str] = {}
        for fila in tabla:
            enc = {j: m.group(1).upper() for j, c in enumerate(fila) if (m := _LINEA.match(c))}
            if enc:
                columnas = enc
                continue
            for j, c in enumerate(fila):
                if c.upper() == "GRAN TOTAL" and j + 1 < len(fila) and _numero(fila[j + 1]):
                    gran.append(_numero(fila[j + 1]))
                    bloque += 1
            for j, linea in columnas.items():
                nombre = fila[j] if j < len(fila) else ""
                valor = _numero(fila[j + 1]) if j + 1 < len(fila) else None
                if not nombre or valor is None or nombre.upper() == "GRAN TOTAL":
                    continue
                if nombre.upper().startswith("TOTAL"):
                    totales.append({"bloque": bloque, "total": valor})
                else:
                    filas.append(
                        {"bloque": bloque, "linea": linea, "estacion": nombre, "afluencia": valor}
                    )
    df = pd.DataFrame(filas)
    por_bloque = df.groupby("bloque")["afluencia"].sum()
    tot = pd.DataFrame(totales).groupby("bloque")["total"].sum()
    if len(gran) != len(por_bloque) or not (
        (por_bloque.to_numpy() == tot.reindex(por_bloque.index).to_numpy()).all()
        and (por_bloque.to_numpy() == gran).all()
    ):
        raise ValueError(
            f"{Path(ruta).name}: las estaciones no cuadran con los totales publicados "
            f"(estaciones {por_bloque.tolist()}, líneas {tot.tolist()}, gran total {gran})"
        )
    df.attrs["gran_total"] = gran
    return df


def anual_stc(ruta: Path, anio: int, eq: dict[str, str] | None = None) -> pd.DataFrame:
    """La afluencia anual por línea y estación de una página del STC.

    Si la página trae un bloque anual además de los trimestres (2014), se usa el anual y se comprueba
    que cada estación sume lo mismo en los trimestres. Si solo trae trimestres (2019), se suman, y
    cada estación debe aparecer en los cuatro.

    Returns:
        Columnas `anio`, `linea`, `estacion` (como en la capa), `afluencia_anual`, `dias` y `fuente`.

    Raises:
        ValueError: si los bloques no son 4 trimestres (o 1 año más 4 trimestres que lo sumen), o si
            alguna estación no está en los cuatro trimestres.
    """
    eq = equivalencias() if eq is None else eq
    df = leer_stc(ruta)
    df["estacion"] = df["estacion"].map(lambda n: canonico(n, eq))
    gran = df.attrs["gran_total"]
    clave = ["linea", "estacion"]
    if len(gran) == 5 and gran[0] == sum(gran[1:]):
        anual = df[df["bloque"] == 0].groupby(clave)["afluencia"].sum()
        trimestres = df[df["bloque"] > 0].groupby(clave)["afluencia"].sum()
        if not anual.sort_index().equals(trimestres.sort_index()):
            raise ValueError(
                f"{anio}: el bloque anual no es la suma de los trimestres por estación"
            )
    elif len(gran) == 4:
        n = df.groupby(clave)["bloque"].nunique()
        if (n != 4).any():
            raise ValueError(
                f"{anio}: estaciones sin los cuatro trimestres: {n[n != 4].index.tolist()}"
            )
        anual = df.groupby(clave)["afluencia"].sum()
    else:
        raise ValueError(
            f"{anio}: se esperaban 4 trimestres o el año más 4 trimestres; hay {len(gran)}"
        )
    out = anual.rename("afluencia_anual").reset_index()
    return out.assign(anio=anio, dias=366 if calendar.isleap(anio) else 365, fuente="STC")


def anual_ckan(ruta: Path, anio: int, eq: dict[str, str] | None = None) -> pd.DataFrame:
    """La afluencia anual por línea y estación de un año del archivo diario del portal de la CDMX.

    El archivo mezcla "Línea" bien escrita y mal codificada ("LÃ­nea"); las dos se leen igual.

    Raises:
        ValueError: si el año no está completo en el archivo.
    """
    eq = equivalencias() if eq is None else eq
    d = pd.read_csv(ruta, dtype={"anio": int})
    d = d[d["anio"] == anio]
    dias = 366 if calendar.isleap(anio) else 365
    if d["fecha"].nunique() != dias:
        raise ValueError(f"{anio}: el archivo tiene {d['fecha'].nunique()} días, no {dias}")
    d = d.assign(
        linea=d["linea"].map(reparar).str.extract(r"(\w+)\s*$")[0].str.upper(),
        estacion=d["estacion"].map(lambda n: canonico(reparar(n), eq)),
    )
    out = (
        d.groupby(["linea", "estacion"])["afluencia"].sum().rename("afluencia_anual").reset_index()
    )
    return out.assign(anio=anio, dias=dias, fuente="Portal de Datos Abiertos CDMX")


def por_estacion(anio: int, ruta: Path = RUTA_TABLA) -> pd.Series:
    """Afluencia diaria promedio de cada estación en `anio`, sumando sus líneas.

    Una estación con 0 entradas en todo el año estuvo cerrada (por ejemplo, el tramo poniente de la
    Línea 1 en 2024): su promedio no representa su demanda y queda como faltante (lo imputa el
    pipeline). Índice: el nombre normalizado de la capa de estaciones.
    """
    t = pd.read_csv(ruta)
    t = t[t["anio"] == anio]
    if t.empty:
        raise ValueError(f"No hay afluencia de {anio} en {ruta.name}: corre `just afluencia`")
    g = t.groupby("estacion")
    diaria = g["afluencia_anual"].sum() / g["dias"].first()
    return diaria.where(diaria > 0).rename("afluencia_diaria")


# --- Descarga ---------------------------------------------------------------------------------


def _bajar(url: str, destino: Path) -> None:
    """Baja una URL a `destino` (sin datos del equipo en la petición)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    peticion = urllib.request.Request(url, headers={"User-Agent": _AGENTE})
    with urllib.request.urlopen(peticion, timeout=300) as r:
        destino.write_bytes(r.read())


def url_ckan() -> str:
    """La URL vigente del archivo diario simple, resuelta con la API CKAN del portal."""
    peticion = urllib.request.Request(CKAN, headers={"User-Agent": _AGENTE})
    with urllib.request.urlopen(peticion, timeout=60) as r:
        paquete = json.load(r)["result"]
    return next(x["url"] for x in paquete["resources"] if x["name"] == RECURSO_CKAN)


def bajar_y_tabular() -> pd.DataFrame:
    """Baja las fuentes, las registra en el manifest y escribe la tabla anual.

    Los archivos van a `data/raw/metro_afluencia/` y la tabla a
    `data/manual/afluencia_metro_anual.csv`.
    """
    from cafes import descarga  # aquí: descarga solo hace falta al bajar

    manifest = descarga.leer_manifest()
    hoy = datetime.now(UTC).date().isoformat()
    partes = []
    for uso in ("B", "A"):
        anio = ANIOS[uso]
        url, ruta = URL_STC.format(anio=anio), CARPETA / f"stc_afluencia_estacion_{anio}.html"
        if not ruta.exists():
            _bajar(url, ruta)
        partes.append(anual_stc(ruta, anio))
        manifest[f"metro_afluencia_{anio}"] = _fila(
            f"metro_afluencia_{anio}", str(anio), url, ruta, hoy, f"stc_afluencia_{anio}"
        )
    url = url_ckan()
    ruta = CARPETA / Path(url).name
    if not ruta.exists():
        _bajar(url, ruta)
    for anio in ANIOS_CKAN:
        partes.append(anual_ckan(ruta, anio))
    edicion = re.search(r"(\d{2}_\d{4})", ruta.name)
    manifest["metro_afluencia_diaria"] = _fila(
        "metro_afluencia_diaria",
        edicion.group(1) if edicion else "",
        url,
        ruta,
        hoy,
        "semovi_afluencia_metro",
    )
    descarga.escribir_manifest(manifest)
    tabla = pd.concat(partes, ignore_index=True)[
        ["anio", "linea", "estacion", "afluencia_anual", "dias", "fuente"]
    ].sort_values(["anio", "linea", "estacion"])
    tabla.to_csv(RUTA_TABLA, index=False)
    return tabla


def _fila(clave: str, edicion: str, url: str, ruta: Path, fecha: str, cita: str) -> dict[str, str]:
    """La fila del manifest de un archivo de afluencia."""
    from cafes import descarga

    return {
        "fuente": clave,
        "edicion": edicion,
        "url": url,
        "archivo": str(ruta.relative_to(config.RAIZ)),
        "fecha_descarga": fecha,
        "bytes": str(ruta.stat().st_size),
        "sha256": descarga.sha256(ruta),
        "licencia": "CC BY 4.0"
        if cita == "semovi_afluencia_metro"
        else "Información pública del STC",
        "cita": cita,
    }


def main(argv: list[str] | None = None) -> int:
    """Línea de comando: `python -m cafes.afluencia` (receta `just afluencia`)."""
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args(argv)
    t = bajar_y_tabular()
    for anio, g in t.groupby("anio"):
        print(
            f"{anio}: {g['estacion'].nunique()} estaciones, {g['afluencia_anual'].sum():,} entradas ({g['fuente'].iloc[0]})"
        )
    print(f"Escrito: {RUTA_TABLA.relative_to(config.RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
