"""Ensayo de punta a punta del flujo posterior al Gate 0, con etiquetas **al azar** (`just ensayo`).

Corre, en orden, lo que se correrá al congelar la etiqueta (PENDIENTES #37): el notebook `04`
(con su §14, los pasos 2 y 3 de la selección), congelar la lista de variables y el tag
`preregistro`, el notebook `05` (modelado), congelar el modelo y el tag `modelo-congelado`, la
cohorte B y su modelo [Nv2] (`04b`, `05b` y congelarlo), abrir el test con el candado
(`--abrir-test`) y los notebooks `06` (con el backtest), `07` (zonas) [Nv2], `08`, `09` y `10`
(Double ML) [Nv3].

**Nada de esto toca este repositorio**:

- Todo corre en una **copia aislada** en otra carpeta, con su propio entorno de Python (`uv sync
  --offline --frozen`) y su propio git, así que `config.RAIZ` apunta a la copia. Antes de correr
  un solo notebook, una sonda comprueba que el kernel use el Python y el código de la copia.
- `data/raw` se enlaza (solo se lee). `data/interim` y los archivos de `data/processed` que hacen
  falta se copian.
- El test sellado, su X y la cohorte completa **no se copian**. El "test" del ensayo son 10 bloques
  del entrenamiento elegidos al azar, y la "banda" son otros 2 (para ejercitar el modelo de
  despliegue con toda la cohorte); la "cohorte completa" de la copia es la unión de los tres.
- Con `--modelos M4b` (por ejemplo) solo compiten esos modelos: así se ensaya el camino de los
  árboles (SHAP, dependencia parcial, razones), que con etiquetas al azar la logística no recorre.
- Las cuatro etiquetas candidatas se reemplazan por 0/1 al azar: los modelos no deben aprender
  nada (AUC cerca de 0.5). Si alguno aprendiera, habría una fuga en el código.
- Al final se comprueba que los archivos sellados y las salidas de este repositorio no cambiaron
  (tamaño y fecha). No hay que correr nada aquí mientras dura el ensayo.

Por defecto usa ajustes chicos (`RAPIDOS`) para que tarde minutos; con `--completo`, los del plan
(horas: sirve para medir el tiempo, aunque con etiquetas al azar el early stopping corta antes).
"""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import nbformat
import numpy as np
import pandas as pd
from nbformat.v4 import new_code_cell, new_notebook

from cafes import config, particion, preregistro

ETIQUETA = "y_enlace_rs"
BLOQUES_TEST_FALSO = 10
BLOQUES_BANDA_FALSA = 2

SELLADOS = (
    config.PROCESSED / "test_sellado.parquet",
    config.PROCESSED / "X_a_test.parquet",
    config.PROCESSED / "cohorte_a_completa.parquet",
    particion.RUTA_BLOQUES,
)

PROCESSED = ("cohorte_a_train.parquet", "X_a_train.parquet", "malla_r9.parquet")

SIN_ETIQUETAS_REALES = {
    "src/cafes/robustez.py": [
        (
            "    cc[etiqueta] = et[etiqueta].to_numpy().astype(int)  # ETIQUETA_REAL (el ensayo la cambia)\n",
            "    cc[etiqueta] = np.random.default_rng(0).binomial(1, 0.48, len(cc))  # ensayo: al azar\n",
        )
    ],
}
"""Lo que en la copia se cambia siempre (rápido o completo): el código que recalcula una etiqueta
desde el DENUE, que en los bloques de test sería la real, usa una al azar como las demás."""

