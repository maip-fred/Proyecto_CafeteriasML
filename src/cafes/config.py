"""Configuración única del proyecto: rutas, semilla, ediciones del DENUE, fuentes y constantes base.

Todo lo que otro módulo necesite saber sobre "dónde está" o "qué edición es" sale de aquí
(PLAN.md §5.2). Las cifras con fuente externa citan su clave de `referencias.bib`.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

# --- Rutas -------------------------------------------------------------------------------------

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data"
RAW = DATA / "raw"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"
MANUAL = DATA / "manual"
MANIFEST = DATA / "manifest.csv"
REPORTS = RAIZ / "reports"
FIGURAS = REPORTS / "figuras"
TABLAS = REPORTS / "tablas"
MODELS = RAIZ / "models"

# --- Reproducibilidad --------------------------------------------------------------------------

SEMILLA = 2026
"""Semilla global (regla 3 de la §1.4). Todo lo aleatorio la usa."""


def variable_entorno(nombre: str, ruta_env: Path | None = None) -> str | None:
    """Valor de una variable de la sesión o, si no está, de `.env` (nunca se imprime ni se sube).

    `just` carga `.env` solo; esta función cubre los casos en que se corre `python -m` directo.

    Args:
        nombre: por ejemplo `CAFES_SAL` o `INEGI_TOKEN`.
        ruta_env: el archivo `.env`; por omisión, el de la raíz del proyecto.

    Returns:
        El valor sin espacios en los extremos, o None si no existe o está vacío.
    """
    if os.environ.get(nombre, "").strip():
        return os.environ[nombre].strip()
    ruta_env = ruta_env or RAIZ / ".env"
    if ruta_env.exists():
        for linea in ruta_env.read_text(encoding="utf-8").splitlines():
            if linea.startswith(f"{nombre}="):
                return linea.split("=", 1)[1].strip() or None
    return None


CAFES_NIVEL = int(os.environ.get("CAFES_NIVEL", "3"))
"""Nivel del proyecto (PLAN.md §1.1): 1 = núcleo, 2 = nivel 2, 3 = nivel 3. `just datos` baja hasta este
nivel. Por omisión baja todo, porque `just reproducir` corre los tres niveles."""

# --- Licencias (FUENTES.md §1) -----------------------------------------------------------------

LICENCIA_INEGI = "Términos de Libre Uso de la Información del INEGI"
LICENCIA_CDMX = "CC BY 4.0 (Portal de Datos Abiertos de la Ciudad de México)"


# --- Fuentes -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class Fuente:
    """Un archivo que se descarga a `data/raw/`.

    Attributes:
        clave: identificador corto, único (se usa en `just datos --solo <clave>`).
        urls: URL a intentar en orden; la primera que entregue un archivo válido gana.
        destino: ruta del archivo dentro de `data/raw/`.
        licencia: texto de la licencia o términos de uso.
        cita: clave en `referencias.bib`.
        edicion: edición o año del producto, para el manifest.
        nivel: 1, 2 o 3 (PLAN.md §1.1). `just datos` baja hasta `CAFES_NIVEL`.
        edicion_esperada: si se indica (mes/año), la descarga verifica la fecha del diccionario
            de datos del DENUE. Sirve para la URL "vigente", que cambia con cada publicación.
        es_zip: si es True, lo bajado tiene que ser un zip legible.
        opcional: el proyecto se reproduce sin ella, porque lo que se usa ya está en `data/manual/`.
            Si no se puede bajar, o la fuente cambió, `just datos` avisa en lugar de fallar.
    """

    clave: str
    urls: tuple[str, ...]
    destino: Path
    licencia: str
    cita: str
    edicion: str
    nivel: int = 1
    edicion_esperada: str | None = None
    es_zip: bool = True
    opcional: bool = False
    notas: str = field(default="", compare=False)


BASE_DENUE = "https://www.inegi.org.mx/contenidos/masiva/denue/"


@dataclass(frozen=True)
class EdicionDenue:
    """Una edición del DENUE de la CDMX (entidad 09). Inventario verificado en PLAN.md §4.1."""

    edicion: str  # carpeta en data/raw/denue/ y sufijo de los parquet
    ruta: str  # dentro de BASE_DENUE
    codificacion: str
    uso: str
    nivel: int = 1
    ruta_vigente: str | None = None  # respaldo: la URL de la edición vigente


EDICIONES_DENUE: dict[str, EdicionDenue] = {
    e.edicion: e
    for e in [
        EdicionDenue(
            "2010",
            "2010/denue_09_2010_csv.zip",
            "latin-1",
            "Historia de la zona; cohorte B",
            nivel=2,
        ),
        EdicionDenue("2015", "2015/denue_09_25022015_csv.zip", "utf-8", "t0 de B; entrantes de A"),
        EdicionDenue("2019_11", "2019_11/denue_09_1119_csv.zip", "latin-1", "Consistencia del id"),
        EdicionDenue("2020_04", "2020_04/denue_09_0420_csv.zip", "latin-1", "Consistencia del id"),
        EdicionDenue(
            "2020_11", "2020_11/denue_09_1120_csv.zip", "latin-1", "t0 de A; etiqueta de B"
        ),
        EdicionDenue(
            "2024_11", "2024_11/denue_09_1124_csv.zip", "latin-1", "Robustez de la etiqueta A"
        ),
        EdicionDenue(
            "2025_05", "2025_05/denue_09_0525_csv.zip", "latin-1", "Etiqueta de A; despliegue"
        ),
        EdicionDenue("2026_05", "2026_05/denue_09_0526_csv.zip", "latin-1", "Robustez y monitoreo"),
        # La fechada probablemente existirá cuando salga la siguiente edición (sin verificar);
        # mientras tanto se usa la vigente y se comprueba la fecha de su diccionario.
        EdicionDenue(
            "2026_11",
            "2026_11/denue_09_1126_csv.zip",
            "latin-1",
            "Monitoreo; sensibilidad del mapa",
            ruta_vigente="denue_09_csv.zip",
        ),
    ]
}


def nombre_edicion(edicion: str) -> str:
    """Devuelve el nombre para pies de figura: '2020_11' → 'DENUE 11/2020' (FUENTES.md §1)."""
    if "_" in edicion:
        anio, mes = edicion.split("_")
        return f"DENUE {mes}/{anio}"
    return f"DENUE {edicion}"


def _fuentes_denue() -> list[Fuente]:
    """Una `Fuente` por edición del DENUE.

    La edición vigente tiene dos URL: la histórica (que existirá cuando salga la siguiente) y la de
    la vigente. Para ella se guarda la fecha esperada, que `descarga` compara con su diccionario.
    """
    fuentes = []
    for e in EDICIONES_DENUE.values():
        urls = [BASE_DENUE + e.ruta]
        destino = RAW / "denue" / e.edicion / Path(e.ruta).name
        esperada = None
        if e.ruta_vigente:
            urls.append(BASE_DENUE + e.ruta_vigente)
            destino = RAW / "denue" / e.edicion / e.ruta_vigente
            anio, mes = e.edicion.split("_")
            esperada = f"{mes}/{anio}"
        fuentes.append(
            Fuente(
                clave=f"denue_{e.edicion}",
                urls=tuple(urls),
                destino=destino,
                licencia=LICENCIA_INEGI,
                cita=f"inegi_denue_{e.edicion}",
                edicion=e.edicion,
                nivel=e.nivel,
                edicion_esperada=esperada,
            )
        )
    return fuentes


_CKAN = "https://datos.cdmx.gob.mx/dataset/"

FUENTES: list[Fuente] = [
    *_fuentes_denue(),
    Fuente(
        "censo2020_ageb",
        (
            "https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/ageb_manzana/"
            "ageb_mza_urbana_09_cpv2020_csv.zip",
        ),
        RAW / "censo2020" / "ageb_mza_urbana_09_cpv2020_csv.zip",
        LICENCIA_INEGI,
        "inegi_cpv2020_ageb",
        "2020",
    ),
    Fuente(
        "censo2010_ageb",
        (
            "https://www.inegi.org.mx/contenidos/programas/ccpv/2010/datosabiertos/ageb_y_manzana/"
            "resageburb_09_2010_csv.zip",
        ),
        RAW / "censo2010" / "resageburb_09_2010_csv.zip",
        LICENCIA_INEGI,
        "inegi_cpv2010_ageb",
        "2010",
        nivel=2,
    ),
    Fuente(
        "ce2019",
        (
            "https://www.inegi.org.mx/contenidos/programas/ce/2019/Datosabiertos/ce2019_cdmx_csv.zip",
        ),
        RAW / "ce2019" / "ce2019_cdmx_csv.zip",
        LICENCIA_INEGI,
        "inegi_ce2019",
        "2019",
    ),
    Fuente(
        "marco_geo_2020",
        (
            "https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/"
            "productos/geografia/marcogeo/889463807469/09_ciudaddemexico.zip",
        ),
        RAW / "marco_geo" / "09_ciudaddemexico.zip",
        LICENCIA_INEGI,
        "inegi_marco_geo_2020",
        "2020",
        notas="Producto 889463807469; su léeme.txt dice: corte al cierre del Censo 2020",
    ),
    Fuente(
        "metro_estaciones",
        (
            _CKAN + "1b014317-ddb1-46c7-ac79-7330c652abe3/resource/"
            "288b10dd-4f21-4338-b1ed-239487820512/download/288b10dd-4f21-4338-b1ed-239487820512.zip",
        ),
        RAW / "metro" / "stc_metro_lineas_estaciones_shp.zip",
        LICENCIA_CDMX,
        "semovi_metro",
        "2026-09-01",
        notas="Trae el año de apertura (AÑO); las que no lo traen, en data/manual/estaciones_sin_anio.csv",
    ),
    Fuente(
        "metrobus_estaciones",
        (
            _CKAN + "63a08f93-e959-430f-8dc4-bf07182401e6/resource/"
            "66cd5773-d83f-4a80-8c15-8ab34851e046/download/66cd5773-d83f-4a80-8c15-8ab34851e046.zip",
        ),
        RAW / "metrobus" / "metrobus_lineas_estaciones_shp.zip",
        LICENCIA_CDMX,
        "semovi_metrobus",
        "2026-09-01",
        notas="Trae el año de apertura (AÑO); las que no lo traen, en data/manual/estaciones_sin_anio.csv",
    ),
    *(
        Fuente(
            f"metro_afluencia_{anio}",
            (f"https://metro.cdmx.gob.mx/afluencia-de-estacion-por-linea-{anio}",),
            RAW / "metro_afluencia" / f"stc_afluencia_estacion_{anio}.html",
            "Información pública del STC",
            f"stc_afluencia_{anio}",
            str(anio),
            nivel=2,
            es_zip=False,
            opcional=True,
            notas="Su tabla anual ya está en data/manual/afluencia_metro_anual.csv (`just afluencia`)",
        )
        for anio in (2014, 2019)
    ),
    Fuente(
        "metro_afluencia_diaria",
        (
            _CKAN + "f2046fd5-51b5-4876-b008-bd65d95f9a02/resource/"
            "0e8ffe58-28bb-4dde-afcd-e5f5b4de4ccb/download/afluenciastc_simple_10_2026.csv",
        ),
        RAW / "metro_afluencia" / "afluenciastc_simple_10_2026.csv",
        "CC BY 4.0",
        "semovi_afluencia_metro",
        "10_2026",
        nivel=2,
        es_zip=False,
        opcional=True,
        notas="El portal la reemplaza cada mes; su tabla anual ya está en data/manual/",
    ),
]
"""Todo lo que baja `just datos`. El INPC ya está en data/manual/ (`just inpc`); el CE 2024 no tiene
un archivo descargable (data/README.md)."""

REPOSITORIO = "https://github.com/maip-fred/Proyecto_CafeteriasML"

URL_MODELOS = f"{REPOSITORIO}/releases/download/modelo-congelado/"
"""La *release* con los modelos congelados antes de abrir el test (`just modelos`)."""

# --- Fechas de decisión (t0) -------------------------------------------------------------------

T0 = {"A": "2019-12-31", "B": "2014-12-31", "despliegue": "2025-05-31"}
"""Fecha en que se decide para cada cohorte. Ninguna variable puede usar información posterior."""

# --- Supuestos financieros base (PLAN.md D3, D4 y §8.2) ---------------------------------------

TASA_REAL = 0.10
"""Tasa de descuento real anual (D4): tasa real libre de riesgo de 2.9–3.7% [@banxico_tasas;
@banxico_encuesta_2026_11] + prima de riesgo de capital para México de 6.69%
[@damodaran2026ctryprem]."""

HORIZONTE_ANIOS = 5
"""Horizonte de G (D3): la ventana que mide la etiqueta."""
