"""Fase 4 (PLAN.md §11): validación, modelos M1–M4, Optuna, calibración y regla de selección.

Todo recibe un `Datos` (la X, la etiqueta, las coordenadas y los bloques del entrenamiento) y usa los
mismos folds (`folds()`, `GroupKFoldConBanda` con la `SEMILLA`). Así, los modelos y los baselines
se comparan en las mismas particiones.

**Cómo se elige (§11.6), en `seleccionar()`:**

1. Cada modelo da predicciones fuera de fold (OOF). M1–M3 eligen sus hiperparámetros con una CV
   espacial **interna** dentro de cada fold. M4a y M4b los eligen con Optuna sobre los 5 folds (el
   sesgo optimista que eso deja está declarado en la §11.4; lo corrige el test).
2. Cada modelo se calibra (`elegir_calibrador`): sin calibrar, Platt o isotónica, lo que dé menor
   log-loss con el calibrador ajustado en 4 folds y medido en el quinto.
3. Tabla con log-loss (media ± error estándar), AUC, PR-AUC, Brier y ECE, y la alarma de fuga
   (AUC > 0.85).
4. Regla: gana el menor log-loss, salvo que uno más simple quede a menos de un error estándar
   (M1 < M2 < M3 < M4).
5. El modelo final se reentrena con todo el entrenamiento; el calibrador, con todas las OOF.

`cv_anidada()` repite **toda** la selección dentro de cada fold externo (D21), para la segunda
fuente de evidencia. Las perillas de cómputo están en `Ajustes`: las pruebas usan valores chicos.

**Sesgos menores, declarados:** en M1, la CV interna de `LogisticRegressionCV` usa la imputación y
la escala ajustadas con todo el entrenamiento del fold externo; en M2, la ruta de poda se calcula
con ese mismo entrenamiento. Los dos solo afectan la elección de un hiperparámetro (C o
`ccp_alpha`), nunca la evaluación fuera de fold, porque el `Pipeline` completo se reajusta en cada
fold externo. M3, M4 y los baselines reajustan el preprocesamiento en cada fold interno.
"""

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path

import lightgbm as lgb
import numpy as np
import optuna
import pandas as pd
from scipy.special import logit
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.metrics import log_loss
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from cafes import baselines, config, evaluacion, particion, pipeline

ORDEN_SIMPLICIDAD = ("M1", "M2", "M3", "M4a", "M4b")
"""§11.6: si dos modelos empatan (a menos de un error estándar), gana el que va primero."""

AUC_ALARMA = 0.85
"""§11.1: si un modelo pasa este AUC en la CV, se detiene el trabajo y se busca la fuga."""

FRACCION_PARADA = 0.15
"""§11.4: fracción de los bloques del entrenamiento de cada fold apartada para el early stopping."""

CALIBRADORES = ("sin calibrar", "platt", "isotonica")
"""En empate de log-loss gana el que va primero (el más simple)."""

LIMITE_P = 1e-3
"""Las probabilidades calibradas se acotan a [0.001, 0.999]: un 0 o un 1 exactos harían infinito
el log-loss de un solo caso."""


@dataclass(frozen=True)
class Ajustes:
    """Las perillas de cómputo. Los valores por defecto son los del plan (§11.3 y §11.4).

    `alphas` es cuántos valores de `ccp_alpha` de la ruta de poda prueba M2 (cuantiles de la ruta);
    `rejilla_m3`, la rejilla de M3 (12 combinaciones). Las pruebas usan valores más chicos.
    """

    n_trials: int = 100
    arboles_rf: int = 500
    max_arboles: int = 2000
    parada: int = 50
    cs: int = 20
    n_jobs: int = 8
    n_splits: int = 5
    alphas: int = 20
    rejilla_m3: tuple[tuple[str, tuple], ...] = (
        ("max_features", ("sqrt", 0.3, 0.5)),
        ("min_samples_leaf", (5, 10, 20, 50)),
    )