RAPIDOS = {
    "src/cafes/modelos.py": [
        ("    n_trials: int = 100\n", "    n_trials: int = 4\n"),
        ("    arboles_rf: int = 500\n", "    arboles_rf: int = 50\n"),
        ("    max_arboles: int = 2000\n", "    max_arboles: int = 200\n"),
        ("    parada: int = 50\n", "    parada: int = 10\n"),
        ("    cs: int = 20\n", "    cs: int = 5\n"),
        ("    alphas: int = 20\n", "    alphas: int = 5\n"),
        (
            '        ("max_features", ("sqrt", 0.3, 0.5)),\n',
            '        ("max_features", ("sqrt",)),\n',
        ),
        (
            '        ("min_samples_leaf", (5, 10, 20, 50)),\n',
            '        ("min_samples_leaf", (10, 20)),\n',
        ),
    ],
    "src/cafes/criterios.py": [
        ("SIMULACIONES_CALIBRACION = 400\n", "SIMULACIONES_CALIBRACION = 10\n"),
        ("REPLICAS_CALIBRACION = 500\n", "REPLICAS_CALIBRACION = 100\n"),
    ],
    "src/cafes/evaluacion.py": [("N_BOOTSTRAP = 1000\n", "N_BOOTSTRAP = 100\n")],
    "src/cafes/ficha.py": [("N_REMUESTREOS = 50\n", "N_REMUESTREOS = 5\n")],
    "src/cafes/modelado.py": [
        ("REPETICIONES_PERMUTACION = 10\n", "REPETICIONES_PERMUTACION = 2\n")
    ],
    "src/cafes/seleccion.py": [
        ("CS_L1 = 20\n", "CS_L1 = 5\n"),
        ("ARBOLES_RF = 500\n", "ARBOLES_RF = 50\n"),
        ("REPETICIONES_PERMUTACION = 10\n", "REPETICIONES_PERMUTACION = 2\n"),
    ],
}
"""Ajustes chicos del ensayo rápido: cambian solo constantes de la copia, nunca las de este repo."""


def huellas(rutas=SELLADOS) -> dict[str, str]:
    """Tamaño y fecha de modificación de cada archivo (o "falta").

    No se lee su contenido: basta para saber si alguien lo tocó, sin abrir el test.
    """
    return {
        str(r): f"{r.stat().st_size}:{r.stat().st_mtime_ns}" if r.exists() else "falta"
        for r in rutas
    }


def _git(*args: str, cwd: Path) -> str:
    """Corre git en `cwd` y devuelve su salida."""
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return r.stdout


