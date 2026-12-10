"""Auditoría manual del enlace: muestra, archivos y métricas (PLAN.md §7.4).

La auditoría es **ciega**: quien revisa usa la hoja de trabajo (`data/processed/auditoria_hoja.csv`,
que no se sube y no muestra etiquetas ni estratos) y anota en `data/manual/auditoria_respuestas.csv`.
Las etiquetas y los estratos de cada caso están en `data/manual/auditoria_enlace.csv`. Los dos
archivos publicados se unen por `id_cifrado`, el SHA-256 del `id` con una sal que vive en `.env`.
Así se pueden recalcular las métricas sin el `id` original y **sin la sal**.

La sal solo protege que la auditoría sea ciega. Por eso:

- quien no tiene la sal usa los archivos publicados y no los regenera (`sal()` ya no inventa una
  sal nueva, que daría otros `id_cifrado` y rompería la unión con las respuestas). Quien la tiene
  los regenera con `archivos.escribir_o_verificar`, que nunca los sobrescribe;
- al cerrar el Gate 0 la sal se publica (PLAN.md D20), para que cualquiera pueda rehacer la muestra.
"""

import hashlib
import secrets
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from cafes import config

CUOTAS = {"E1": 60, "E2a": 20, "E2b": 20, "E3": 20, "E4": 80}
"""Casos por estrato. E2 (40) se reparte en mitades para sobremuestrear los posibles reemplazos."""

DOBLE_REVISION = 40
"""Casos que revisan dos personas por separado, para el kappa de Cohen."""

ESTADOS = [
    "opera_mismo_negocio",
    "cambio_nombre_mismo_negocio",
    "cerro_local_vacio",
    "otro_negocio_en_el_local",
    "se_mudo",
    "no_verificable",
]

VERDAD = {
    "opera_mismo_negocio": 1,
    "cambio_nombre_mismo_negocio": 1,
    "cerro_local_vacio": 0,
    "otro_negocio_en_el_local": 0,
    "se_mudo": 0,
    "no_verificable": np.nan,
}
"""Estado real → sobrevivió (1) o cerró (0). Fijado antes de la auditoría. "Se mudó" cuenta como
cierre porque la pregunta es si el negocio sobrevive **en esa ubicación**."""

COLUMNAS_RESPUESTA = [
    "id_cifrado",
    "revision",
    "revisor",
    "fecha_revision",
    "anio_imagen_inicial",
    "anio_imagen_final",
    "estado_real",
    "cafeteria_en_sitio_final",
    "confianza",
    "nota",
]


RUTA_SAL = config.MANUAL / "auditoria_sal.txt"
"""La sal publicada al cerrar el Gate 0 (D20), para que cualquiera pueda rehacer la muestra."""


def sal_publicada(ruta: Path = RUTA_SAL) -> str | None:
    """La sal de `data/manual/auditoria_sal.txt`: su primera línea que no es comentario, o None."""
    if not Path(ruta).exists():
        return None
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        if linea.strip() and not linea.lstrip().startswith("#"):
            return linea.strip()
    return None


def sal(
    ruta_env: Path | None = None, crear: bool = False, ruta_publicada: Path = RUTA_SAL
) -> str | None:
    """Devuelve la sal de `CAFES_SAL` (variable de entorno o `.env`) o, si no, la publicada.

    Todo el equipo debe usar **la misma** sal para que coincidan los `id_cifrado`. Durante la
    auditoría se compartió por un canal privado; al cerrar el Gate 0 se publicó en
    `data/manual/auditoria_sal.txt` (D20).

    Args:
        ruta_env: el archivo `.env`; por omisión, el de la raíz del proyecto.
        crear: si no hay sal en ningún lado, crea una nueva y la guarda en `.env`. Solo se usó la
            primera vez que se generó la muestra; con `False` (por omisión) devuelve None.
        ruta_publicada: el archivo de la sal publicada.

    Raises:
        ValueError: si la sal de `.env` y la publicada no coinciden.
    """
    ruta_env = ruta_env or config.RAIZ / ".env"
    valor = config.variable_entorno("CAFES_SAL", ruta_env)
    publicada = sal_publicada(ruta_publicada)
    if valor and publicada and valor != publicada:
        raise ValueError("La sal de .env no es la publicada en data/manual/auditoria_sal.txt")
    if valor or publicada or not crear:
        return valor or publicada
    nueva = secrets.token_hex(16)
    with open(ruta_env, "a", encoding="utf-8") as f:
        f.write(f"CAFES_SAL={nueva}\n")
    return nueva


