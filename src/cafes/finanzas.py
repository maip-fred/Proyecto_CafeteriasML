"""Modelo financiero de la decisión de abrir (PLAN.md §8.2).

Las cifras por unidad salen de los datos abiertos de los Censos Económicos 2019 (`inegi_ce2019`),
clase 722515 de la CDMX, estrato de 0 a 10 personas ocupadas. El año de referencia del censo es
2018, así que todo está en **pesos de 2018** mientras no se aplique el deflactor del INPC
(`deflactor()`). t* no depende del deflactor: I y G se deflactan igual.
"""

import zipfile
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

from cafes import config

CLASE = "722515"
ESTRATO_0_10 = "1"
"""`ID_ESTRATO` del estrato de 0 a 10 personas ocupadas (catálogo `tc_estrato_ce2019.csv`)."""

TOTAL = "total"
"""Valor de `municipio` y de `estrato` en las filas de total (vienen vacías en el CSV)."""

MESES_CAPITAL_TRABAJO = 2
"""Capital de trabajo incluido en I: meses de gastos por consumo de bienes y servicios (K000A)."""

FRACCION_R_MAX = 0.30
"""R (lo que recupera quien cierra) va de 0 al 30% de I (PLAN.md §8.2)."""

ESCALAS_MALLA = tuple(float(x) for x in np.geomspace(0.5, 2, 7))
"""Multiplicadores de I y de G para el mapa de calor descriptivo de la §12.3 (D18): de 0.5 a 2
veces la base, espaciados en escala logarítmica para que 0.5× y 2× queden a la misma distancia de
la base. Ya no es un criterio: ni con supervivencia de 100% en el top 10% se llega a 80% de la
malla, porque supone que I y π se equivocan por separado y el censo muestra que se mueven juntos."""

TASA_DESFAVORABLE = 0.15
"""Extremo alto del rango de la tasa real (D4). Define el mínimo del criterio N2."""

HORIZONTE_DESFAVORABLE = 3
"""Extremo corto del rango del horizonte (D3). Define la meta del criterio N2."""

SUPERVIVENCIA_PRIMER_ANIO = 0.64
"""Probabilidad de sobrevivir el primer año de vida en los servicios privados no financieros,
nacional [@inegi_evn2015]. Solo se usa para acotar el sesgo por truncamiento."""

INPC_MANUAL = config.MANUAL / "inpc_mensual.csv"
"""Serie mensual del INPC general (base 2a quincena de julio de 2018 = 100), exportada del BIE."""


# --- Censos Económicos -------------------------------------------------------------------------


def leer_ce2019(ruta: Path | None = None, clase: str = CLASE) -> pd.DataFrame:
    """Lee las filas de una clase en los datos abiertos del CE 2019 de la CDMX.

    El CSV trae una coma de más al final de cada fila de datos, así que se lee con
    `index_col=False`. Las celdas vacías son datos reservados por confidencialidad y quedan NaN.

    Returns:
        Una fila por alcaldía y estrato, con `municipio` y `estrato` (`"total"` en las filas de
        total) y las variables del censo con su nombre original. Los montos siguen en millones de
        pesos de 2018 y el personal en personas.
    """
    ruta = ruta or config.RAW / "ce2019" / "ce2019_cdmx_csv.zip"
    with zipfile.ZipFile(ruta) as z, z.open("conjunto_de_datos/ce2019_cdmx.csv") as f:
        df = pd.read_csv(f, encoding="utf-8-sig", dtype=str, index_col=False)
    df = df.apply(lambda s: s.str.strip())
    df = df[df["CODIGO"] == clase]
    claves = ["ENTIDAD", "MUNICIPIO", "CODIGO", "ID_ESTRATO"]
    numericas = df.drop(columns=claves).apply(pd.to_numeric, errors="coerce")
    ids = pd.DataFrame(
        {
            "municipio": df["MUNICIPIO"].replace("", TOTAL).fillna(TOTAL),
            "estrato": df["ID_ESTRATO"].replace("", TOTAL).fillna(TOTAL),
        }
    )
    return pd.concat([ids, numericas], axis=1).reset_index(drop=True)


