"""Partición espacial de la cohorte A y candados del test (PLAN.md §1.4 regla 2, §9.1 y §11.1).

Uso, al empezar la Fase 2:

    just sellar                # o, en Python: resumen = sellar(cohorte)
    train = cargar_train()                       # todo lo demás trabaja con esto

- Los bloques son un K-Means con K = 60 sobre las coordenadas de toda la cohorte, en metros
  (EPSG:6372), con la `SEMILLA`. Sus centroides se guardan en `data/manual/bloques.csv`, que sí se
  sube, para que el test sea el mismo en cualquier máquina.
- Se eligen 12 bloques de test al azar. Regla fijada de antemano: el test tiene entre 15% y 25% de
  las cafeterías y una tasa de cierre a ±5 puntos de la global. Si no se cumple, se prueba con la
  semilla siguiente, y todas las semillas probadas quedan anotadas. Por D22, la regla de cierre se
  exige con las cuatro etiquetas candidatas a la vez: el test no depende de cuál elija el Gate 0.
- Banda: se quitan del entrenamiento las cafeterías a menos de 1 km de una de test; si eso quita
  más de 25% del entrenamiento, la banda baja a 500 m.
- El test solo se lee con `cargar_test()`, que exige el tag `modelo-congelado` y que el SHA-256 de
  `models/modelo_final.joblib` coincida con el registrado en `preregistro.md` §13.
- Sus variables las escribe `sellar_variables()` (`just sellar-variables`, Fase 3) con el mismo
  código que las del entrenamiento (`matriz.construir`), sin mostrarlas. Solo se leen con
  `cargar_x_test()`, con el mismo candado que `cargar_test()`.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.model_selection import GroupKFold

from cafes import archivos, config, geo

K_BLOQUES = 60
N_BLOQUES_TEST = 12
FRACCION_TEST = (0.15, 0.25)
TOLERANCIA_CIERRE = 0.05
"""El cierre del test debe quedar a ±5 puntos del cierre global."""

BANDA_M = 1000.0
BANDA_RESPALDO_M = 500.0
MAX_QUITADO = 0.25
"""Si la banda de 1 km quita más que esto del entrenamiento, se usa la de 500 m."""

MIN_FRACCION_FOLD = 0.60
"""CV (§11.1): si la banda deja menos que esto del entrenamiento de un fold, ahí baja a 500 m."""

MAX_SEMILLAS = 100

ETIQUETAS_CANDIDATAS = ["y_id", "y_enlace_rs", "y_enlace_rc", "y_sitio"]
"""D22: el test se elige para que cumpla la regla con las cuatro, antes de que el Gate 0 elija una."""
EPSG_METROS = geo.EPSG_METROS

RUTA_BLOQUES = config.MANUAL / "bloques.csv"
RUTA_SEMILLAS = config.MANUAL / "bloques_semillas.csv"
RUTA_TRAIN = config.PROCESSED / "cohorte_a_train.parquet"
RUTA_TEST = config.PROCESSED / "test_sellado.parquet"
RUTA_X_TRAIN = config.PROCESSED / "X_a_train.parquet"
RUTA_X_TEST = config.PROCESSED / "X_a_test.parquet"
RUTA_RESUMEN_X_TEST = config.TABLAS / "x_test_resumen.json"
RUTA_MODELO = config.MODELS / "modelo_final.joblib"
TAG_MODELO = "modelo-congelado"

a_metros = geo.a_metros  # se movió a geo.py; se conserva el nombre para no romper llamadas


def crear_bloques(lat, lon, k: int = K_BLOQUES, semilla: int = config.SEMILLA) -> pd.DataFrame:
    """Centroides de los `k` bloques espaciales (K-Means en metros, con la semilla).

    Returns:
        Columnas `bloque` (0 a k − 1), `x` e `y` (metros, EPSG:6372).
    """
    km = KMeans(n_clusters=k, n_init=10, random_state=semilla).fit(a_metros(lat, lon))
    c = km.cluster_centers_
    return pd.DataFrame({"bloque": np.arange(k), "x": c[:, 0], "y": c[:, 1]})


def asignar_bloques(lat, lon, centroides: pd.DataFrame) -> np.ndarray:
    """El bloque de cada punto: el del centroide más cercano."""
    xy = a_metros(lat, lon)
    c = centroides[["x", "y"]].to_numpy()
    d2 = ((xy[:, None, :] - c[None, :, :]) ** 2).sum(axis=2)
    return centroides["bloque"].to_numpy()[d2.argmin(axis=1)]


def elegir_test(
    bloque: np.ndarray,
    etiquetas,
    k: int = K_BLOQUES,
    n_test: int = N_BLOQUES_TEST,
    semilla: int = config.SEMILLA,
) -> tuple[list[int], pd.DataFrame]:
    """Elige los bloques de test con la regla fijada de antemano, probando semillas en orden.

    La regla se exige **a la vez para todas las etiquetas dadas** (D22): con las cuatro candidatas
    del Gate 0, el test sirve con cualquiera que resulte la principal y nunca se vuelve a elegir.

    Args:
        bloque: el bloque de cada cafetería.
        etiquetas: una columna por etiqueta (1 = sobrevivió, 0 = cerró), o un solo arreglo.
        k: número de bloques.
        n_test: cuántos bloques van al test.
        semilla: la primera semilla que se prueba; después, la siguiente, y así.

    Returns:
        Los bloques de test (ordenados) y una fila por semilla probada, con el cierre del test y el
        global de cada etiqueta y si cumplió.

    Raises:
        RuntimeError: si ninguna de `MAX_SEMILLAS` semillas cumple la regla.
    """
    bloque = np.asarray(bloque)
    et = etiquetas if isinstance(etiquetas, pd.DataFrame) else pd.DataFrame({"y": etiquetas})
    cierre_global = 1 - et.astype(float).mean()
    intentos = []
    for s in range(semilla, semilla + MAX_SEMILLAS):
        test = sorted(np.random.default_rng(s).choice(k, size=n_test, replace=False).tolist())
        es_test = np.isin(bloque, test)
        frac = es_test.mean()
        cierre_test = 1 - et[es_test].astype(float).mean()
        dif = (cierre_test - cierre_global).abs().max()
        cumple = bool(FRACCION_TEST[0] <= frac <= FRACCION_TEST[1] and dif <= TOLERANCIA_CIERRE)
        fila = {"semilla": s, "bloques_test": " ".join(map(str, test)), "fraccion_test": frac}
        for c in et.columns:
            fila[f"cierre_test_{c}"] = cierre_test[c]
            fila[f"cierre_global_{c}"] = cierre_global[c]
        intentos.append({**fila, "max_diferencia": dif, "cumple": cumple})
        if cumple:
            return test, pd.DataFrame(intentos)
    raise RuntimeError(f"Ninguna de {MAX_SEMILLAS} semillas cumple la regla del test")


def cerca_de(lat, lon, lat_ref, lon_ref, radio_m: float) -> np.ndarray:
    """Indica qué puntos están a menos de `radio_m` de algún punto de referencia."""
    if len(lat_ref) == 0:
        return np.zeros(len(lat), dtype=bool)
    tree = geo.arbol(lat_ref, lon_ref)
    consulta = np.radians(np.column_stack([lat, lon]))
    n = tree.query_radius(consulta, r=radio_m / geo.RADIO_TIERRA_M, count_only=True)
    return n > 0


def aplicar_banda(lat, lon, es_test: np.ndarray) -> tuple[np.ndarray, float]:
    """Cafeterías de entrenamiento que se quitan por estar cerca del test, y el radio usado.

    Returns:
        Una máscara (True = se quita; nunca marca una de test) y el radio en metros.
    """
    lat, lon, es_test = np.asarray(lat), np.asarray(lon), np.asarray(es_test)
    for radio in (BANDA_M, BANDA_RESPALDO_M):
        quitar = ~es_test & cerca_de(lat, lon, lat[es_test], lon[es_test], radio)
        if quitar.sum() / (~es_test).sum() <= MAX_QUITADO or radio == BANDA_RESPALDO_M:
            return quitar, radio
    raise AssertionError("inalcanzable")


def sellar(
    cohorte: pd.DataFrame,
    etiquetas: list[str] = ETIQUETAS_CANDIDATAS,
    ruta_bloques: Path = RUTA_BLOQUES,
    ruta_semillas: Path = RUTA_SEMILLAS,
    ruta_train: Path = RUTA_TRAIN,
    ruta_test: Path = RUTA_TEST,
) -> dict:
    """Parte la cohorte en entrenamiento y test sellado, y escribe los archivos de la §9.1.

    La primera vez crea los bloques, elige el test y escribe `bloques.csv` y `bloques_semillas.csv`.
    Si `bloques.csv` ya existe, **usa sus centroides y sus bloques de test** sin volver a ajustar
    nada: así el test es el mismo en cualquier máquina, aunque el K-Means diera decimales
    distintos, y nunca cambia en silencio.

    Args:
        cohorte: la cohorte A completa, con `id`, `lat`, `lon` y las etiquetas.
        etiquetas: las columnas con las que se exige la regla del test (D22: las cuatro
            candidatas del Gate 0, así el test no depende de cuál gane).
        ruta_bloques: centroides y bloques de test (`data/manual/bloques.csv`, se sube).
        ruta_semillas: las semillas probadas para elegir el test (se sube).
        ruta_train: el entrenamiento sin el test ni la banda.
        ruta_test: el test sellado; solo lo abre `cargar_test()`.

    Returns:
        Tamaños, radio de la banda, fracción y cierre del test, y las semillas probadas.
    """
    lat, lon = cohorte["lat"].to_numpy(), cohorte["lon"].to_numpy()
    if ruta_bloques.exists():
        tabla = pd.read_csv(ruta_bloques)
        centroides = tabla[["bloque", "x", "y"]]
        test = sorted(tabla.loc[tabla["es_test"], "bloque"].tolist())
        intentos = pd.read_csv(ruta_semillas)
        bloque = asignar_bloques(lat, lon, centroides)
    else:
        centroides = crear_bloques(lat, lon)
        bloque = asignar_bloques(lat, lon, centroides)
        test, intentos = elegir_test(bloque, cohorte[etiquetas].reset_index(drop=True))
        tabla = centroides.assign(es_test=centroides["bloque"].isin(test))
        archivos.escribir_o_verificar(tabla, ruta_bloques, float_format="%.3f")
        archivos.escribir_o_verificar(intentos, ruta_semillas, float_format="%.6f")
    es_test = np.isin(bloque, test)
    quitar, radio = aplicar_banda(lat, lon, es_test)
    con_bloque = cohorte.assign(bloque=bloque)
    con_bloque[~es_test & ~quitar].to_parquet(ruta_train, index=False)
    con_bloque[es_test].to_parquet(ruta_test, index=False)
    return {
        "etiquetas": etiquetas,
        "n_cohorte": len(cohorte),
        "n_test": int(es_test.sum()),
        "n_banda": int(quitar.sum()),
        "n_train": int((~es_test & ~quitar).sum()),
        "radio_banda_m": radio,
        "fraccion_test": float(es_test.mean()),
        "cierre_test": (1 - cohorte.loc[es_test, etiquetas].mean()).round(4).to_dict(),
        "cierre_global": (1 - cohorte[etiquetas].mean()).round(4).to_dict(),
        "bloques_test": test,
        "semillas_probadas": intentos["semilla"].tolist(),
    }


def cargar_train(ruta: Path = RUTA_TRAIN) -> pd.DataFrame:
    """El entrenamiento (sin el test ni la banda). Desde la Fase 2, todo el trabajo usa esto."""
    if not ruta.exists():
        raise FileNotFoundError("Falta cohorte_a_train.parquet: primero se sella el test (§9.1)")
    return pd.read_parquet(ruta)


def _tag_existe(tag: str) -> bool:
    """Indica si el repositorio tiene el tag."""
    r = subprocess.run(
        ["git", "tag", "--list", tag], cwd=config.RAIZ, capture_output=True, text=True, check=False
    )
    return r.stdout.strip() == tag


def hash_registrado(ruta: Path = config.RAIZ / "preregistro.md") -> str | None:
    """El SHA-256 del modelo congelado que quedó escrito en `preregistro.md` §13, o None."""
    m = re.search(
        r"SHA-256 de `models/modelo_final\.joblib`:\*\*\s*`([0-9a-f]{64})`",
        ruta.read_text(encoding="utf-8"),
    )
    return m.group(1) if m else None


def _exigir_modelo_congelado(ruta_modelo: Path, ruta_preregistro: Path) -> None:
    """El candado del test (PLAN.md §1.4, regla 2): falla salvo que el modelo ya esté congelado.

    Raises:
        PermissionError: si no existe el tag `modelo-congelado`, si falta el modelo o si su
            SHA-256 no coincide con el de `preregistro.md` §13.
    """
    if not _tag_existe(TAG_MODELO):
        raise PermissionError(f"El test sigue sellado: falta el tag `{TAG_MODELO}`")
    registrado = hash_registrado(ruta_preregistro)
    if registrado is None or not ruta_modelo.exists():
        raise PermissionError(
            "El test sigue sellado: falta el modelo o su SHA-256 en el preregistro"
        )
    if hashlib.sha256(ruta_modelo.read_bytes()).hexdigest() != registrado:
        raise PermissionError("El test sigue sellado: el modelo no es el que quedó congelado")


RUTA_REGISTRO = config.TABLAS / "registro_test.csv"
"""Cada apertura del test (PLAN.md §12.1): fecha, SHA-256 del modelo y motivo."""

RUTA_COMPLETA = config.PROCESSED / "cohorte_a_completa.parquet"


def _exigir_apertura(ruta_registro: Path, ruta_preregistro: Path) -> None:
    """La otra mitad del candado: la apertura quedó registrada con el modelo congelado de hoy.

    Raises:
        PermissionError: si no hay una apertura registrada (`just evaluar-test`) con el SHA-256
            del modelo que está en el preregistro.
    """
    registrado = hash_registrado(ruta_preregistro)
    if registrado not in set(aperturas(ruta_registro)["sha256_modelo"]):
        raise PermissionError(
            "El test sigue sellado: su apertura no está registrada con este modelo (just evaluar-test)"
        )


def cargar_test(
    ruta: Path = RUTA_TEST,
    ruta_modelo: Path = RUTA_MODELO,
    ruta_preregistro: Path = config.RAIZ / "preregistro.md",
    ruta_registro: Path = RUTA_REGISTRO,
) -> pd.DataFrame:
    """Abre el test sellado (PLAN.md §1.4, regla 2): con el modelo congelado y la apertura registrada.

    Raises:
        PermissionError: ver `_exigir_modelo_congelado` y `_exigir_apertura`.
    """
    _exigir_modelo_congelado(ruta_modelo, ruta_preregistro)
    _exigir_apertura(ruta_registro, ruta_preregistro)
    return pd.read_parquet(ruta)


def cargar_x_test(
    ruta: Path = RUTA_X_TEST,
    ruta_modelo: Path = RUTA_MODELO,
    ruta_preregistro: Path = config.RAIZ / "preregistro.md",
    ruta_registro: Path = RUTA_REGISTRO,
) -> pd.DataFrame:
    """Abre la X del test (la de `sellar_variables`), con el mismo candado que `cargar_test`.

    Raises:
        PermissionError: ver `_exigir_modelo_congelado` y `_exigir_apertura`.
    """
    _exigir_modelo_congelado(ruta_modelo, ruta_preregistro)
    _exigir_apertura(ruta_registro, ruta_preregistro)
    return pd.read_parquet(ruta)


def cargar_banda(
    ruta: Path = RUTA_COMPLETA,
    ruta_train: Path = RUTA_TRAIN,
    ruta_test: Path = RUTA_TEST,
    ruta_bloques: Path = RUTA_BLOQUES,
    ruta_modelo: Path = RUTA_MODELO,
    ruta_preregistro: Path = config.RAIZ / "preregistro.md",
    ruta_registro: Path = RUTA_REGISTRO,
) -> pd.DataFrame:
    """Las cafeterías de la banda (ni entrenamiento ni test), para el modelo de despliegue (D14).

    Tienen el mismo candado que el test: solo se usan después de abrirlo, para reentrenar con
    **toda** la cohorte A.

    Returns:
        Sus filas de la cohorte completa, con su `bloque` (el centroide más cercano).

    Raises:
        PermissionError: ver `_exigir_modelo_congelado` y `_exigir_apertura`.
    """
    _exigir_modelo_congelado(ruta_modelo, ruta_preregistro)
    _exigir_apertura(ruta_registro, ruta_preregistro)
    completa = pd.read_parquet(ruta)
    fuera = set(pd.read_parquet(ruta_train, columns=["id"])["id"]) | set(
        pd.read_parquet(ruta_test, columns=["id"])["id"]
    )
    banda = completa[~completa["id"].isin(fuera)].reset_index(drop=True)
    banda["bloque"] = asignar_bloques(banda["lat"], banda["lon"], pd.read_csv(ruta_bloques))
    return banda


def aperturas(ruta: Path = RUTA_REGISTRO) -> pd.DataFrame:
    """Las aperturas registradas del test (vacío si nunca se abrió)."""
    if not ruta.exists():
        return pd.DataFrame(columns=["fecha", "sha256_modelo", "motivo"])
    return pd.read_csv(ruta, dtype=str)


def registrar_apertura(
    forzar: bool = False,
    motivo: str = "evaluación final (§12.1)",
    ruta: Path = RUTA_REGISTRO,
    ruta_modelo: Path = RUTA_MODELO,
    ruta_preregistro: Path = config.RAIZ / "preregistro.md",
) -> pd.DataFrame:
    """Anota la apertura del test, la primera vez. Después se niega, salvo con `forzar`.

    Raises:
        PermissionError: si el modelo no está congelado (`_exigir_modelo_congelado`) o si el test
            ya se abrió y no se pidió `forzar`.
    """
    _exigir_modelo_congelado(ruta_modelo, ruta_preregistro)
    previas = aperturas(ruta)
    if len(previas) and not forzar:
        raise PermissionError(
            f"El test ya se abrió el {previas['fecha'].iloc[0]}; para volver a abrirlo usa --forzar "
            "(queda registrado y lo que salga se reporta como exploratorio)"
        )
    fila = pd.DataFrame(
        [
            {
                "fecha": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                "sha256_modelo": hash_registrado(ruta_preregistro),
                "motivo": motivo if not len(previas) else f"forzada: {motivo}",
            }
        ]
    )
    out = pd.concat([previas, fila], ignore_index=True)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(ruta, index=False)
    return out


def sellar_variables(
    ruta_test: Path = RUTA_TEST,
    ruta_x: Path = RUTA_X_TEST,
    ruta_resumen: Path = RUTA_RESUMEN_X_TEST,
    ctx=None,
) -> dict:
    """Escribe la X del test con el mismo código que la del entrenamiento, sin mostrarla (§10.5).

    Es, con `cargar_test()`, la única función de `src/` que lee el test sellado. Construye su X con
    `matriz.construir` y el contexto de la cohorte A, la guarda en `X_a_test.parquet` y no
    devuelve datos: solo cuántas filas tiene, sus columnas y el SHA-256 del archivo, que también
    quedan en `reports/tablas/x_test_resumen.json` (se sube, para ver si la X del test cambia).

    Args:
        ruta_test: el test sellado.
        ruta_x: dónde se escribe su X.
        ruta_resumen: dónde se escribe el resumen (filas, columnas y SHA-256).
        ctx: un `matriz.Contexto` ya armado; si falta, se arma con `matriz.contexto_a()`.
    """
    from cafes import (
        matriz,
    )  # aquí: matriz carga geopandas y los universos, y no siempre hace falta

    X = matriz.construir(pd.read_parquet(ruta_test), ctx or matriz.contexto_a())
    matriz.verificar_columnas(X)
    ruta_x.parent.mkdir(parents=True, exist_ok=True)
    X.to_parquet(ruta_x, index=False)
    resumen = {
        "filas": len(X),
        "columnas": list(X.columns),
        "sha256_x_test": hashlib.sha256(ruta_x.read_bytes()).hexdigest(),
    }
    ruta_resumen.parent.mkdir(parents=True, exist_ok=True)
    ruta_resumen.write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return resumen


class GroupKFoldConBanda:
    """Validación cruzada por bloques que quita del entrenamiento lo que está cerca de la validación.

    En cada fold se quitan del entrenamiento las cafeterías a menos de `banda_m` de alguna de
    validación. Si eso deja menos de `MIN_FRACCION_FOLD` del entrenamiento del fold, en ese fold la
    banda baja a `BANDA_RESPALDO_M` (§11.1). Los folds se fijan con la `SEMILLA`, así que son los
    mismos para todos los modelos. Es compatible con `cv=` de scikit-learn.

    Attributes:
        tamanos_: después de `split`, una fila por fold con sus tamaños y el radio usado.
    """

    def __init__(
        self, lat, lon, n_splits: int = 5, banda_m: float = BANDA_M, semilla: int = config.SEMILLA
    ):
        """Guarda las coordenadas del entrenamiento (en el mismo orden que X) y los parámetros."""
        self.lat, self.lon = np.asarray(lat, dtype=float), np.asarray(lon, dtype=float)
        self.n_splits, self.banda_m, self.semilla = n_splits, banda_m, semilla
        self.tamanos_: list[dict] = []

    def get_n_splits(self, X=None, y=None, groups=None) -> int:  # noqa: N803 (firma de scikit-learn)
        """Número de folds."""
        return self.n_splits

    def split(self, X, y=None, groups=None):  # noqa: N803 (firma de scikit-learn)
        """Genera (índices de entrenamiento, índices de validación) para cada fold.

        Args:
            X: los datos, en el mismo orden que las coordenadas del constructor.
            y: no se usa.
            groups: el bloque de cada fila (obligatorio).
        """
        if groups is None:
            raise ValueError("GroupKFoldConBanda necesita groups (el bloque de cada cafetería)")
        if len(X) != len(self.lat):
            raise ValueError("X y las coordenadas no tienen el mismo número de filas")
        gkf = GroupKFold(n_splits=self.n_splits, shuffle=True, random_state=self.semilla)
        self.tamanos_ = []
        for i, (tr, va) in enumerate(gkf.split(X, y, groups)):
            for radio in (self.banda_m, BANDA_RESPALDO_M):
                cerca = cerca_de(self.lat[tr], self.lon[tr], self.lat[va], self.lon[va], radio)
                if (~cerca).mean() >= MIN_FRACCION_FOLD or radio == BANDA_RESPALDO_M:
                    break
            self.tamanos_.append(
                {
                    "fold": i,
                    "n_validacion": len(va),
                    "n_entrenamiento": int((~cerca).sum()),
                    "n_banda": int(cerca.sum()),
                    "radio_m": radio,
                }
            )
            yield tr[~cerca], va


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de `python -m cafes.particion` (`just sellar`, `just sellar-variables` y `just evaluar-test`).

    Sin opciones, lee `cohorte_a_completa.parquet` (el único lugar de `src/`, además del notebook
    `02`, que lo lee), sella el test y escribe `reports/tablas/particion_resumen.json`. Con
    `--variables`, escribe la X del test (`sellar_variables`) e imprime solo su resumen. Con
    `--abrir-test`, registra la apertura del test (`registrar_apertura`; con `--forzar`, otra vez).
    """
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--variables", action="store_true", help="escribe la X del test sin mostrarla")
    p.add_argument(
        "--abrir-test", action="store_true", help="registra la apertura del test (§12.1)"
    )
    p.add_argument("--forzar", action="store_true", help="con --abrir-test: abrirlo otra vez")
    a = p.parse_args(argv)
    if a.variables:
        print(json.dumps(sellar_variables(), indent=2, ensure_ascii=False))
        return 0
    if a.abrir_test:
        try:
            print(registrar_apertura(forzar=a.forzar).to_string(index=False))
        except PermissionError as e:
            print(e)
            return 1
        return 0
    ruta = config.PROCESSED / "cohorte_a_completa.parquet"
    if not ruta.exists():
        print("Falta cohorte_a_completa.parquet: corre antes el notebook 02.")
        return 1
    resumen = sellar(pd.read_parquet(ruta))
    resumen["sha256_cohorte"] = hashlib.sha256(ruta.read_bytes()).hexdigest()
    resumen["sha256_bloques"] = hashlib.sha256(RUTA_BLOQUES.read_bytes()).hexdigest()
    salida = config.TABLAS / "particion_resumen.json"
    salida.write_text(json.dumps(resumen, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