@dataclass
class Datos:
    """El entrenamiento: X (con todas sus columnas), la etiqueta (1 = sobrevivió) y la geografía."""

    X: pd.DataFrame
    y: np.ndarray
    lat: np.ndarray
    lon: np.ndarray
    bloque: np.ndarray
    vars_modelo: list[str]

    def sub(self, idx) -> "Datos":
        """Las filas `idx` (posiciones)."""
        idx = np.asarray(idx)
        return replace(
            self,
            X=self.X.iloc[idx].reset_index(drop=True),
            y=self.y[idx],
            lat=self.lat[idx],
            lon=self.lon[idx],
            bloque=self.bloque[idx],
        )


def folds(d: Datos, n_splits: int = 5) -> tuple[list, pd.DataFrame]:
    """Los folds espaciales con banda (§11.1) y sus tamaños, siempre los mismos para `d`."""
    cv = particion.GroupKFoldConBanda(d.lat, d.lon, n_splits=n_splits)
    s = list(cv.split(d.X, d.y, groups=d.bloque))
    return s, pd.DataFrame(cv.tamanos_)


def fold_de(n: int, splits) -> np.ndarray:
    """El fold de validación de cada fila (−1 si nunca se validó)."""
    f = np.full(n, -1)
    for k, (_, va) in enumerate(splits):
        f[va] = k
    return f


# --- M1, M2 y M3: hiperparámetros por CV interna ---------------------------------------------


def ajustar_m1(d: Datos, aj: Ajustes):
    """M1: logística con penalización L1 o L2 (la elige la CV), con el preprocesamiento lineal."""
    interno, _ = folds(d, aj.n_splits)
    lrcv = LogisticRegressionCV(
        Cs=aj.cs,
        l1_ratios=(0, 1),
        solver="saga",
        scoring="neg_log_loss",
        max_iter=5000,
        cv=interno,
        random_state=config.SEMILLA,
        use_legacy_attributes=False,
    )
    return make_pipeline(pipeline.preprocesador(d.vars_modelo, "lineal"), lrcv).fit(d.X, d.y)


def ajustar_m2(d: Datos, aj: Ajustes):
    """M2: árbol de decisión de profundidad ≤ 5, con `ccp_alpha` elegido por CV sobre su ruta de poda."""
    interno, _ = folds(d, aj.n_splits)
    pre = pipeline.preprocesador(d.vars_modelo, "arboles")
    ruta = DecisionTreeClassifier(max_depth=5, random_state=config.SEMILLA)
    ruta = ruta.cost_complexity_pruning_path(pre.fit_transform(d.X), d.y)
    alphas = np.unique(np.quantile(ruta.ccp_alphas, np.linspace(0, 1, aj.alphas)))
    modelo = make_pipeline(
        pipeline.preprocesador(d.vars_modelo, "arboles"),
        DecisionTreeClassifier(max_depth=5, random_state=config.SEMILLA),
    )
    gs = GridSearchCV(
        modelo,
        {"decisiontreeclassifier__ccp_alpha": alphas},
        scoring="neg_log_loss",
        cv=interno,
        n_jobs=aj.n_jobs,
    )
    return gs.fit(d.X, d.y)


def ajustar_m3(d: Datos, aj: Ajustes):
    """M3: random forest con la rejilla de la §11.3 (`Ajustes.rejilla_m3`), elegida por CV interna."""
    interno, _ = folds(d, aj.n_splits)
    modelo = make_pipeline(
        pipeline.preprocesador(d.vars_modelo, "arboles"),
        RandomForestClassifier(
            n_estimators=aj.arboles_rf,
            oob_score=True,
            random_state=config.SEMILLA,
            n_jobs=aj.n_jobs,
        ),
    )
    rejilla = {f"randomforestclassifier__{k}": list(v) for k, v in aj.rejilla_m3}
    gs = GridSearchCV(modelo, rejilla, scoring="neg_log_loss", cv=interno)
    return gs.fit(d.X, d.y)


AJUSTAR = {"M1": ajustar_m1, "M2": ajustar_m2, "M3": ajustar_m3}