def nombres_alcaldias(ruta: Path | None = None) -> dict[str, str]:
    """Clave → nombre oficial de cada alcaldía, del catálogo del CE 2019 (`tc_entidad_municipio`)."""
    ruta = ruta or config.RAW / "ce2019" / "ce2019_cdmx_csv.zip"
    with zipfile.ZipFile(ruta) as z, z.open("catalogos/tc_entidad_municipio.csv") as f:
        cat = pd.read_csv(f, encoding="utf-8-sig", dtype=str, index_col=False)
    cat = cat.apply(lambda s: s.str.strip())
    cat = cat[(cat["ENTIDAD"] == "09") & cat["MUNICIPIO"].fillna("").ne("")]
    return dict(zip(cat["MUNICIPIO"], cat["NOMBRE_MUNICIPIO"], strict=True))


@dataclass(frozen=True)
class CifrasCE:
    """Cifras por unidad económica de una fila del censo, en pesos (y personas) por unidad."""

    unidades: int
    ingresos: float  # M000A: ingresos por suministro de bienes y servicios
    gastos: float  # K000A: gastos por consumo de bienes y servicios
    remuneraciones: float  # J000A
    personal: float  # H001A: personal ocupado total
    remunerados: float  # H010A
    no_remunerados: float  # H020A: propietarios, familiares y otros sin remuneración
    activos: float  # Q000A: acervo total de activos fijos
    depreciacion: float  # Q000B: depreciación anual de los activos fijos

    @property
    def salario_medio(self) -> float:
        """Remuneración media por trabajador remunerado: J000A / H010A."""
        return self.remuneraciones / self.remunerados

    @property
    def excedente(self) -> float:
        """Lo que queda antes de pagar el trabajo del dueño: M000A − K000A − J000A."""
        return self.ingresos - self.gastos - self.remuneraciones

    @property
    def trabajo_no_pagado(self) -> float:
        """Costo de oportunidad del trabajo no pagado: H020A × (J000A / H010A)."""
        return self.no_remunerados * self.salario_medio

    @property
    def pi(self) -> float:
        """π, la utilidad económica anual: el excedente menos el trabajo no pagado."""
        return self.excedente - self.trabajo_no_pagado

    @property
    def capital_trabajo(self) -> float:
        """Capital de trabajo: `MESES_CAPITAL_TRABAJO` meses de K000A."""
        return self.gastos * MESES_CAPITAL_TRABAJO / 12

    @property
    def inversion(self) -> float:
        """I = activos fijos (Q000A) + capital de trabajo."""
        return self.activos + self.capital_trabajo

    @property
    def residual_max(self) -> float:
        """Tope del rango de V5: Q000A − 5·Q000B (los activos tras 5 años de depreciación)."""
        return self.activos - 5 * self.depreciacion


def cifras_ce(ce: pd.DataFrame, municipio: str = TOTAL, estrato: str = ESTRATO_0_10) -> CifrasCE:
    """Pasa una fila de `leer_ce2019()` a cifras por unidad, en pesos."""
    fila = ce[(ce["municipio"] == municipio) & (ce["estrato"] == estrato)]
    if len(fila) != 1:
        raise ValueError(f"Se esperaba una fila para {municipio=}, {estrato=}; hay {len(fila)}")
    f = fila.iloc[0]
    ue = f["UE"]
    millones = 1e6 / ue
    return CifrasCE(
        unidades=int(ue),
        ingresos=f["M000A"] * millones,
        gastos=f["K000A"] * millones,
        remuneraciones=f["J000A"] * millones,
        personal=f["H001A"] / ue,
        remunerados=f["H010A"] / ue,
        no_remunerados=f["H020A"] / ue,
        activos=f["Q000A"] * millones,
        depreciacion=f["Q000B"] * millones,
    )


# --- Supuestos ---------------------------------------------------------------------------------


def factor_anualidad(r: float = config.TASA_REAL, n: int = config.HORIZONTE_ANIOS) -> float:
    """FA(r, n) = (1 − (1 + r)^−n) / r: valor presente de 1 peso al año durante n años."""
    return (1 - (1 + r) ** -n) / r