def cifrar_id(ids: pd.Series, la_sal: str) -> pd.Series:
    """SHA-256 de `sal + id`, recortado a 16 caracteres hexadecimales (suficiente para unos miles de casos)."""
    return ids.astype(str).map(lambda i: hashlib.sha256(f"{la_sal}{i}".encode()).hexdigest()[:16])


def muestra_auditoria(etiquetas: pd.DataFrame, semilla: int = config.SEMILLA) -> pd.DataFrame:
    """Muestra estratificada de la auditoría y los casos de doble revisión.

    Si un estrato tiene menos casos que su cuota, se toman todos. Lo que falte de E2a pasa a E2b,
    y lo que falte de E1, E2 o E3 pasa a E4 (PLAN.md §7.4).

    Args:
        etiquetas: la salida de `enlace.etiquetar`, con la columna `estrato`.
        semilla: semilla del muestreo.

    Returns:
        Las filas muestreadas, con `doble_revision` (bool) y `orden` (posición aleatoria en la hoja).
    """
    rng = np.random.default_rng(semilla)
    pobl = etiquetas["estrato"].value_counts()
    cuotas = dict(CUOTAS)
    falta = max(0, cuotas["E2a"] - pobl.get("E2a", 0))
    cuotas["E2a"] -= falta
    cuotas["E2b"] += falta
    sobrante = 0
    for e in ("E1", "E2b", "E3"):
        falta = max(0, cuotas[e] - pobl.get(e, 0))
        cuotas[e] -= falta
        sobrante += falta
    cuotas["E4"] = min(cuotas["E4"] + sobrante, pobl.get("E4", 0))

    partes = []
    for e, n in cuotas.items():
        grupo = etiquetas.index[etiquetas["estrato"] == e]
        partes.append(etiquetas.loc[rng.choice(grupo, size=n, replace=False)])
    m = pd.concat(partes)

    # Doble revisión: proporcional al tamaño de cada estrato en la muestra.
    prop = m["estrato"].value_counts(normalize=True)
    n_doble = (prop * DOBLE_REVISION).round().astype(int)
    doble = []
    for e, n in n_doble.items():
        grupo = m.index[m["estrato"] == e]
        doble.extend(rng.choice(grupo, size=min(n, len(grupo)), replace=False))
    m["doble_revision"] = m.index.isin(doble)
    m["orden"] = rng.permutation(len(m)) + 1
    return m.sort_values("orden")