# --- M4: boosting con Optuna ---------------------------------------------------------------


def espacio_m4a(trial: optuna.Trial) -> dict:
    """El espacio de búsqueda de LightGBM (§11.3)."""
    return {
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
        "num_leaves": trial.suggest_int("num_leaves", 8, 128),
        "min_child_samples": trial.suggest_int("min_child_samples", 10, 200),
        "subsample": trial.suggest_float("subsample", 0.5, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.5, 1.0),
        "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10, log=True),
    }


def espacio_m4b(trial: optuna.Trial) -> dict:
    """El espacio de búsqueda de XGBoost (§11.3)."""
    return {
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2, log=True),  # eta
        "max_depth": trial.suggest_int("max_depth", 2, 8),
        "min_child_weight": trial.suggest_float("min_child_weight", 1, 20, log=True),
        "subsample": trial.suggest_float("subsample", 0.5, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.5, 1.0),
        "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10, log=True),  # lambda
    }


ESPACIOS = {"M4a": espacio_m4a, "M4b": espacio_m4b}


def _booster(clave: str, params: dict, n_arboles: int, aj: Ajustes, parada: int | None):
    """Un LightGBM o un XGBoost con los parámetros fijos del plan (deterministas)."""
    if clave == "M4a":
        return lgb.LGBMClassifier(
            n_estimators=n_arboles,
            subsample_freq=1,
            deterministic=True,
            force_row_wise=True,
            n_jobs=aj.n_jobs,
            random_state=config.SEMILLA,
            verbose=-1,
            **params,
        )
    return XGBClassifier(
        n_estimators=n_arboles,
        early_stopping_rounds=parada,
        eval_metric="logloss",
        tree_method="hist",
        n_jobs=aj.n_jobs,
        random_state=config.SEMILLA,
        **params,
    )


def partir_para_parada(bloque: np.ndarray, semilla: int, fraccion: float = FRACCION_PARADA):
    """Aparta `fraccion` de los bloques (al menos uno) para el early stopping (§11.4).

    Returns:
        Las posiciones para entrenar y las del early stopping. Se parte por bloques, igual que la
        CV, para que el early stopping no vea vecinos de lo que entrena.
    """
    unicos = np.unique(bloque)
    n = max(1, round(fraccion * len(unicos)))
    aparte = np.random.default_rng(semilla).choice(unicos, size=n, replace=False)
    es = np.isin(bloque, aparte)
    return np.flatnonzero(~es), np.flatnonzero(es)


def ajustar_boosting(
    clave: str, params: dict, d: Datos, aj: Ajustes, semilla: int, n_arboles: int | None = None
) -> tuple[Pipeline, int]:
    """Entrena M4a o M4b. Sin `n_arboles`, con early stopping en bloques apartados.

    Returns:
        El `Pipeline` ya entrenado (preprocesamiento + booster) y el número de árboles que usó.
    """
    pre = pipeline.preprocesador(d.vars_modelo, "arboles")
    if n_arboles is not None:
        modelo = _booster(clave, params, n_arboles, aj, parada=None)
        modelo.fit(pre.fit_transform(d.X), d.y)
        return Pipeline([("pre", pre), ("modelo", modelo)]), n_arboles
    fit, es = partir_para_parada(d.bloque, semilla)
    zf = pre.fit_transform(d.X.iloc[fit])
    ze = pre.transform(d.X.iloc[es])
    modelo = _booster(clave, params, aj.max_arboles, aj, parada=aj.parada)
    if clave == "M4a":
        modelo.fit(
            zf,
            d.y[fit],
            eval_X=(ze,),
            eval_y=(d.y[es],),
            eval_metric="binary_logloss",
            callbacks=[lgb.early_stopping(aj.parada, verbose=False)],
        )
        usados = int(modelo.best_iteration_)
    else:
        modelo.fit(zf, d.y[fit], eval_set=[(ze, d.y[es])], verbose=False)
        usados = int(modelo.best_iteration) + 1
    return Pipeline([("pre", pre), ("modelo", modelo)]), usados