@dataclass(frozen=True)
class Supuestos:
    """Supuestos por unidad, en pesos (de 2018 salvo que se haya aplicado un deflactor)."""

    pi: float  # utilidad económica anual
    inversion: float  # I
    recuperacion: float = 0.0  # R
    residual: float = 0.0  # V5
    tasa: float = config.TASA_REAL
    horizonte: int = config.HORIZONTE_ANIOS

    @property
    def g(self) -> float:
        """G = π × FA(r, n)."""
        return self.pi * factor_anualidad(self.tasa, self.horizonte)


PRELIMINARES_CE2019 = Supuestos(pi=182_103, inversion=364_787)
"""Cifras preliminares de PLAN.md §4.3, redondeadas al peso. `supuestos()` las reproduce desde el
archivo del censo; se conservan para las pruebas que no tienen los datos."""


def supuestos(cifras: CifrasCE | None = None, deflactor: float = 1.0) -> Supuestos:
    """Escenario base (PLAN.md §8.2): π e I del censo, R = 0, V5 = 0, r = 10% real y n = 5.

    Args:
        cifras: cifras por unidad. Si es None, se leen del CE 2019 (estrato 0–10, toda la CDMX).
        deflactor: multiplica π e I; con `deflactor()` pasa de pesos de 2018 a pesos de 2024.
    """
    if cifras is None:
        cifras = cifras_ce(leer_ce2019())
    return Supuestos(pi=cifras.pi * deflactor, inversion=cifras.inversion * deflactor)


def leer_inpc(ruta: Path = INPC_MANUAL) -> pd.Series | None:
    """Lee la serie mensual del INPC (`periodo` AAAA-MM, `indice`) si ya se exportó."""
    if not ruta.exists():
        return None
    df = pd.read_csv(ruta, dtype={"periodo": str})
    return pd.Series(df["indice"].to_numpy(), index=pd.PeriodIndex(df["periodo"], freq="M"))


def deflactor(inpc: pd.Series, desde: int = 2018, hasta: int = 2024) -> float:
    """Cociente de los promedios anuales del INPC: pasa pesos de `desde` a pesos de `hasta`."""
    anual = inpc.groupby(inpc.index.year).agg(["mean", "size"])
    for anio in (desde, hasta):
        if anio not in anual.index or anual.loc[anio, "size"] != 12:
            raise ValueError(f"El INPC no tiene los 12 meses de {anio}")
    return float(anual.loc[hasta, "mean"] / anual.loc[desde, "mean"])


# --- Decisión ----------------------------------------------------------------------------------


def umbral(s: Supuestos = PRELIMINARES_CE2019) -> float:
    """t* = (I − R) / (G + V5 − R): la probabilidad de sobrevivir a partir de la cual conviene abrir."""
    return (s.inversion - s.recuperacion) / (s.g + s.residual - s.recuperacion)


def umbral_en_p5(s: Supuestos = PRELIMINARES_CE2019) -> float:
    """t* expresado como supervivencia a 5 años, para comparar horizontes distintos de 5.

    Con riesgo de cierre constante, p_n = p5^(n/5) (PLAN.md §8.2). Abrir conviene si
    p_n ≥ t*_n, es decir, si p5 ≥ t*_n^(5/n).
    """
    return umbral(s) ** (config.HORIZONTE_ANIOS / s.horizonte)


def ve(p, s: Supuestos = PRELIMINARES_CE2019):
    """VE = p·(G + V5 − R) − (I − R): valor esperado de abrir con probabilidad de sobrevivir p."""
    return p * (s.g + s.residual - s.recuperacion) - (s.inversion - s.recuperacion)


def delta_ve(p_top, p_base, s: Supuestos = PRELIMINARES_CE2019):
    """ΔVE = (p̄_top − p̄)·(G + V5 − R): lo que gana quien elige con el modelo en vez de al azar."""
    return (np.asarray(p_top) - np.asarray(p_base)) * (s.g + s.residual - s.recuperacion)


def valor_politica(p_top, p_base, s: Supuestos = PRELIMINARES_CE2019):
    """Valor de la política con la opción de no abrir: max(VE_top, 0) − max(VE_azar, 0)."""
    return np.maximum(ve(p_top, s), 0) - np.maximum(ve(p_base, s), 0)