def preparar(
    destino: Path,
    semilla: int = config.SEMILLA,
    rapido: bool = True,
    modelos: tuple[str, ...] | None = None,
) -> dict:
    """Arma la copia aislada con etiquetas al azar, un test falso y una banda falsa.

    Args:
        destino: la carpeta nueva de la copia.
        semilla: la del proyecto.
        rapido: con los ajustes chicos (`RAPIDOS`).
        modelos: si se da, solo compiten esos modelos (por ejemplo, `("M4b",)`).

    Returns:
        Cuántas cafeterías quedan en el entrenamiento y en el test falso, y sus bloques.
    """
    destino.mkdir(parents=True, exist_ok=False)
    archivos = _git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=config.RAIZ)
    for f in archivos.split("\0"):
        if f and (config.RAIZ / f).is_file():
            (destino / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(config.RAIZ / f, destino / f)
    (destino / "data").mkdir(exist_ok=True)
    (destino / "data" / "raw").symlink_to(config.RAW, target_is_directory=True)
    shutil.copytree(
        config.INTERIM, destino / "data" / "interim", ignore=shutil.ignore_patterns("cache")
    )
    proc = destino / "data" / "processed"
    proc.mkdir(parents=True, exist_ok=True)
    for f in PROCESSED:
        shutil.copy2(config.PROCESSED / f, proc / f)

    rng = np.random.default_rng(semilla)
    tr = pd.read_parquet(proc / "cohorte_a_train.parquet")
    X = pd.read_parquet(proc / "X_a_train.parquet")
    if X["id"].tolist() != tr["id"].tolist():
        raise ValueError("La X y la cohorte de entrenamiento no están alineadas")
    for e in particion.ETIQUETAS_CANDIDATAS:
        tr[e] = rng.binomial(1, 0.48, len(tr))
    elegidos = rng.choice(
        np.unique(tr["bloque"]), size=BLOQUES_TEST_FALSO + BLOQUES_BANDA_FALSA, replace=False
    )
    falsos, banda = elegidos[:BLOQUES_TEST_FALSO], elegidos[BLOQUES_TEST_FALSO:]
    es_test = tr["bloque"].isin(falsos).to_numpy()
    es_banda = tr["bloque"].isin(banda).to_numpy()
    queda = ~es_test & ~es_banda
    tr.reset_index(drop=True).to_parquet(proc / "cohorte_a_completa.parquet")
    tr[queda].reset_index(drop=True).to_parquet(proc / "cohorte_a_train.parquet")
    X[queda].reset_index(drop=True).to_parquet(proc / "X_a_train.parquet")
    tr[es_test].reset_index(drop=True).to_parquet(proc / "test_sellado.parquet")
    X[es_test].reset_index(drop=True).to_parquet(proc / "X_a_test.parquet")
    bloques = pd.read_csv(destino / "data" / "manual" / "bloques.csv")
    bloques["es_test"] = bloques["es_test"] | bloques["bloque"].isin(falsos)
    bloques.to_csv(destino / "data" / "manual" / "bloques.csv", index=False)

    for ruta, pares in SIN_ETIQUETAS_REALES.items():
        p = destino / ruta
        texto = p.read_text(encoding="utf-8")
        for viejo, nuevo in pares:
            if texto.count(viejo) != 1:
                raise ValueError(f"{ruta}: no encuentro una sola vez {viejo!r}")
            texto = texto.replace(viejo, nuevo)
        p.write_text(texto, encoding="utf-8")
    if rapido:
        for ruta, pares in RAPIDOS.items():
            p = destino / ruta
            texto = p.read_text(encoding="utf-8")
            for viejo, nuevo in pares:
                if texto.count(viejo) != 1:
                    raise ValueError(f"{ruta}: no encuentro una sola vez {viejo!r}")
                texto = texto.replace(viejo, nuevo)
            p.write_text(texto, encoding="utf-8")
    if modelos:
        p = destino / "src" / "cafes" / "modelos.py"
        viejo = 'ORDEN_SIMPLICIDAD = ("M1", "M2", "M3", "M4a", "M4b")\n'
        texto = p.read_text(encoding="utf-8")
        if texto.count(viejo) != 1:
            raise ValueError("modelos.py: no encuentro ORDEN_SIMPLICIDAD")
        p.write_text(
            texto.replace(viejo, f"ORDEN_SIMPLICIDAD = {tuple(modelos)!r}\n"), encoding="utf-8"
        )

    # lo congelado de verdad (etiqueta, variables y modelos) vuelve a "pendiente" en la copia, y
    # sin los modelos reales, para recorrer el flujo completo con las etiquetas al azar
    preregistro.reiniciar(destino / "preregistro.md")
    for f in (destino / "models").glob("*.joblib"):
        f.unlink()

    _git("init", "-q", cwd=destino)
    _git("add", "-A", cwd=destino)
    _commit(destino, "ensayo: copia con etiquetas al azar")
    return {
        "entrenamiento": int(queda.sum()),
        "test_falso": int(es_test.sum()),
        "banda_falsa": int(es_banda.sum()),
        "bloques_test": sorted(falsos.tolist()),
        "modelos": list(modelos) if modelos else "todos",
    }


def _commit(destino: Path, mensaje: str) -> None:
    """Commit en la copia (con un autor local del ensayo)."""
    _git(
        "-c",
        "user.name=ensayo",
        "-c",
        "user.email=ensayo@localhost",
        "commit",
        "-q",
        "-a",
        "--allow-empty",
        "-m",
        mensaje,
        cwd=destino,
    )


def _nb(destino: Path, ruta: str) -> list[str]:
    """Ejecuta un notebook con el `nbconvert` **de la copia**.

    Se llama al módulo con el Python de la copia, no al comando `jupyter`: ese busca
    `jupyter-nbconvert` en el PATH y puede encontrar el de este repositorio. Así pasó en el primer
    ensayo: el notebook 04 de la copia corrió con el código y los datos de aquí.
    """
    return [
        str(destino / ".venv" / "bin" / "python"), "-m", "nbconvert", "--to", "notebook",
        "--execute", "--inplace", "--ExecutePreprocessor.record_timing=False",
        "--ExecutePreprocessor.timeout=-1", "--ExecutePreprocessor.kernel_name=python3", ruta,
    ]  # fmt: skip


def entorno(destino: Path) -> dict[str, str]:
    """Las variables de entorno de la copia: su `.venv` primero y nada de este repositorio en el PATH."""
    venv = destino / ".venv"
    ruta = [str(venv / "bin")] + [
        d for d in os.environ.get("PATH", "").split(os.pathsep) if str(config.RAIZ) not in d
    ]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "UV_PROJECT_ENVIRONMENT")}
    env.update(
        {"VIRTUAL_ENV": str(venv), "PATH": os.pathsep.join(ruta), "JUPYTER_PREFER_ENV_PATH": "1"}
    )
    return env


