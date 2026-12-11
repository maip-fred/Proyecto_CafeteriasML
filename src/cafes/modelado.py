"""El flujo del notebook `05_modelado` (PLAN.md §11): lo que rodea a `modelos.seleccionar()`.

- `datos()`: el entrenamiento (X, etiqueta congelada, coordenadas y bloques) como `modelos.Datos`.
- `cafes_t0_ubicacion()` y `score_b2b_oof()`: la X de ubicación de **todas** las cafeterías fijas
  de t0 y la probabilidad fuera de fold de "aquí hay una cadena" (B2b, §11.2).
- `estimador_fijo()`: el modelo elegido **sin entrenar**, con sus hiperparámetros congelados. Lo
  usan la importancia por permutación en CV, el modelo de despliegue (§12.11) y los remuestreos de
  la ficha (§13.3), para que todos sean el mismo modelo.
- `guardar_modelo()`: escribe `models/modelo_final.joblib`, salvo que ya haya uno congelado.
- `clave_experimento()` y `en_cache()`: la CV anidada tarda horas; su resultado se guarda en
  `data/interim/cache/`, y los estudios de Optuna en `reports/optuna/<clave>/`, con una clave que
  cambia si cambian los datos, la etiqueta, las variables, los ajustes, la semilla o el código.
"""

import hashlib
import inspect
import json
from collections.abc import Callable
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import optuna
import pandas as pd
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from cafes import (
    baselines,
    cohortes,
    config,
    evaluacion,
    graficas,
    malla,
    matriz,
    modelos,
    particion,
    pipeline,
    preregistro,
    seleccion,
)

RUTA_OPTUNA = config.REPORTS / "optuna"
"""Los estudios de Optuna (§11.4); si existen, se cargan sin volver a optimizar."""

RUTA_CAFES_T0 = config.PROCESSED / "cafes_t0_ubicacion.parquet"
"""X de ubicación de las cafeterías fijas de t0, con `es_cadena` y `bloque` (no se sube)."""

RUTA_CACHE = config.INTERIM / "cache"

REPETICIONES_PERMUTACION = 10

CODIGO_CONGELADO = "117b26508914f3da3901cdf9c85dcc2d7c5acfb11d70fb12ca8b31376fadd020"
"""La huella de los módulos completos del modelado en el tag `modelo-congelado`. Es parte de la clave
de los estudios publicados en `reports/optuna/`."""

CODIGO_DECISIVO = "aba97c8c8614c633e2f9f70aaa5a997bddb30e98ff4122d0dc278cfd8163c3b5"
"""La huella, en ese mismo tag, de solo el código que decide el modelo (`codigo_decisivo()`)."""


def datos(
    y: str,
    vars_modelo: list[str],
    ruta_train: Path = particion.RUTA_TRAIN,
    ruta_x: Path = particion.RUTA_X_TRAIN,
) -> modelos.Datos:
    """El entrenamiento con la etiqueta `y` (1 = sobrevivió).

    Raises:
        ValueError: si la X y la cohorte no tienen los mismos `id` en el mismo orden, o si la
            etiqueta tiene vacíos.
    """
    train = particion.cargar_train(ruta_train)
    X = pd.read_parquet(ruta_x)
    if X["id"].tolist() != train["id"].tolist():
        raise ValueError("La X y la cohorte de entrenamiento no tienen los mismos id en orden")
    if train[y].isna().any():
        raise ValueError(f"{y} tiene vacíos en el entrenamiento")
    return modelos.Datos(
        X=X,
        y=train[y].astype(int).to_numpy(),
        lat=train["lat"].to_numpy(),
        lon=train["lon"].to_numpy(),
        bloque=train["bloque"].to_numpy(),
        vars_modelo=list(vars_modelo),
    )


# --- B2b -------------------------------------------------------------------------------------