def escenarios(cifras: CifrasCE, base: Supuestos) -> list[tuple[str, str, Supuestos, Supuestos]]:
    """Los extremos de cada supuesto (PLAN.md §8.2 y D4), moviendo uno a la vez.

    Args:
        cifras: las cifras del censo, para los rangos de V5 y del trabajo no pagado.
        base: el escenario base, quizá deflactado; el deflactor se infiere de I.

    Returns:
        Una tupla por supuesto: nombre, rango, el escenario en el extremo bajo y en el alto.
    """
    defl = base.inversion / cifras.inversion
    return [
        (
            "I, inversión inicial",
            "0.5× a 2× la base",
            replace(base, inversion=base.inversion * 0.5),
            replace(base, inversion=base.inversion * 2),
        ),
        (
            "π, utilidad anual",
            "0.5× a 2× la base",
            replace(base, pi=base.pi * 0.5),
            replace(base, pi=base.pi * 2),
        ),
        ("r, tasa real", "4% a 15%", replace(base, tasa=0.04), replace(base, tasa=0.15)),
        (
            "n, horizonte",
            "3 a 7 años (p_n = p5^(n/5))",
            replace(base, horizonte=3),
            replace(base, horizonte=7),
        ),
        (
            "R, recuperación al cerrar",
            f"0 a {FRACCION_R_MAX:.0%} de I",
            base,
            replace(base, recuperacion=FRACCION_R_MAX * base.inversion),
        ),
        (
            "V5, valor residual",
            "0 a Q000A − 5·Q000B",
            base,
            replace(base, residual=cifras.residual_max * defl),
        ),
        (
            "Trabajo no pagado",
            "imputado (base) o no",
            base,
            replace(base, pi=cifras.excedente * defl),
        ),
    ]


def sensibilidad(cifras: CifrasCE, base: Supuestos) -> pd.DataFrame:
    """Cómo cambia t* (expresado como supervivencia a 5 años) al mover un supuesto a la vez.

    Rangos de PLAN.md §8.2 y D4 (`escenarios`). Una fila por supuesto, con t* cuando el supuesto
    está en el extremo bajo y en el alto de su rango, ordenadas de mayor a menor efecto.
    """
    filas = escenarios(cifras, base)
    t_base = umbral_en_p5(base)
    out = pd.DataFrame(
        [
            {
                "supuesto": nombre,
                "rango": rango,
                "t_extremo_bajo": umbral_en_p5(bajo),
                "t_extremo_alto": umbral_en_p5(alto),
            }
            for nombre, rango, bajo, alto in filas
        ]
    )
    out["t_base"] = t_base
    out["efecto"] = (out["t_extremo_alto"] - out["t_extremo_bajo"]).abs()
    return out.sort_values("efecto", ascending=False, ignore_index=True)


def ve_horizonte(p5, s: Supuestos = PRELIMINARES_CE2019):
    """VE con una supervivencia a 5 años `p5`, pasada al horizonte de `s` con p_n = p5^(n/5) (§8.2)."""
    return ve(np.asarray(p5, dtype=float) ** (s.horizonte / config.HORIZONTE_ANIOS), s)


def tornado_ve(p5: float, cifras: CifrasCE, base: Supuestos) -> pd.DataFrame:
    """VE de abrir con supervivencia `p5` (por ejemplo, la del top 10%) en los extremos de cada supuesto.

    Es el tornado de la §12.3: una fila por supuesto, ordenadas de mayor a menor efecto.
    """
    out = pd.DataFrame(
        [
            {
                "supuesto": nombre,
                "rango": rango,
                "ve_extremo_bajo": float(ve_horizonte(p5, bajo)),
                "ve_extremo_alto": float(ve_horizonte(p5, alto)),
            }
            for nombre, rango, bajo, alto in escenarios(cifras, base)
        ]
    )
    out["ve_base"] = float(ve_horizonte(p5, base))
    out["efecto"] = (out["ve_extremo_alto"] - out["ve_extremo_bajo"]).abs()
    return out.sort_values("efecto", ascending=False, ignore_index=True)