SONDA = """import json, sys
from cafes import config
json.dump({"python": sys.executable, "raiz": str(config.RAIZ)}, open("sonda.json", "w"))
"""


def verificar_aislamiento(destino: Path) -> dict:
    """Corre un notebook de prueba en la copia y exige que su kernel use el Python y el código de ella.

    Raises:
        RuntimeError: si el kernel usa el Python o el paquete `cafes` de otro lugar.
    """
    meta = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}
    nbformat.write(
        new_notebook(cells=[new_code_cell(SONDA)], metadata=meta), destino / "sonda.ipynb"
    )
    r = subprocess.run(
        _nb(destino, "sonda.ipynb"),
        cwd=destino,
        env=entorno(destino),
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode != 0 or not (destino / "sonda.json").exists():
        raise RuntimeError(f"La sonda no corrió: {(r.stderr or r.stdout)[-2000:]}")
    s = json.loads((destino / "sonda.json").read_text())
    raiz_ok = Path(s["raiz"]).resolve() == destino.resolve()
    python_ok = Path(s["python"]).absolute().is_relative_to(destino.absolute())
    if not (raiz_ok and python_ok):
        raise RuntimeError(f"El kernel de la copia no está aislado: {s}")
    return s


def instantanea() -> dict[str, str]:
    """Tamaño y fecha de modificación de lo que los notebooks escriben en este repositorio."""
    out = {}
    for base in ("reports", "data/processed", "models", "docs", "notebooks"):
        d = config.RAIZ / base
        if d.exists():
            for f in sorted(d.rglob("*")):
                if f.is_file():
                    out[str(f.relative_to(config.RAIZ))] = (
                        f"{f.stat().st_size}:{f.stat().st_mtime_ns}"
                    )
    for nombre in ("preregistro.md", "model_card.md"):
        f = config.RAIZ / nombre
        if f.exists():
            out[nombre] = f"{f.stat().st_size}:{f.stat().st_mtime_ns}"
    return out


def pasos(destino: Path) -> list[tuple[str, list[str]]]:
    """Los comandos del flujo, en orden (los mismos de PENDIENTES #37)."""
    py = str(destino / ".venv" / "bin" / "python")

    def nb(nombre: str) -> list[str]:
        """El comando que ejecuta `notebooks/<nombre>.ipynb` en la copia."""
        return _nb(destino, f"notebooks/{nombre}.ipynb")

    return [
        ("congelar la etiqueta", [py, "-m", "cafes.preregistro", "etiqueta", ETIQUETA]),
        ("notebook 04 (con los pasos 2 y 3)", nb("04_variables")),
        ("congelar las variables", [py, "-m", "cafes.preregistro", "variables"]),
        ("tag preregistro", ["git", "tag", "preregistro"]),
        ("notebook 05 (modelado)", nb("05_modelado")),
        ("congelar el modelo", [py, "-m", "cafes.preregistro", "modelo"]),
        ("tag modelo-congelado", ["git", "tag", "modelo-congelado"]),
        ("notebook 04b (cohorte B) [Nv2]", nb("04b_cohorte_b")),
        ("notebook 05b (modelo B) [Nv2]", nb("05b_modelo_b")),
        ("congelar el modelo B [Nv2]", [py, "-m", "cafes.preregistro", "modelo-b"]),
        ("abrir el test", [py, "-m", "cafes.particion", "--abrir-test"]),
        ("notebook 06 (evaluación)", nb("06_evaluacion")),
        ("notebook 07 (zonas) [Nv2]", nb("07_zonas")),
        ("notebook 08 (despliegue)", nb("08_despliegue")),
        ("notebook 09 (monitoreo)", nb("09_monitoreo")),
        ("notebook 10 (Double ML) [Nv3]", nb("10_dml_cadenas")),
    ]


def correr(destino: Path) -> pd.DataFrame:
    """Corre los pasos en la copia; se detiene en el primero que falle.

    Returns:
        Una fila por paso: nombre, segundos y si terminó bien (con la cola del error si no).
    """
    env = entorno(destino)
    filas = []
    for nombre, cmd in pasos(destino):
        t = time.time()
        r = subprocess.run(cmd, cwd=destino, env=env, capture_output=True, text=True, check=False)
        ok = r.returncode == 0
        if ok and nombre.startswith(("congelar", "tag")):
            _commit(destino, f"ensayo: {nombre}")
        filas.append(
            {
                "paso": nombre,
                "segundos": round(time.time() - t, 1),
                "ok": ok,
                "error": "" if ok else (r.stderr or r.stdout)[-3000:],
            }
        )
        print(f"{'✔' if ok else '✘'} {nombre}: {filas[-1]['segundos']:.0f} s", flush=True)
        if not ok:
            break
    return pd.DataFrame(filas)


def resumen(destino: Path) -> dict:
    """Lo que debe dar un ensayo sano con etiquetas al azar: AUC cerca de 0.5 y nada concluyente."""
    t = destino / "reports" / "tablas"
    out = {}
    if (t / "modelos_cv.csv").exists():
        cv = pd.read_csv(t / "modelos_cv.csv", index_col=0)
        out["auc_cv"] = cv["auc"].astype(float).round(3).to_dict()
        out["elegido"] = pd.read_csv(t / "modelo_final.csv")["modelo"].iloc[0]
    if (t / "test_criterios.csv").exists():
        out["criterios_test"] = (
            pd.read_csv(t / "test_criterios.csv").set_index("criterio")["minimo"].to_dict()
        )
    if (destino / "docs" / "index.html").exists():
        out["mapa_mb"] = round((destino / "docs" / "index.html").stat().st_size / 1e6, 2)
    return out


def main(argv: list[str] | None = None) -> int:
    """`just ensayo [--completo] [--destino carpeta]`."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--completo", action="store_true", help="con los ajustes del plan (horas)")
    p.add_argument("--modelos", help="solo estos modelos, separados por comas (p. ej. M4b o M2,M3)")
    p.add_argument(
        "--destino", type=Path, help="carpeta nueva para la copia (por defecto, una temporal)"
    )
    a = p.parse_args(argv)
    destino = a.destino or Path(tempfile.mkdtemp(prefix="cafes_ensayo_")) / "repo"
    antes = huellas(), instantanea()
    print(f"Copia aislada en {destino}", flush=True)
    elegidos = tuple(a.modelos.split(",")) if a.modelos else None
    print(preparar(destino, rapido=not a.completo, modelos=elegidos), flush=True)
    sync = subprocess.run(
        ["uv", "sync", "--offline", "--frozen", "--quiet"],
        cwd=destino,
        env=entorno(destino),
        check=False,
    )
    if sync.returncode != 0:
        print("No se pudo crear el entorno de la copia.")
        return 1
    print("Aislamiento verificado:", verificar_aislamiento(destino), flush=True)
    pasos_df = correr(destino)
    pasos_df.to_csv(destino.parent / "ensayo_pasos.csv", index=False)
    print(resumen(destino))
    despues = huellas(), instantanea()
    intacto = antes == despues
    if intacto:
        print("Este repositorio quedó intacto (archivos sellados y salidas de los notebooks).")
    else:
        cambios = sorted(
            k for k in set(antes[1]) | set(despues[1]) if antes[1].get(k) != despues[1].get(k)
        )
        print("¡CAMBIÓ ESTE REPOSITORIO! (¿alguien corrió algo aquí a la vez?)", cambios[:20])
    if not pasos_df["ok"].all():
        print(pasos_df.loc[~pasos_df["ok"], "error"].iloc[0])
    return 0 if intacto and pasos_df["ok"].all() else 1


if __name__ == "__main__":
    raise SystemExit(main())