def cafes_t0_ubicacion(
    ctx: matriz.Contexto, ruta_bloques: Path = particion.RUTA_BLOQUES
) -> pd.DataFrame:
    """La X de ubicación de todas las cafeterías fijas de t0 (722515, de cadena o no).

    La alcaldía sale del polígono (`malla.alcaldias`), igual que en la malla. El bloque es el del
    centroide más cercano de `bloques.csv`, el mismo de la partición.

    Returns:
        Las columnas de `matriz.columnas(solo_ubicacion=True)`, más `es_cadena`, `bloque` y
        `bloque_test` (si su bloque es de test: esas nunca entrenan a B2b).
    """
    t0 = ctx.t0
    c = t0[(t0["codigo_act"] == cohortes.CLASE) & (t0["tipo_unidad"] == "Fijo")]
    puntos = c[["id", "lat", "lon"]].reset_index(drop=True)
    puntos["cve_mun"] = malla.alcaldias(puntos["lat"], puntos["lon"])
    X = matriz.construir(puntos, ctx, solo_ubicacion=True)
    bloques = pd.read_csv(ruta_bloques)
    X["es_cadena"] = c["es_cadena"].astype(bool).to_numpy()
    X["bloque"] = particion.asignar_bloques(puntos["lat"], puntos["lon"], bloques)
    X["bloque_test"] = X["bloque"].isin(set(bloques.loc[bloques["es_test"], "bloque"]))
    return X


def _x_b2b(cafes: pd.DataFrame) -> pd.DataFrame:
    """Solo las columnas de X (sin la marca de cadena ni el bloque)."""
    return cafes[matriz.columnas(solo_ubicacion=True)]


def score_b2b_oof(d: modelos.Datos, cafes: pd.DataFrame, splits) -> np.ndarray:
    """La probabilidad fuera de fold de "aquí hay una cadena" de cada cafetería del entrenamiento.

    En cada fold, el LightGBM de B2b se entrena con las cafeterías fijas de t0 de los bloques que
    no son de test ni del fold de validación.
    """
    entrenamiento = set(cafes.loc[~cafes["bloque_test"], "bloque"])
    por_fold = [set(np.unique(d.bloque[va])) for _, va in splits]
    cohorte = d.X.assign(bloque=d.bloque)
    return baselines.score_cadena_oof(
        _x_b2b(cafes), cafes["es_cadena"], cafes["bloque"], cohorte, por_fold, entrenamiento
    )


def modelo_b2b(cafes: pd.DataFrame):
    """El LightGBM de B2b entrenado con todos los bloques que no son de test (para el test, §11.2)."""
    entrenamiento = set(cafes.loc[~cafes["bloque_test"], "bloque"])
    return baselines.entrenar_cadena(
        _x_b2b(cafes), cafes["es_cadena"], cafes["bloque"], entrenamiento
    )


# --- El modelo elegido ---------------------------------------------------------------------


def estimador_fijo(final: modelos.ModeloFinal, vars_modelo: list[str] | None = None, dic=None):
    """El modelo elegido sin entrenar, con sus hiperparámetros congelados (y, en boosting, sus árboles).

    - M1: la logística con el C y la mezcla L1/L2 que eligió la CV.
    - M2 y M3: el mejor `Pipeline` de la búsqueda en rejilla.
    - M4a y M4b: el mismo `Pipeline`, con el número de árboles fijo.

    Args:
        final: el modelo congelado.
        vars_modelo: otras variables (los análisis de robustez de la §12.5); el preprocesamiento
            se arma de nuevo para ellas, con el mismo tipo (lineal o árboles).
        dic: el diccionario para esas variables, si alguna no está en el de datos.
    """
    est = final.estimador
    if final.clave == "M1":
        lrcv = est.steps[-1][1]
        lr = LogisticRegression(
            C=float(lrcv.C_),
            l1_ratio=float(lrcv.l1_ratio_),
            solver="saga",
            max_iter=5000,
            random_state=config.SEMILLA,
        )
        fijo = Pipeline([*[(n, clone(s)) for n, s in est.steps[:-1]], ("logisticregression", lr)])
    elif final.clave in ("M2", "M3"):
        fijo = clone(est.best_estimator_)
    else:
        fijo = clone(est)
    if vars_modelo is not None:
        tipo = "lineal" if final.clave == "M1" else "arboles"
        fijo.steps[0] = (fijo.steps[0][0], pipeline.preprocesador(list(vars_modelo), tipo, dic))
    return fijo