def estado_resultados(y, p, umbral_p: float, s: Supuestos = PRELIMINARES_CE2019) -> pd.DataFrame:
    """La matriz de confusión como estado de resultados (§8.2): se abre si p ≥ `umbral_p`.

    Abrir y sobrevivir (TP) vale G + V5 − I; abrir y cerrar (FP), R − I; no abrir (FN y TN), 0.
    El costo de oportunidad de los FN y la pérdida evitada de los TN se reportan aparte, sin
    sumarlos, para no contarlos dos veces.

    Returns:
        Una fila por celda: casos, valor por caso y total, en pesos.
    """
    y, abrir = np.asarray(y).astype(int), np.asarray(p) >= umbral_p
    gana, pierde = s.g + s.residual - s.inversion, s.recuperacion - s.inversion
    celdas = [
        ("TP", "abrir y sobrevive", abrir & (y == 1), gana, "suma"),
        ("FP", "abrir y cierra", abrir & (y == 0), pierde, "suma"),
        (
            "FN",
            "no abrir y habría sobrevivido",
            ~abrir & (y == 1),
            gana,
            "costo de oportunidad (aparte)",
        ),
        ("TN", "no abrir y habría cerrado", ~abrir & (y == 0), -pierde, "pérdida evitada (aparte)"),
    ]
    out = pd.DataFrame(
        [
            {"celda": c, "que": q, "casos": int(m.sum()), "valor_por_caso": v, "cuenta": cuenta}
            for c, q, m, v, cuenta in celdas
        ]
    )
    out["total"] = out["casos"] * out["valor_por_caso"] + 0.0  # + 0.0: sin "-0" sin casos
    return out


def curva_beneficio(y, p, s: Supuestos = PRELIMINARES_CE2019) -> pd.DataFrame:
    """Beneficio de abrir en los k mejores puntos según p, para k = 1, …, n (§12.3).

    Returns:
        `k`, `fraccion` (k / n), `p_min` (la p del k-ésimo), `beneficio` (la suma de
        y·(G + V5 − R) − (I − R) de los k) y `beneficio_medio` (por punto abierto). Su máximo
        es solo descriptivo (preregistro §1).
    """
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    orden = np.argsort(-p, kind="mergesort")
    valor = y[orden] * (s.g + s.residual - s.recuperacion) - (s.inversion - s.recuperacion)
    k = np.arange(1, len(y) + 1)
    beneficio = np.cumsum(valor)
    return pd.DataFrame(
        {
            "k": k,
            "fraccion": k / len(y),
            "p_min": p[orden],
            "beneficio": beneficio,
            "beneficio_medio": beneficio / k,
        }
    )


def umbrales_n2(base: Supuestos = PRELIMINARES_CE2019) -> dict[str, float]:
    """Umbrales del criterio N2 (D18): t* en los escenarios desfavorables ya fijados en D3 y D4.

    N2 pide que abrir en el top 10% siga conviniendo si la tasa o el horizonte resultan peores que
    en la base: el mínimo es p̄_top 10 > t* con r = 15% real; la meta, p̄_top 10 > t* con n = 3
    años, expresado como supervivencia a 5 años (`umbral_en_p5`) para compararlo con la etiqueta.

    Returns:
        `{"minimo": ..., "meta": ...}`.
    """
    return {
        "minimo": umbral_en_p5(replace(base, tasa=TASA_DESFAVORABLE)),
        "meta": umbral_en_p5(replace(base, horizonte=HORIZONTE_DESFAVORABLE)),
    }


def malla_ve(p, base: Supuestos, escalas: tuple[float, ...] = ESCALAS_MALLA) -> pd.DataFrame:
    """VE con probabilidad p en la malla de escalas de I (filas) y de G (columnas).

    Es el mapa de calor descriptivo de la §12.3 (D18), no un criterio de éxito.
    """
    valores = [
        [ve(p, replace(base, inversion=base.inversion * ei, pi=base.pi * eg)) for eg in escalas]
        for ei in escalas
    ]
    nombres = [f"{e:.2f}" for e in escalas]
    return pd.DataFrame(
        valores,
        index=pd.Index(nombres, name="escala_I"),
        columns=pd.Index(nombres, name="escala_G"),
    )