def estudio(clave: str, d: Datos, splits, aj: Ajustes, ruta: Path | None = None) -> optuna.Study:
    """El estudio de Optuna de M4a o M4b (§11.4): log-loss promedio de los folds, con poda.

    Si `ruta` existe y el estudio ya tiene sus `n_trials`, se carga y no se vuelve a optimizar.
    Sin `ruta`, el estudio vive solo en memoria (pruebas).
    """
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    storage = None
    if ruta is not None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        storage = f"sqlite:///{ruta}"
    s = optuna.create_study(
        study_name=clave,
        storage=storage,
        load_if_exists=True,
        direction="minimize",
        sampler=optuna.samplers.TPESampler(seed=config.SEMILLA),
        pruner=optuna.pruners.MedianPruner(),
    )

    def objetivo(trial: optuna.Trial) -> float:
        """Log-loss promedio de los folds; se reporta tras cada fold para que funcione la poda."""
        params = ESPACIOS[clave](trial)
        perdidas, arboles = [], []
        for k, (tr, va) in enumerate(splits):
            m, n = ajustar_boosting(clave, params, d.sub(tr), aj, semilla=config.SEMILLA + k)
            perdidas.append(log_loss(d.y[va], m.predict_proba(d.X.iloc[va])[:, 1], labels=[0, 1]))
            arboles.append(n)
            trial.report(float(np.mean(perdidas)), k)
            if trial.should_prune():
                raise optuna.TrialPruned()
        trial.set_user_attr("arboles", arboles)
        return float(np.mean(perdidas))

    hechos = sum(t.state.is_finished() for t in s.trials)
    if hechos < aj.n_trials:
        s.optimize(objetivo, n_trials=aj.n_trials - hechos)
    return s


# --- Calibración (§11.5) -------------------------------------------------------------------


@dataclass
class Calibrador:
    """Convierte la probabilidad de un modelo en una calibrada (o la deja igual)."""

    metodo: str
    objeto: object = None

    def __call__(self, p) -> np.ndarray:
        """La probabilidad calibrada, acotada a [LIMITE_P, 1 − LIMITE_P]."""
        p = np.clip(np.asarray(p, dtype=float), LIMITE_P, 1 - LIMITE_P)
        if self.metodo == "platt":
            p = self.objeto.predict_proba(logit(p).reshape(-1, 1))[:, 1]
        elif self.metodo == "isotonica":
            p = self.objeto.predict(p)
        return np.clip(p, LIMITE_P, 1 - LIMITE_P)


def ajustar_calibrador(metodo: str, p, y) -> Calibrador:
    """Ajusta un calibrador con las probabilidades `p` y la etiqueta `y`."""
    p = np.clip(np.asarray(p, dtype=float), LIMITE_P, 1 - LIMITE_P)
    if metodo == "platt":
        return Calibrador(metodo, LogisticRegression(C=np.inf).fit(logit(p).reshape(-1, 1), y))
    if metodo == "isotonica":
        return Calibrador(metodo, IsotonicRegression(out_of_bounds="clip").fit(p, y))
    return Calibrador("sin calibrar")


def elegir_calibrador(p, y, fold) -> tuple[str, np.ndarray, dict]:
    """§11.5: el calibrador con menor log-loss, ajustado en 4 folds y medido en el quinto.

    Returns:
        El método, las OOF calibradas de forma cruzada (las que van a la tabla) y el log-loss de
        cada método.
    """
    p, y, fold = np.asarray(p), np.asarray(y), np.asarray(fold)
    perdidas, cruzadas = {}, {}
    for metodo in CALIBRADORES:
        pc = np.empty_like(p, dtype=float)
        for k in np.unique(fold):
            c = ajustar_calibrador(metodo, p[fold != k], y[fold != k])
            pc[fold == k] = c(p[fold == k])
        perdidas[metodo], cruzadas[metodo] = log_loss(y, pc, labels=[0, 1]), pc
    mejor = min(CALIBRADORES, key=lambda m: (round(perdidas[m], 10), CALIBRADORES.index(m)))
    return mejor, cruzadas[mejor], perdidas