def hiperparametros(final: modelos.ModeloFinal) -> dict:
    """Los hiperparámetros elegidos, legibles (para la tabla y la ficha técnica)."""
    if final.clave == "M1":
        lrcv = final.estimador.steps[-1][1]
        return {"C": float(lrcv.C_), "l1_ratio": float(lrcv.l1_ratio_)}
    return {k.split("__")[-1]: v for k, v in final.hiperparametros.items()}


def importancia_cv(
    final: modelos.ModeloFinal,
    d: modelos.Datos,
    splits,
    repeticiones: int = REPETICIONES_PERMUTACION,
) -> pd.DataFrame:
    """Importancia por permutación del modelo elegido **en los folds de validación** (§12.7 y §13.5).

    En cada fold se entrena `estimador_fijo(final)` con el entrenamiento del fold y se mide cuánto
    empeora el log-loss de su validación al barajar cada variable. Es la que define las 10
    variables principales del dominio de aplicabilidad y del monitoreo.
    """
    vars_m = d.vars_modelo
    filas = []
    for k, (tr, va) in enumerate(splits):
        m = estimador_fijo(final).fit(d.X.iloc[tr][vars_m], d.y[tr])
        r = permutation_importance(
            m,
            d.X.iloc[va][vars_m],
            d.y[va],
            scoring="neg_log_loss",
            n_repeats=repeticiones,
            random_state=config.SEMILLA + k,
        )
        filas.append(pd.Series(r.importances_mean, index=vars_m, name=k))
    m = pd.DataFrame(filas)
    out = pd.DataFrame(
        {
            "importancia": m.mean(),
            "importancia_ee": m.std(ddof=1) / np.sqrt(len(m)),
            "folds_positiva": (m > 0).sum(),
        }
    ).sort_values("importancia", ascending=False)
    return out.rename_axis("variable").reset_index()


def guardar_modelo(
    final: modelos.ModeloFinal,
    ruta: Path = particion.RUTA_MODELO,
    ruta_preregistro: Path = preregistro.RUTA,
) -> dict:
    """Guarda el modelo final, salvo que ya haya uno congelado (su SHA-256 en el preregistro, §13).

    - Sin hash registrado: escribe `ruta` (la primera corrida, antes de congelar).
    - Con hash registrado y el archivo en disco: no lo toca.
    - Con hash registrado y **sin** el archivo (un clon limpio: el modelo va como *release*):
      guarda el reentrenado solo si su SHA-256 es el registrado.

    Returns:
        `guardado` (si escribió el archivo), `sha256` (el del archivo en disco) y `congelado`.

    Raises:
        FileNotFoundError: si falta el modelo congelado y el reentrenado no tiene su SHA-256 (hay
            que bajar `modelo_final.joblib` de la *release* de GitHub a `models/`).
    """
    registrado = particion.hash_registrado(ruta_preregistro)
    if registrado is not None and ruta.exists():
        return {"guardado": False, "sha256": preregistro.sha256(ruta), "congelado": True}
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if registrado is None:
        joblib.dump(final, ruta)
        return {"guardado": True, "sha256": preregistro.sha256(ruta), "congelado": False}
    temporal = ruta.with_suffix(".reentrenado.joblib")
    joblib.dump(final, temporal)
    if preregistro.sha256(temporal) != registrado:
        temporal.unlink()
        raise FileNotFoundError(
            "Falta models/modelo_final.joblib y el reentrenado no tiene el SHA-256 congelado: "
            "bájalo de la release de GitHub (tag modelo-congelado) a models/."
        )
    temporal.replace(ruta)
    return {"guardado": True, "sha256": registrado, "congelado": True}


def cargar_modelo(ruta: Path = particion.RUTA_MODELO) -> modelos.ModeloFinal:
    """Lee un modelo guardado con `guardar_modelo` (es un archivo del proyecto, no de terceros)."""
    return joblib.load(ruta)


# --- Caché de lo que tarda horas ------------------------------------------------------------


def clave_cache(**partes) -> str:
    """Una huella de 16 caracteres de lo que determina un cálculo."""
    texto = json.dumps(partes, sort_keys=True, default=str)
    return hashlib.sha256(texto.encode()).hexdigest()[:16]