def por_alcaldia(ce: pd.DataFrame, nombres: dict[str, str] | None = None) -> pd.DataFrame:
    """π, I y t* por alcaldía, para ver qué tan heterogéneo es el cliente.

    Se usa el estrato de 0 a 10 cuando el censo lo publica. En las alcaldías donde el INEGI lo
    agrupó por confidencialidad (estrato 99), se usan todas las unidades de la clase, y se marca.
    Los cocientes `pi_rel` e `inversion_rel` son contra el estrato 0–10 de toda la CDMX.
    """
    ref = cifras_ce(ce)
    filas = []
    for mun in sorted(set(ce["municipio"]) - {TOTAL}):
        estratos = set(ce.loc[ce["municipio"] == mun, "estrato"])
        estrato = ESTRATO_0_10 if ESTRATO_0_10 in estratos else TOTAL
        c = cifras_ce(ce, mun, estrato)
        filas.append(
            {
                "cve_mun": mun,
                "alcaldia": (nombres or {}).get(mun, mun),
                "estrato": "0 a 10" if estrato == ESTRATO_0_10 else "todos (agrupado)",
                "unidades": c.unidades,
                "ingresos": c.ingresos,
                "pi": c.pi,
                "inversion": c.inversion,
                "t_estrella": umbral(Supuestos(pi=c.pi, inversion=c.inversion)),
                "pi_rel": c.pi / ref.pi,
                "inversion_rel": c.inversion / ref.inversion,
            }
        )
    return pd.DataFrame(filas)


# --- Poder estadístico del criterio N1 --------------------------------------------------------


def error_estandar_top(n: int, k: float = 0.10, p: float = 0.5) -> float:
    """Error estándar de p̄_top − p̄ cuando el top k es parte del test de tamaño n.

    p̄ = k·p̄_top + (1 − k)·p̄_resto, así que p̄_top − p̄ = (1 − k)(p̄_top − p̄_resto), y con
    varianza binomial p(1 − p) en ambos grupos:
    Var = (1 − k)²·p(1 − p)·(1/(k·n) + 1/((1 − k)·n)).
    p = 0.5 es el caso de máxima varianza, así que no hace falta conocer la tasa del test.
    """
    return float(np.sqrt((1 - k) ** 2 * p * (1 - p) * (1 / (k * n) + 1 / ((1 - k) * n))))


def _z_alfa(alfa: float, unilateral: bool) -> float:
    """Valor crítico normal de una prueba unilateral (z_{1−α}) o bilateral (z_{1−α/2})."""
    return float(stats.norm.ppf(1 - alfa if unilateral else 1 - alfa / 2))


def efecto_minimo_detectable(
    n: int,
    k: float = 0.10,
    p: float = 0.5,
    alfa: float = 0.05,
    poder: float = 0.80,
    unilateral: bool = False,
) -> float:
    """Diferencia mínima p̄_top − p̄ que la prueba detecta con el poder dado.

    N1 es unilateral desde D21 (la hipótesis es que el modelo es mejor que el azar). Supone
    muestreo independiente; el bootstrap por bloques ensancha el intervalo, así que el efecto
    mínimo real es mayor: esta cifra es una cota inferior.
    """
    z = _z_alfa(alfa, unilateral) + stats.norm.ppf(poder)
    return float(z * error_estandar_top(n, k, p))


def poder_para(
    delta: float,
    n: int,
    k: float = 0.10,
    p: float = 0.5,
    alfa: float = 0.05,
    unilateral: bool = False,
) -> float:
    """Poder de la prueba para detectar una diferencia p̄_top − p̄ igual a `delta`."""
    z = abs(delta) / error_estandar_top(n, k, p) - _z_alfa(alfa, unilateral)
    return float(stats.norm.cdf(z))


# --- Poder según qué tan bien ordene el modelo (simulación, D21) ------------------------------
#
# Modelo probit: el score del modelo es s ~ N(0, 1) y la probabilidad verdadera de sobrevivir es
# p = Φ(a + b·s). b fija qué tan bien ordena el modelo (su AUC) y a fija la tasa base. Es el caso
# más favorable (el score ordena según la p verdadera, sin ruido adicional) y con muestreo
# independiente: con bootstrap por bloques el poder real es menor.

_REJILLA = np.linspace(-9, 9, 6001)
"""Rejilla para integrar sobre s numéricamente (paso de 0.003)."""


def _a_probit(b: float, tasa: float) -> float:
    """El intercepto `a` tal que E[Φ(a + b·s)] = tasa (porque a + b·s + ε ~ N(a, 1 + b²))."""
    return float(stats.norm.ppf(tasa) * np.sqrt(1 + b * b))