# --- Selección (§11.6) ---------------------------------------------------------------------


@dataclass
class ModeloFinal:
    """El modelo elegido, ya reentrenado, con su calibrador: lo que se congela y se despliega."""

    clave: str
    estimador: object
    calibrador: Calibrador
    vars_modelo: list[str]
    hiperparametros: dict = field(default_factory=dict)

    def predict_proba(self, X) -> np.ndarray:  # noqa: N803 (firma de scikit-learn)
        """[1 − p, p], con p la probabilidad calibrada de sobrevivir."""
        p = self.calibrador(self.estimador.predict_proba(X)[:, 1])
        return np.column_stack([1 - p, p])


@dataclass
class Seleccion:
    """Lo que devuelve `seleccionar()`."""

    tabla: pd.DataFrame
    oof: pd.DataFrame
    elegido: str
    motivo: str
    final: ModeloFinal | None
    tamanos: pd.DataFrame
    calibradores: dict
    estudios: dict


def regla_seleccion(tabla: pd.DataFrame) -> tuple[str, str]:
    """§11.6: el menor log-loss, salvo que uno más simple quede a menos de un error estándar."""
    cand = [m for m in ORDEN_SIMPLICIDAD if m in tabla.index]
    mejor = min(cand, key=lambda m: tabla.loc[m, "log_loss"])
    limite = tabla.loc[mejor, "log_loss"] + tabla.loc[mejor, "log_loss_ee"]
    elegido = next(m for m in cand if tabla.loc[m, "log_loss"] <= limite)
    if elegido == mejor:
        return elegido, f"{mejor} tiene el menor log-loss"
    return elegido, f"{elegido} queda a menos de un error estándar de {mejor} y es más simple"


def _oof(clave: str, d: Datos, splits, aj: Ajustes, ruta_optuna: Path | None):
    """Las OOF de un modelo o baseline; para M4, también su estudio y los árboles por fold."""
    p = np.full(len(d.y), np.nan)
    info: dict = {}
    if clave in ESPACIOS:
        ruta = None if ruta_optuna is None else ruta_optuna / f"{clave}.db"
        s = estudio(clave, d, splits, aj, ruta)
        info = {"estudio": s, "params": s.best_params, "arboles": []}
        for k, (tr, va) in enumerate(splits):
            m, n = ajustar_boosting(clave, s.best_params, d.sub(tr), aj, config.SEMILLA + k)
            p[va] = m.predict_proba(d.X.iloc[va])[:, 1]
            info["arboles"].append(n)
        return p, info
    for tr, va in splits:
        if clave in AJUSTAR:
            m = AJUSTAR[clave](d.sub(tr), aj)
        else:
            m = baselines.BASELINES[clave]().fit(d.X.iloc[tr], d.y[tr])
        p[va] = m.predict_proba(d.X.iloc[va])[:, 1]
    return p, info


def _final(clave: str, d: Datos, aj: Ajustes, info: dict, calibrador: Calibrador) -> ModeloFinal:
    """§11.6: el modelo elegido, reentrenado con todo el entrenamiento."""
    if clave in ESPACIOS:
        n = int(np.median(info["arboles"]))
        est, _ = ajustar_boosting(clave, info["params"], d, aj, config.SEMILLA, n_arboles=n)
        hp = {**info["params"], "n_arboles": n}
    else:
        est = AJUSTAR[clave](d, aj)
        hp = getattr(est, "best_params_", {})
    return ModeloFinal(clave, est, calibrador, d.vars_modelo, hp)