def archivos_auditoria(
    muestra: pd.DataFrame,
    cohorte: pd.DataFrame,
    la_sal: str,
    direcciones: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Arma los tres archivos de la auditoría.

    Args:
        muestra: la de `muestra_auditoria`.
        cohorte: la cohorte A completa (con nombre y coordenadas de 2020).
        la_sal: la sal de `CAFES_SAL`.
        direcciones: opcional, la de `denue.direcciones("2020_11")`. Solo va a la hoja privada:
            ayuda a encontrar el local cuando las coordenadas están corridas.

    Returns:
        - `etiquetas_pub`: `id_cifrado`, estrato, doble revisión y las cuatro etiquetas (se publica).
        - `hoja`: lo que ve quien audita, una fila por revisión (240): orden, `id_cifrado`,
          revisión, nombre y coordenadas de 2020, un enlace a Google Maps para abrirlo **a mano**
          y las columnas de respuesta vacías. Sin etiquetas ni estrato. No se publica: se comparte
          con el equipo en una hoja de cálculo privada.
        - `respuestas`: la plantilla vacía de respuestas, una fila por revisión (se publica).
    """
    idc = cifrar_id(muestra["id"], la_sal)
    etiquetas_pub = pd.DataFrame(
        {
            "id_cifrado": idc,
            "estrato": muestra["estrato"].astype(str),
            "doble_revision": muestra["doble_revision"],
            "y_id": muestra["y_id"],
            "y_enlace_rs": muestra["y_enlace_rs"],
            "y_enlace_rc": muestra["y_enlace_rc"],
            "y_sitio": muestra["y_sitio"],
        }
    ).sort_values("id_cifrado")
    c = cohorte.loc[muestra.index]
    casos = pd.DataFrame(
        {
            "orden": muestra["orden"].to_numpy(),
            "id_cifrado": idc.to_numpy(),
            "doble_revision": muestra["doble_revision"].to_numpy(),
            "nombre_2020": c["nom_estab"].to_numpy(),
            "lat_2020": c["lat"].round(6).to_numpy(),
            "lon_2020": c["lon"].round(6).to_numpy(),
        }
    )
    if direcciones is not None:  # antes de ordenar: las columnas siguen el orden de `muestra`
        d = direcciones.assign(id=direcciones["id"].astype(str)).drop_duplicates("id")
        d = d.set_index("id").reindex(muestra["id"].astype(str).to_numpy())
        if d["direccion"].isna().any():  # una unión fallida no debe dejar la hoja sin direcciones
            raise ValueError(f"Faltan direcciones de {int(d['direccion'].isna().sum())} casos")
        casos["direccion_2020"] = d["direccion"].to_numpy()
        casos["en_plaza_o_mercado"] = (
            d["en_plaza_o_mercado"].map({True: "si", False: "no"}).to_numpy()
        )
    casos = casos.sort_values("orden")
    filas = []
    for _, f in casos.iterrows():
        for rev in (1, 2) if f["doble_revision"] else (1,):
            filas.append({**f.to_dict(), "revision": rev})
    hoja = pd.DataFrame(filas)
    hoja["maps_2020"] = [
        f"https://www.google.com/maps/search/?api=1&query={la:.6f},{lo:.6f}"
        for la, lo in zip(hoja["lat_2020"], hoja["lon_2020"], strict=True)
    ]
    for col in COLUMNAS_RESPUESTA:
        if col not in hoja:
            hoja[col] = pd.NA
    hoja = hoja.drop(columns=["doble_revision"])
    respuestas = hoja[["id_cifrado", "revision"]].reindex(columns=COLUMNAS_RESPUESTA)
    return etiquetas_pub, hoja, respuestas


# --- Métricas (se usan cuando la auditoría esté completa) -------------------------------------


def _metricas_ponderadas(y: np.ndarray, t: np.ndarray, w: np.ndarray) -> dict[str, float]:
    """Precision y recall de "cerró" (0) y de "sobrevivió" (1), con pesos por caso."""
    out = {}
    for nombre, clase in (("cerro", 0), ("sobrevivio", 1)):
        tp = np.sum(w * ((y == clase) & (t == clase)))
        out[f"precision_{nombre}"] = tp / np.sum(w * (y == clase)) if np.any(y == clase) else np.nan
        out[f"recall_{nombre}"] = tp / np.sum(w * (t == clase)) if np.any(t == clase) else np.nan
    for nombre in ("cerro", "sobrevivio"):
        p, r = out[f"precision_{nombre}"], out[f"recall_{nombre}"]
        out[f"f1_{nombre}"] = 2 * p * r / (p + r) if (p + r) > 0 else np.nan
    return out


def metricas_auditoria(
    casos: pd.DataFrame,
    etiqueta: str,
    poblacion: pd.Series,
    n_boot: int = 2000,
    semilla: int = config.SEMILLA,
) -> pd.DataFrame:
    """Precision, recall y F1 ponderados por estrato, con IC por bootstrap estratificado y cotas.

    Args:
        casos: una fila por caso auditado (primera revisión o la resuelta), con `estrato`,
            `estado_real` y la columna de la etiqueta.
        etiqueta: `y_id`, `y_enlace_rs`, `y_enlace_rc` o `y_sitio`.
        poblacion: tamaño de cada estrato en la cohorte completa.
        n_boot: réplicas del bootstrap.
        semilla: semilla del bootstrap.

    Returns:
        Una fila por métrica con: estimación, IC al 95% y las cotas que resultan de contar todos
        los no verificables como acierto o como error.
    """
    rng = np.random.default_rng(semilla)
    t_full = casos["estado_real"].map(VERDAD).to_numpy(dtype=float)
    y_full = casos[etiqueta].to_numpy(dtype=float)
    est = casos["estrato"].astype(str).to_numpy()

    def calcular(idx, t):
        """Métricas ponderadas con los casos `idx` y la verdad `t`, sin los no verificables."""
        ok = ~np.isnan(t[idx])
        e = est[idx][ok]
        n_h = pd.Series(e).value_counts()
        w = np.array([poblacion[x] / n_h[x] for x in e])
        return _metricas_ponderadas(y_full[idx][ok], t[idx][ok], w)

    todos = np.arange(len(casos))
    base = calcular(todos, t_full)
    boots = []
    grupos = [np.flatnonzero(est == e) for e in np.unique(est)]
    for _ in range(n_boot):
        idx = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in grupos])
        boots.append(calcular(idx, t_full))
    boots = pd.DataFrame(boots)

    nv = np.isnan(t_full)
    t_opt = np.where(nv, y_full, t_full)  # no verificables como acierto
    t_pes = np.where(nv, 1 - y_full, t_full)  # no verificables como error
    opt, pes = calcular(todos, t_opt), calcular(todos, t_pes)
    filas = []
    for k, v in base.items():
        filas.append(
            {
                "etiqueta": etiqueta,
                "metrica": k,
                "estimacion": v,
                "ic_inf": boots[k].quantile(0.025),
                "ic_sup": boots[k].quantile(0.975),
                "cota_si_nv_aciertan": opt[k],
                "cota_si_nv_fallan": pes[k],
                "no_verificables": int(nv.sum()),
            }
        )
    return pd.DataFrame(filas)


def kappa_concordancia(respuestas: pd.DataFrame) -> dict[str, float]:
    """Kappa de Cohen entre las dos revisiones de los casos dobles.

    Se calcula sobre sobrevivió/cerró, sin los no verificables, y como dato secundario sobre
    las 6 categorías.
    """
    r1 = respuestas[respuestas["revision"] == 1].set_index("id_cifrado")["estado_real"]
    r2 = respuestas[respuestas["revision"] == 2].set_index("id_cifrado")["estado_real"]
    comunes = r1.index.intersection(r2.index)
    a, b = r1.loc[comunes], r2.loc[comunes]
    va, vb = a.map(VERDAD), b.map(VERDAD)
    ok = va.notna() & vb.notna()
    return {
        "n": int(len(comunes)),
        "kappa_binario": cohen_kappa_score(va[ok], vb[ok]) if ok.sum() > 1 else np.nan,
        "kappa_6_categorias": cohen_kappa_score(a, b) if len(comunes) > 1 else np.nan,
    }


def mitades(casos: pd.DataFrame, semilla: int = config.SEMILLA) -> pd.Series:
    """Asigna cada caso a la mitad "decidir" o "medir", al azar dentro de cada estrato (regla de reemplazo)."""
    rng = np.random.default_rng(semilla + 1)
    mitad = pd.Series("medir", index=casos.index)
    for _, g in casos.groupby("estrato", observed=True):
        elegidos = rng.choice(g.index, size=len(g) // 2, replace=False)
        mitad.loc[elegidos] = "decidir"
    return mitad


# --- Decisión del Gate 0 (PLAN.md §7.4 y §7.5), fijada antes de ver las respuestas -------------

KAPPA_META = 0.7
"""Concordancia mínima esperada entre las dos revisiones (kappa de Cohen sobre sobrevivió/cerró)."""

UMBRAL_CONDICION_1 = 0.90
"""Condición 1 (D17): las cuatro cifras de la etiqueta principal, en estimación puntual."""

UMBRAL_LIMITACION = 0.85
"""D17: si el límite inferior del IC de alguna cifra queda debajo, se declara como limitación."""

EMPATE_F1 = 0.02
"""Etiqueta principal: hay empate si |ΔF1| en "cerró" es menor que esto."""

ORDEN_SIMPLICIDAD = ["y_id", "y_enlace", "y_sitio"]
"""En empate gana la más simple, en este orden."""

REGLA_EN_EMPATE = "cierre"
"""Regla de "posible reemplazo" si en la mitad que decide sobrevive exactamente la mitad. Un enlace
por `id` con otro nombre y otra razón social se lee por omisión como otro negocio; la auditoría
tiene que mostrar que la mayoría sobrevivió para tratarlos como supervivencia."""


def desacuerdos(respuestas: pd.DataFrame) -> pd.Index:
    """`id_cifrado` de los casos dobles cuyas dos revisiones no coinciden en sobrevivió/cerró.

    Que una diga `no_verificable` y la otra no también es desacuerdo.
    """
    r = respuestas.assign(v=respuestas["estado_real"].map(VERDAD))
    r1 = r[r["revision"] == 1].set_index("id_cifrado")["v"]
    r2 = r[r["revision"] == 2].set_index("id_cifrado")["v"]
    comunes = r1.index.intersection(r2.index)
    a, b = r1.loc[comunes], r2.loc[comunes]
    distintos = ~((a == b) | (a.isna() & b.isna()))
    return comunes[distintos.to_numpy()]


def casos_resueltos(
    respuestas: pd.DataFrame, resoluciones: pd.DataFrame | None = None
) -> pd.DataFrame:
    """Una respuesta por caso: la de la revisión 1, o la de la tercera persona si hubo desacuerdo.

    Args:
        respuestas: las 240 filas de `auditoria_respuestas.csv`, completas.
        resoluciones: `data/manual/auditoria_resoluciones.csv` (mismas columnas, `revision` = 3),
            con un caso por cada desacuerdo.

    Raises:
        ValueError: si falta la resolución de algún desacuerdo.
    """
    faltan = desacuerdos(respuestas)
    if resoluciones is not None and len(resoluciones):
        faltan = faltan.difference(pd.Index(resoluciones["id_cifrado"]))
    if len(faltan):
        raise ValueError(f"Faltan {len(faltan)} resoluciones de desacuerdos (tercera persona)")
    casos = respuestas[respuestas["revision"] == 1].set_index("id_cifrado")
    if resoluciones is not None and len(resoluciones):
        res = resoluciones.set_index("id_cifrado")
        casos.loc[res.index, res.columns.intersection(casos.columns)] = res[
            res.columns.intersection(casos.columns)
        ]
    return casos.reset_index()


def regla_reemplazo(casos: pd.DataFrame, semilla: int = config.SEMILLA) -> dict:
    """Decide con una mitad de la auditoría cómo tratar los "posibles reemplazos" y la mide con la otra.

    Los posibles reemplazos son los casos en que `y_enlace_rs` y `y_enlace_rc` difieren. Si en la
    mitad que decide (sin los no verificables) sobrevivió más de la mitad, la regla es
    "supervivencia" (`y_enlace_rs`); si sobrevivió menos, "cierre" (`y_enlace_rc`); en empate,
    `REGLA_EN_EMPATE`.

    Args:
        casos: una fila por caso, con `estrato`, `estado_real`, `y_enlace_rs` e `y_enlace_rc`.
        semilla: la de `mitades`.

    Returns:
        La regla, la variante elegida y los conteos de cada mitad, incluido el acierto de la regla
        en la mitad que mide.
    """
    casos = casos.sort_values("id_cifrado").reset_index(drop=True)
    mitad = mitades(casos, semilla)
    v = casos["estado_real"].map(VERDAD)
    pr = casos["y_enlace_rs"] != casos["y_enlace_rc"]
    dec = pr & (mitad == "decidir") & v.notna()
    med = pr & (mitad == "medir") & v.notna()
    sobrevive = v[dec].mean() if dec.any() else np.nan
    if np.isnan(sobrevive) or sobrevive == 0.5:
        regla = REGLA_EN_EMPATE
    else:
        regla = "supervivencia" if sobrevive > 0.5 else "cierre"
    variante = "y_enlace_rs" if regla == "supervivencia" else "y_enlace_rc"
    return {
        "regla": regla,
        "variante": variante,
        "n_decidir": int(dec.sum()),
        "sobrevivio_decidir": float(sobrevive),
        "n_medir": int(med.sum()),
        "acierto_medir": float((casos.loc[med, variante] == v[med]).mean())
        if med.any()
        else np.nan,
        "no_verificables": int((pr & v.isna()).sum()),
    }


def elegir_etiqueta(metricas: pd.DataFrame) -> str:
    """Etiqueta principal: la de mayor F1 en "cerró"; en empate (< `EMPATE_F1`), la más simple.

    Args:
        metricas: la tabla de `metricas_auditoria` para `y_id`, `y_enlace` e `y_sitio`.
    """
    f1 = metricas[metricas["metrica"] == "f1_cerro"].set_index("etiqueta")["estimacion"]
    f1 = f1.reindex(ORDEN_SIMPLICIDAD)
    mejor = f1.max()
    return next(e for e in ORDEN_SIMPLICIDAD if f1[e] > mejor - EMPATE_F1)


def condicion_1(metricas: pd.DataFrame, etiqueta: str) -> pd.DataFrame:
    """Las cuatro cifras de la condición 1 (D17) para la etiqueta principal, con su IC y sus cotas."""
    cifras = ["precision_cerro", "recall_cerro", "precision_sobrevivio", "recall_sobrevivio"]
    t = metricas[(metricas["etiqueta"] == etiqueta) & metricas["metrica"].isin(cifras)].copy()
    t["cumple"] = t["estimacion"] >= UMBRAL_CONDICION_1
    t["limitacion"] = t["ic_inf"] < UMBRAL_LIMITACION
    return t.set_index("metrica").loc[cifras].reset_index()


def validar_y_sitio(casos: pd.DataFrame) -> dict:
    """Plan B: cuánto coincide `y_sitio` con lo que vio quien audita (`cafeteria_en_sitio_final`)."""
    visto = casos["cafeteria_en_sitio_final"].map({"si": 1, "no": 0})
    ok = visto.notna()
    return {
        "n": int(ok.sum()),
        "coincide": float((casos.loc[ok, "y_sitio"] == visto[ok]).mean()) if ok.any() else np.nan,
    }


def decidir_gate0(
    respuestas: pd.DataFrame,
    etiquetas_pub: pd.DataFrame,
    poblacion: pd.Series,
    resoluciones: pd.DataFrame | None = None,
    n_boot: int = 2000,
) -> dict:
    """Todo el cálculo de la condición 1 del Gate 0, en el orden de la §7.4.

    1. Concordancia (kappa) de los 40 casos dobles.
    2. Una respuesta por caso (la de la tercera persona en los desacuerdos).
    3. Regla de "posible reemplazo" con una mitad, medida con la otra; con ella queda `y_enlace`.
    4. Precision, recall y F1 de cada etiqueta, ponderados por estrato, con IC y cotas.
    5. Etiqueta principal y las cuatro cifras de la condición 1.

    Returns:
        `kappa`, `regla`, `metricas`, `etiqueta`, `condicion_1`, `cumple` y `y_sitio`.
    """
    kappa = kappa_concordancia(respuestas)
    casos = casos_resueltos(respuestas, resoluciones).merge(etiquetas_pub, on="id_cifrado")
    regla = regla_reemplazo(casos)
    casos["y_enlace"] = casos[regla["variante"]]
    metricas = pd.concat(
        [
            metricas_auditoria(casos, y, poblacion, n_boot=n_boot)
            for y in ["y_id", "y_enlace", "y_sitio", "y_enlace_rs", "y_enlace_rc"]
        ],
        ignore_index=True,
    )
    etiqueta = elegir_etiqueta(metricas[metricas["etiqueta"].isin(ORDEN_SIMPLICIDAD)])
    c1 = condicion_1(metricas, etiqueta)
    return {
        "kappa": kappa,
        "regla": regla,
        "metricas": metricas,
        "etiqueta": etiqueta,
        "condicion_1": c1,
        "cumple": bool(c1["cumple"].all()),
        "y_sitio": validar_y_sitio(casos),
    }