def auc_probit(b: float, tasa: float = 0.5) -> float:
    """AUC del score s para distinguir a las que sobreviven, en el modelo probit.

    AUC = P(s₁ > s₀) = ∫ f₁(s)·F₀(s) ds, con f₁ la densidad de s entre las que sobreviven y F₀ la
    distribución acumulada de s entre las que cierran. Se integra en `_REJILLA`.
    """
    s = _REJILLA
    p = stats.norm.cdf(_a_probit(b, tasa) + b * s)
    phi = stats.norm.pdf(s)
    f1 = phi * p / np.trapezoid(phi * p, s)
    f0 = phi * (1 - p) / np.trapezoid(phi * (1 - p), s)
    F0 = np.concatenate([[0.0], np.cumsum((f0[1:] + f0[:-1]) / 2 * np.diff(s))])
    return float(np.trapezoid(f1 * F0, s))


def b_para_auc(auc: float, tasa: float = 0.5) -> float:
    """El b del modelo probit que da el AUC pedido (entre 0.5 y 0.95)."""
    if np.isclose(auc, 0.5):
        return 0.0
    return float(optimize.brentq(lambda b: auc_probit(b, tasa) - auc, 1e-6, 10))


def mejora_top(auc: float, k: float = 0.10, tasa: float = 0.5) -> float:
    """p̄_top k − p̄ en la población, para un modelo con ese AUC: el efecto que N1 trata de ver."""
    b = b_para_auc(auc, tasa)
    s = _REJILLA
    p = stats.norm.cdf(_a_probit(b, tasa) + b * s)
    phi = stats.norm.pdf(s)
    arriba = s >= stats.norm.ppf(1 - k)
    p_top = np.trapezoid((phi * p)[arriba], s[arriba]) / np.trapezoid(phi[arriba], s[arriba])
    return float(p_top - np.trapezoid(phi * p, s))


def simular_poder(
    auc: float,
    n: int,
    k: float = 0.10,
    tasa: float = 0.5,
    alfa: float = 0.05,
    reps: int = 2000,
    semilla: int = config.SEMILLA,
) -> dict[str, float]:
    """Poder de tres pruebas de "el modelo es mejor que el azar", simulado con el modelo probit.

    - `n1_bilateral`: N1 como estaba antes de D21 (p̄_top k − p̄, prueba z bilateral);
    - `n1_unilateral`: N1 desde D21 (la misma prueba, unilateral);
    - `t0_orden`: T0, el AUC del modelo > 0.5 con todo el test (Mann-Whitney unilateral).

    Args:
        auc: qué tan bien ordena el modelo.
        n: tamaño de la muestra evaluada (test o predicciones fuera de fold).
        k: fracción del top.
        tasa: supervivencia media. Con 0.5 el notebook `01` no depende de la etiqueta.
        alfa: nivel de cada prueba.
        reps: muestras simuladas.
        semilla: para que el resultado sea reproducible.
    """
    rng = np.random.default_rng(semilla)
    b = b_para_auc(auc, tasa)
    s = rng.standard_normal((reps, n))
    y = rng.random((reps, n)) < stats.norm.cdf(_a_probit(b, tasa) + b * s)
    m = round(k * n)
    orden = np.argsort(-s, axis=1)
    y_top = np.take_along_axis(y, orden[:, :m], axis=1).mean(axis=1)
    y_media = y.mean(axis=1)
    ee = np.sqrt((1 - k) ** 2 * y_media * (1 - y_media) * (1 / m + 1 / (n - m)))
    z_top = np.divide(y_top - y_media, ee, out=np.zeros(reps), where=ee > 0)
    n1 = y.sum(axis=1)
    n0 = n - n1
    rangos = stats.rankdata(s, axis=1)
    u = (rangos * y).sum(axis=1) - n1 * (n1 + 1) / 2
    ee_u = np.sqrt(n1 * n0 * (n + 1) / 12)
    z_auc = np.divide(u - n1 * n0 / 2, ee_u, out=np.zeros(reps), where=ee_u > 0)
    return {
        "n1_bilateral": float(np.mean(z_top > _z_alfa(alfa, unilateral=False))),
        "n1_unilateral": float(np.mean(z_top > _z_alfa(alfa, unilateral=True))),
        "t0_orden": float(np.mean(z_auc > _z_alfa(alfa, unilateral=True))),
    }