def seleccionar(
    d: Datos,
    aj: Ajustes = Ajustes(),  # noqa: B008 (inmutable)
    modelos: tuple[str, ...] = ORDEN_SIMPLICIDAD,
    comparar_con: tuple[str, ...] = ("B0", "B1", "B1b", "B2a", "B2b"),
    ruta_optuna: Path | None = None,
    entrenar_final: bool = True,
) -> Seleccion:
    """Toda la Fase 4 en el entrenamiento `d`: OOF, calibración, tabla, regla y modelo final.

    Args:
        d: el entrenamiento. Para B2b, `d.X` trae la columna `score_b2b` (fuera de fold, con los
            mismos folds); si no la trae, B2b se omite.
        aj: las perillas de cómputo.
        modelos: los modelos que compiten.
        comparar_con: los baselines que se reportan (no compiten en la regla).
        ruta_optuna: la carpeta de los estudios (`reports/optuna/`); None, en memoria.
        entrenar_final: si se reentrena el elegido con todo `d`.
    """
    splits, tamanos = folds(d, aj.n_splits)
    fold = fold_de(len(d.y), splits)
    claves = [b for b in comparar_con if b != "B2b" or "score_b2b" in d.X] + list(modelos)
    filas, oof, infos, cal = {}, {"fold": fold}, {}, {}
    for clave in claves:
        p, infos[clave] = _oof(clave, d, splits, aj, ruta_optuna)
        oof[f"{clave}_crudo"] = p
        if clave in modelos:
            metodo, p, perdidas = elegir_calibrador(p, d.y, fold)
            cal[clave] = {"metodo": metodo, **{f"log_loss_{m}": v for m, v in perdidas.items()}}
        oof[clave] = p
        filas[clave] = {
            **evaluacion.resumen(evaluacion.por_fold(d.y, p, fold)),
            "calibrador": cal.get(clave, {}).get("metodo", "—"),
        }
    tabla = pd.DataFrame(filas).T
    tabla["alarma_fuga"] = tabla["auc"].astype(float) > AUC_ALARMA
    elegido, motivo = regla_seleccion(tabla.loc[list(modelos)].astype({"log_loss": float}))
    final = None
    if entrenar_final:
        c = ajustar_calibrador(cal[elegido]["metodo"], oof[f"{elegido}_crudo"], d.y)
        final = _final(elegido, d, aj, infos[elegido], c)
    estudios = {k: v["estudio"] for k, v in infos.items() if "estudio" in v}
    return Seleccion(tabla, pd.DataFrame(oof), elegido, motivo, final, tamanos, cal, estudios)


def cv_anidada(
    d: Datos,
    aj: Ajustes = Ajustes(),  # noqa: B008
    modelos: tuple[str, ...] = ORDEN_SIMPLICIDAD,
    ruta_optuna: Path | None = None,
    elegir_variables: Callable[[Datos], list[str]] | None = None,
) -> pd.DataFrame:
    """D21: en cada fold externo se repite toda la selección y el elegido predice ese fold.

    Args:
        d: el entrenamiento.
        aj: las perillas de cómputo.
        modelos: los modelos que compiten.
        ruta_optuna: la carpeta de los estudios de cada fold externo; None, en memoria.
        elegir_variables: si se da, recibe el entrenamiento del fold externo y devuelve sus
            variables (los pasos 2 y 3 de la selección, `seleccion.pasos_2_y_3`). Así la
            selección de variables tampoco ve el fold externo.

    Returns:
        Una fila por cafetería validada: `fold`, el modelo elegido en su fold, cuántas variables
        usó y su probabilidad.
    """
    splits, _ = folds(d, aj.n_splits)
    filas = []
    for k, (tr, va) in enumerate(splits):
        ruta = None if ruta_optuna is None else ruta_optuna / f"externo_{k}"
        d_tr = d.sub(tr)
        if elegir_variables is not None:
            d_tr = replace(d_tr, vars_modelo=list(elegir_variables(d_tr)))
        s = seleccionar(d_tr, aj, modelos, comparar_con=(), ruta_optuna=ruta)
        p = s.final.predict_proba(d.X.iloc[va])[:, 1]
        filas.append(
            pd.DataFrame(
                {
                    "pos": va,
                    "fold": k,
                    "elegido": s.elegido,
                    "n_variables": len(d_tr.vars_modelo),
                    "p": p,
                }
            )
        )
    return pd.concat(filas).sort_values("pos").reset_index(drop=True)