def huella_codigo(*objetos) -> str:
    """El SHA-256 del código fuente de módulos o funciones: si cambia, la caché no sirve."""
    return hashlib.sha256("".join(inspect.getsource(m) for m in objetos).encode()).hexdigest()


def codigo_decisivo() -> str:
    """La huella del código que decide qué modelo gana, sin las figuras ni la lista de descargas.

    `seleccion.py` también dibuja y `config.py` también dice de dónde se baja cada archivo: un
    cambio ahí no cambia el experimento, y no debe dejar sin usar los estudios ya publicados.
    """
    return huella_codigo(
        modelos,
        baselines,
        pipeline,
        particion,
        evaluacion,
        seleccion.pares_correlacionados,
        seleccion._se_queda,
        seleccion.quitar_correlacionadas,
        seleccion._variable_de_columna,
        seleccion.ruta_l1,
        seleccion.permutacion_rf,
        seleccion.tabla_final,
        seleccion.pasos_2_y_3,
    )


def en_cache(
    nombre: str, clave: str, calcular: Callable[[], pd.DataFrame], carpeta: Path = RUTA_CACHE
):
    """Devuelve `calcular()`, guardado en `carpeta/<nombre>_<clave>.parquet` la primera vez.

    Returns:
        El DataFrame y si salió de la caché.
    """
    ruta = carpeta / f"{nombre}_{clave}.parquet"
    if ruta.exists():
        return pd.read_parquet(ruta), True
    df = calcular()
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(ruta)
    return df, False


def clave_experimento(d: modelos.Datos, y: str, aj: modelos.Ajustes) -> str:
    """La huella de un experimento: datos, etiqueta, variables, ajustes, semilla y código.

    Nombra la carpeta de los estudios de Optuna (`reports/optuna/<clave>/`) y la caché de la CV
    anidada: si algo de eso cambia, no se reutiliza un estudio ni una CV viejos sin avisar.
    Mientras el código que decide el modelo siga igual que al congelarlo, la clave es la misma.
    """
    decisivo = codigo_decisivo()
    return clave_cache(
        y=y,
        vars=d.vars_modelo,
        ajustes=repr(aj),
        X=hashlib.sha256(
            pd.util.hash_pandas_object(d.X, index=False).to_numpy().tobytes()
        ).hexdigest(),
        etiqueta=hashlib.sha256(d.y.tobytes()).hexdigest(),
        bloques=hashlib.sha256(np.asarray(d.bloque).tobytes()).hexdigest(),
        semilla=config.SEMILLA,
        codigo=CODIGO_CONGELADO if decisivo == CODIGO_DECISIVO else decisivo,
    )


# --- Figuras --------------------------------------------------------------------------------


def figura_optuna(estudios: dict[str, optuna.Study]) -> plt.Figure:
    """La historia de cada estudio de Optuna: log-loss de cada prueba y el mejor hasta ese momento."""
    fig, axes = plt.subplots(1, len(estudios), figsize=(4.2 * len(estudios), 3.2), squeeze=False)
    for ax, (clave, s) in zip(axes[0], estudios.items(), strict=True):
        t = s.trials_dataframe(attrs=("number", "value", "state"))
        ok = t[t["state"] == "COMPLETE"]
        ax.scatter(ok["number"], ok["value"], s=10, color=graficas.SERIE, alpha=0.6, label="prueba")
        ax.plot(ok["number"], ok["value"].cummin(), color=graficas.TEXTO, lw=2, label="mejor")
        ax.set_title(f"{clave}: {len(ok)} completas, {int((t['state'] == 'PRUNED').sum())} podadas")
        ax.set_xlabel("prueba")
        ax.set_ylabel("log-loss (media de los 5 folds)")
        ax.legend(frameon=False)
    fig.tight_layout()
    return fig


def importancia_hiperparametros(estudio: optuna.Study) -> pd.Series:
    """Importancia de cada hiperparámetro (fANOVA con la `SEMILLA`), si hay pruebas suficientes."""
    ev = optuna.importance.FanovaImportanceEvaluator(seed=config.SEMILLA)
    return pd.Series(optuna.importance.get_param_importances(estudio, evaluator=ev))
