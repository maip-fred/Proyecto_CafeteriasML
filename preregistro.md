# Preregistro

Lo que aquí se escribe se fija **antes** de abrir el test (Fase 3, tag `preregistro`). Después ya no se cambia. Si algo tuviera que cambiar, se agrega una nota fechada que explique por qué, y ese análisis se reporta como exploratorio.

**Fecha del commit de preregistro:** 2026-12-10, 13:15 (tag `preregistro`). El modelo se congeló ese día a las 17:44 (tag `modelo-congelado`) y el test se abrió a las 18:13.

*Nota del 2026-12-10, después de abrir el test: en una revisión final se completaron esta fecha y la tabla de la §4, que habían quedado sin llenar, y se quitaron avisos de «se llena después». Ningún criterio, regla, lista ni hash cambió (`git diff preregistro -- preregistro.md` muestra cada cambio). Un conteo de la §7 se dejó como se escribió: dice que el paso 1 deja 50 variables, y son 51 con la afluencia del Metro, que se agregó antes de congelar la lista (D25).*

## 1. Criterios de éxito y fórmulas

*Escrito en la Fase 1 (2026-12-08, `01_negocio.ipynb`). Se congela con el tag `preregistro` en la Fase 3.*

Todos se miden en test, con IC por bootstrap de bloques (al 95%; unilateral en T0 y N1, D21), en los **puntos de operación fijados en la §10**. El máximo de la curva de beneficio en test es solo descriptivo.

| # | Criterio mínimo | Meta |
|---|---|---|
| T0 | **El modelo ordena mejor que el azar:** AUC > 0.5, con un IC unilateral al 95% que excluye 0.5, con todo el test (D21). El IC es el **límite t** del bootstrap por bloques (resultado de la calibración, abajo) | — |
| N1 | ΔVE_10 > 0 con un IC **unilateral** al 95% (límite t) que excluye el 0, en el escenario base (D21) | Cierre del top 10% ≤ 0.8 × el cierre del test |
| N2 | VE_top 10 > 0 con la tasa desfavorable (r = 15% real): p̄_top 10 > 0.598 | VE_top 10 > 0 también con el horizonte corto (n = 3 años): p̄_top 10 > 0.697 |
| N3 | VE_top 10 del modelo > VE_top 10 de B1, de B2a y de B2b (estimación puntual) | IC de la diferencia con B1 que excluye el 0 |
| T1 | Log-loss del modelo < log-loss de B0 | IC de la diferencia que excluye el 0 |
| T2 | AUC del modelo mayor que el de B1, el de B2a **y** el de B2b, cada diferencia con un IC pareado por bloques que excluye el 0 | — |
| T3 | ECE ≤ 0.05 en estimación puntual, con su IC | ECE ≤ 0.03 |
| T4 | Las cuatro cifras de precision y recall de la etiqueta ≥ 0.90 (Gate 0, D17) | ≥ 0.95 |

**Fórmulas** (`finanzas.py`):

- p̄ es la supervivencia observada del test; p̄_top 10 es la del 10% del test con mayor p del modelo.
- ΔVE_10 = (p̄_top 10 − p̄)·(G + V5 − R).
- VE_top 10 = p̄_top 10·(G + V5 − R) − (I − R). VE_azar = p̄·(G + V5 − R) − (I − R).
- Valor de la política con la opción de no abrir: max(VE_top 10, 0) − max(VE_azar, 0).
- ECE = Σ_b (n_b / N)·|ȳ_b − p̄_b|, con 10 bins de igual ancho.
- **El bootstrap por bloques tiene un límite:** con 12 bloques de test hay pocas combinaciones distintas, y el intervalo percentil puede salir más estrecho de lo que debería. La calibración de abajo lo midió y lo corrigió con el intervalo t. Además, se reportan los intervalos de la CV (error estándar entre folds) y la CV anidada.
- **Calibración del bootstrap (PENDIENTES #43; regla fijada el 2026-12-09, antes de correr la simulación y antes de ver la etiqueta):** se simulan 400 tests falsos de 12 bloques tomados del entrenamiento, calificados con scores sin ninguna relación con la etiqueta (uno independiente por cafetería y otro que se parece dentro de cada bloque), con las cuatro etiquetas candidatas y 500 réplicas (`criterios.calibrar_bootstrap`, notebook `05` §0). Con un método bien calibrado, T0 y N1 "excluyen" alrededor de 5% de las veces.
    - Si en **todas** las combinaciones el límite inferior del IC exacto al 95% de la tasa de falsos positivos de T0 y de N1 queda en 5% o menos, se conserva el **percentil 5 del bootstrap**.
    - Si no, T0 y N1 usan el **límite t**: estimación − t(0.95, G − 1) × el error estándar del bootstrap, con G = 12 bloques, siempre que su propia calibración cumpla la misma regla.
    - Si ninguno de los dos cumple, se usa el más conservador y se declara como limitación.
    - El resultado se anota aquí, con su fecha, antes de abrir el test.
    - **Resultado (2026-12-09, 19:13 CST; antes de ver la etiqueta congelada y con el test sellado; `reports/tablas/calibracion_bootstrap.csv`):**
        - **El percentil 5 no cumple.** Con el score independiente, T0 dijo "hay señal" entre 6.2% y 8.2% de las veces según la etiqueta, y el mayor límite inferior de su IC fue 0.057.
        - **El límite t sí cumple:** su mayor tasa fue 6.5% y el mayor límite inferior, 0.043.
        - **Por lo tanto, T0 y N1 se deciden con el límite t.** Su condición fue que el límite t cumpliera la regla, y la cumplió.
    - **Precisión de coherencia (misma fecha, antes de ver la etiqueta):** los demás IC que deciden un criterio también son t: estimación ± t(0.975, G − 1) × el error estándar del bootstrap (`criterios.intervalo_t`). Son la meta de N3, la meta de T1, T2 y H5. Motivo: si el percentil es optimista en una cola, también lo es en un intervalo de dos colas, y no tendría sentido corregir solo T0 y N1. Los IC percentiles se siguen reportando, y son los que se muestran para N2 y T3, que se deciden con la estimación puntual.
- **Empates (precisión del 2026-12-09, antes de ver la etiqueta):** si el corte del top k cae dentro de un grupo de cafeterías con la misma p, ese grupo entra con un peso proporcional a los lugares que quedan, es decir, el valor esperado de desempatar al azar (`evaluacion.media_top`). Importa en modelos con pocos valores distintos de p, como el árbol M2; sin empates, es la media de las round(k·n) cafeterías con mayor p.
- **Umbrales de N2 (D18, `finanzas.umbrales_n2`):** t\* con r = 15% real (extremo alto de D4) = **0.598**; t\* con n = 3 años (extremo corto de D3), expresado como supervivencia a 5 años con p_n = p5^(n/5) = **0.697**. Se decide con la estimación puntual de p̄_top 10 y se reporta su IC. Mandan los valores exactos que calcula la fórmula (0.5976 y 0.6974); 0.598 y 0.697 son su redondeo.
- **Malla de (I, G):** solo descriptiva (mapa de calor de la §12.3 del plan), con los 7 valores de `finanzas.ESCALAS_MALLA` (0.5 a 2 en escala logarítmica).

**Segunda fuente de evidencia (D21).** Las predicciones fuera de fold de una **CV espacial anidada** en el entrenamiento (`PLAN.md` §11.1). En cada fold externo se repite toda la selección usando solo los folds internos: los pasos 2 y 3 de la selección de variables (con la regla D23 de la §7), Optuna, la calibración y la regla de un error estándar. Así, esas predicciones no participaron ni en elegir las variables ni en elegir el modelo. *(Precisión del 2026-12-09, antes de ver la etiqueta: la primera versión del código no repetía la selección de variables; lo detectó la revisión independiente del PR #20.)*

**Cómo se lee el resultado** (fijado antes de ver el test):

| T0 en test | N1 en test | N1 en la CV anidada | Lectura |
|---|---|---|---|
| Excluye 0.5 | Excluye 0 | — | **Concluyente:** el modelo ordena y el top 10% gana más que el azar |
| Excluye 0.5 | No excluye 0 | Excluye 0 | **El modelo ordena; la ganancia del top 10% es sugerente:** positiva en la CV anidada, sin confirmar en el test |
| Excluye 0.5 | No excluye 0 | No excluye 0 | El modelo ordena, pero su ganancia en el top 10% no se pudo medir |
| No excluye 0.5 | — | — | **No concluyente:** no hay evidencia de que el modelo ordene mejor que el azar |

Siempre se reportan también el top 20% y ΔVE_10 en pesos con su IC.

## 2. Efecto mínimo detectable

**Fórmula.** p̄_top 10 − p̄ = 0.9·(p̄_top 10 − p̄_resto). Con varianza binomial y muestreo independiente:

EE = √(0.81·p(1 − p)·(1/(0.1n) + 1/(0.9n))), con p = 0.5 (el caso de mayor varianza).

N1 es unilateral (D21): el efecto mínimo detectable con 80% de poder y α = 0.05 es (1.645 + 0.842)·EE (`finanzas.efecto_minimo_detectable`). Entre paréntesis, la versión bilateral anterior.

| Muestra | n | Top 10% | Efecto mínimo detectable | Poder para la meta (10 puntos) |
|---|---|---|---|---|
| Test, 15% de A | 502 | 50 | 16.6 puntos (18.8) | 0.44 |
| **Test, 20% de A** | **669** | **67** | **14.4 puntos (16.2)** | **0.53** |
| Test, 25% de A | 836 | 84 | 12.9 puntos (14.5) | 0.61 |
| CV anidada, si la banda quita mucho | 2,000 | 200 | 8.3 puntos (9.4) | 0.91 |
| CV anidada | 2,500 | 250 | 7.5 puntos (8.4) | 0.95 |

*Fuente: elaboración propia (`reports/tablas/negocio_mde.csv`). A tiene 3,345 cafeterías (Gate 0).*

**Consecuencias, escritas antes de ver el test:**

- El bootstrap por bloques ensancha los IC: estas cifras son una **cota inferior** del efecto detectable.
- La meta de N1 (unos 10 puntos) se detectaría en el test poco más de la mitad de las veces aunque fuera real. Un N1 "no concluyente" en el test **no** se leerá como prueba de que el modelo no sirve; para eso están T0 y la lectura con la CV anidada de la §1.

**Poder según qué tan bien ordene el modelo** (`finanzas.simular_poder`; modelo probit con tasa base 0.5 y muestreo independiente, 2,000 réplicas, semilla 2026; `reports/tablas/negocio_poder_simulado.csv`):

| AUC del modelo | Mejora del top 10% | N1 bilateral (antes), test | N1 unilateral, test | T0, test | N1 unilateral, CV anidada (2,500) |
|---|---|---|---|---|---|
| 0.55 | 7.8 puntos | 0.27 | 0.39 | 0.72 | 0.83 |
| 0.58 | 12.4 puntos | 0.58 | 0.71 | 0.97 | 0.99 |
| 0.60 | 15.4 puntos | 0.77 | 0.85 | 1.00 | 1.00 |
| 0.65 | 22.8 puntos | 0.99 | 0.99 | 1.00 | 1.00 |

La meta de N1 equivale a un AUC de apenas unos 0.56. Con bootstrap por bloques, el poder real es menor que el de esta tabla.

## 3. Etiqueta

**Etiqueta principal:** `y_id`

*`etiqueta.congelada()` lee esta línea: la selección con la etiqueta (§7) y el modelado solo corren cuando aquí aparezca la etiqueta elegida por la regla del Gate 0, entre comillas invertidas.*

## 4. Cohorte

*Completado el 2026-12-10, después de abrir el test. Los conteos son del Gate 0 (2026-12-08, `reports/tablas/gate0_embudo.csv`), y la cohorte quedó fija desde el 2026-12-09 con el SHA-256 de la §5.*

| Paso | Filtro | Quedan |
|---|---|---|
| 1 | Clase 722515 en el DENUE 11/2020 | 9,226 |
| 2 | Unidad fija (sin semifijos) | 7,752 |
| 3 | Coordenadas dentro de la CDMX | 7,738 |
| 4 | No es cadena | 7,145 |
| 5 | Entrante: su `id` no está en el DENUE 2015 | 3,394 |
| 6 | `fecha_alta` entre 2016-01 y 2019-11 | **3,345** |

## 5. Bloques de test

*Sellado el 2026-12-09 con `just sellar` (`particion.sellar`, D22), antes de terminar la auditoría del Gate 0.*

- **Bloques:** K-Means con K = 60 sobre las coordenadas de las 3,345 cafeterías de la cohorte A, en metros (EPSG:6372), con `random_state` = 2026. Cada cafetería va al centroide más cercano.
- **Regla, fijada antes de elegir:** 12 bloques al azar; el test tiene entre 15% y 25% de las cafeterías y una tasa de cierre a ±5 puntos de la global **con cada una de las cuatro etiquetas candidatas** (D22). Si una semilla no cumple, se prueba la siguiente.
- **Semillas probadas:** 2026, 2027, 2028. Cumplió la **2028** (todas en `data/manual/bloques_semillas.csv`).
- **Bloques de test:** 12, 18, 19, 23, 27, 30, 39, 48, 54, 55, 56, 58.
- **Test:** 690 cafeterías (20.6% de la cohorte).

| Etiqueta | Cierre global | Cierre del test | Diferencia (puntos) |
|---|---|---|---|
| `y_id` | 54.9% | 52.3% | -2.5 |
| `y_enlace_rs` | 52.4% | 50.4% | -2.0 |
| `y_enlace_rc` | 59.2% | 56.5% | -2.7 |
| `y_sitio` | 32.6% | 31.0% | -1.6 |

- **SHA-256 de `data/manual/bloques.csv`:** `9345dea8d5303f51590362d7bd1e2869db1ead60b2846d815e7ec3fce8a64aaa`
- **SHA-256 de `cohorte_a_completa.parquet`:** `a43fa4420ce0a9914cfc04c52cbdfcaedb294a82a52edc7d8bc008543ef5774c`

## 6. Bandas de exclusión

- **Externa (test):** se quitaron del entrenamiento las cafeterías a menos de **1,000 m** de una de test: 394 (14.8% del resto; el límite para bajar a 500 m era 25%).
- **Entrenamiento final:** **2,261 cafeterías.** Las predicciones fuera de fold de la CV anidada de la §1 serán de unas 2,261, entre las dos filas de la tabla de la §2 (2,000 y 2,500).
- **Interna (CV, §11.1 del plan):** `GroupKFoldConBanda(n_splits=5)` con `shuffle=True` y la `SEMILLA`; banda de 1 km, o de 500 m en un fold si la de 1 km dejara menos de 60% de su entrenamiento.
- Verificado por fuerza bruta con los datos reales: la distancia mínima entre una cafetería de entrenamiento y una de test es de 1,001 m.

## 7. Variables

*Reglas escritas el 2026-12-09, antes de correr los pasos que usan la etiqueta (`seleccion.py`, PLAN.md §10.4):*

1. **Paso 1 (sin la etiqueta, ya aplicado):** de cada par con |r| de Spearman > 0.9 se queda la variable que usa una hipótesis o un baseline (`seleccion.PROTEGIDAS`); si las dos o ninguna, la primera del diccionario. Salieron `cadenas_a1`, `internet_500` y `auto_500`; quedan 50 (`reports/tablas/seleccion_correlacion.csv`).
2. **Paso 2:** ruta L1 de una logística (`l1_ratios=(1,)`, `saga`, 20 valores de C, log-loss), con los folds de `GroupKFoldConBanda` del entrenamiento.
3. **Paso 3:** importancia por permutación (log-loss, 10 repeticiones) de un RF preliminar (500 árboles, `max_features="sqrt"`, `min_samples_leaf=10`) en los folds de validación.
*Sesgo menor, declarado:* la ruta L1 ajusta el preprocesamiento con todo el entrenamiento antes de su CV interna (como en M1, §8); solo afecta la elección de C.

4. **Regla final (D23, aprobada por el equipo el 2026-12-09):** una variable del paso 1 sale **solo si las dos señales coinciden** en que no aporta: la L1 la deja en cero en el C elegido **y** su importancia por permutación media es ≤ 0. Las protegidas se quedan siempre. La tabla se guarda en `reports/tablas/seleccion_variables.csv`.

La auditoría de fugas de cada variable está en `reports/tablas/auditoria_fugas.csv` (PLAN.md §10.3).

**Lista congelada** (la escribe `uv run python -m cafes.preregistro variables` después de correr los pasos 2 y 3 en `04_variables` §14; el notebook `05` solo entrena con esta lista y solo si la tabla conserva su SHA-256):

**Variables del modelo (37):** `comp_indep_a1`, `comp_indep_a3`, `dist_indep`, `cadenas_a2`, `cadenas_a3`, `dist_cadena`, `cadena_250`, `oficinas_a1`, `educ_a1`, `educ_a2`, `educ_a3`, `univ_a1`, `univ_a2`, `salud_a1`, `salud_a2`, `gimnasios_a2`, `comercio_a1`, `comercio_a3`, `restaurantes_a3`, `hoteles_a1`, `hoteles_a2`, `hoteles_a3`, `oficinas_pd_500`, `pob_diurna_500`, `delta_estab_500`, `cierre_hist_500`, `estrato`, `tiene_tel`, `tiene_correo`, `tiene_web`, `subtipo`, `multi_unidad`, `alcaldia`, `pob_500`, `escolaridad_500`, `dist_mb`, `n_est_800`

**SHA-256 de `reports/tablas/seleccion_variables.csv`:** `57b1d6284ac2bda12fccbae5c5a2be30a577f0c59c85b06b5a30961064e9bba5`

## 8. Modelos y regla de selección

*Escrito el 2026-12-09, antes de entrenar con la etiqueta (`modelos.py`, `baselines.py`, PLAN.md §11). El código se probó solo con etiquetas al azar.*

- **Validación:** `GroupKFoldConBanda(n_splits=5)` de la §6; los mismos folds para modelos y baselines. **Aviso de fuga:** si un modelo da AUC > 0.85 en la CV, se detiene el trabajo.
- **Baselines** (no compiten en la regla): B0, la tasa del entrenamiento del fold; B1, logística sobre `pob_diurna_500` con su preprocesamiento de M1 (log(1 + x) y estandarización, que no cambian el AUC); B2a, el score AHP del paper (pesos 41.9 / 26.3 / 16.0 / 9.7 / 6.2, signos de la p. 170, z-scores del fold); B2b, logística sobre la probabilidad fuera de fold de "aquí hay una cadena" de un LightGBM de hiperparámetros fijos (`baselines.PARAMS_B2B`), entrenado con todas las cafeterías fijas de t0 de los bloques de entrenamiento de los otros folds y solo con variables de ubicación.
- **Modelos y espacios:** los de la §11.3 del plan, con los valores de `modelos.Ajustes()` (100 trials de Optuna con `TPESampler(seed=2026)` y `MedianPruner`; 500 árboles en M3; hasta 2,000 en M4 con early stopping de 50 en el 15% de los bloques del entrenamiento del fold). M2: profundidad máxima 5 y `ccp_alpha` elegido entre 20 cuantiles de su ruta de poda. Los estudios se guardan en `reports/optuna/` y, si existen, se cargan sin volver a optimizar.
- **Calibración:** para cada modelo, sin calibrar, Platt o isotónica, la de menor log-loss con el calibrador ajustado en 4 folds y medido en el quinto. Las probabilidades se acotan a [0.001, 0.999].
- **Regla de selección:** gana el menor log-loss medio; si uno más simple queda a menos de un error estándar, gana el más simple (M1 < M2 < M3 < M4a < M4b). El modelo final se reentrena con todo el entrenamiento (en boosting, con la mediana de los árboles de los 5 folds) y el calibrador con todas las predicciones fuera de fold.
- **CV anidada (D21):** en cada fold externo se repite toda la selección, incluidos los pasos 2 y 3 de la selección de variables y sin baselines, y el elegido predice ese fold.
- **Estudios de Optuna y caché:** se guardan en una carpeta con la huella del experimento (datos, etiqueta, variables, ajustes, semilla y código), así que un cambio nunca reutiliza un estudio viejo.

## 9. Escenario financiero base

| Supuesto | Valor base | Rango | Fuente |
|---|---|---|---|
| Tasa de descuento | 10% real anual | 4% a 15% real | D4 (Banxico y Damodaran) |
| Horizonte | 5 años | 3 y 7, con p_n = p5^(n/5) | D3 |
| π, utilidad económica anual | $245,911 en pesos de 2024 ($182,103 en pesos de 2018) | 0.5× a 2× | CE 2019, estrato 0–10 (D19), e INPC |
| I, inversión inicial | $492,608 en pesos de 2024 ($364,787 en pesos de 2018): activos fijos + 2 meses de gastos | 0.5× a 2× | CE 2019, estrato 0–10 (D19), e INPC |
| G = π × FA(10%, 5) | $932,196 en pesos de 2024 ($690,312 en pesos de 2018; FA = 3.7908) | según π, r y n | Propia |
| R, recuperación al cerrar | 0 | 0 a 30% de I | Supuesto del equipo |
| V5, valor residual | 0 | 0 a $210,390 en pesos de 2024 (Q000A − 5·Q000B) | CE 2019 |

Los pesos de 2018 se pasan a pesos de 2024 con el INPC del INEGI (serie 910392): promedio de 2024 entre promedio de 2018 = 135.385 / 100.255 = **1.3504** (`data/manual/inpc_mensual.csv`). El deflactor no cambia t\*, los criterios ni el poder. Detalle y fuentes: `reports/tablas/supuestos_financieros.csv`.

**El VE es una cota superior:** por el truncamiento (la cohorte solo ve cafeterías que seguían abiertas en 2019), porque π es antes de impuestos y porque el acervo del censo ya está depreciado.

## 10. Puntos de operación

1. **t\* del escenario base = 0.528** (§9): abrir si p ≥ 0.528. No depende del deflactor.
2. **Top 10%** del test según la p del modelo.

El top 5% y el top 20% se reportan como secundarios.

## 11. Análisis principales y exploratorios

*Escrito el 2026-12-09, antes de ver la etiqueta. El código (`criterios.py`, notebook `06`) se ensayó solo con etiquetas al azar (`just ensayo`).*

- **Principales (confirmatorios), en el test y una sola vez:** los criterios T0 a T4 y N1 a N3 de la §1, en los puntos de operación de la §10, con bootstrap por bloques del test (1,000 réplicas); la lectura de la §1, con N1 de la CV anidada como segunda fuente; y H5 en el test: **H5 se sostiene** si el IC pareado al 95% de AUC(B2a) − AUC(B1) no queda arriba de 0, y lo mismo con B2b (es decir, el paper no supera a la regla simple); si alguno queda arriba de 0, H5 se rechaza.
- **Secundarios (se reportan; no deciden):** el top 5% y el 20%; PR-AUC, Brier, la curva de confiabilidad, los deciles con lift y la matriz de confusión; el estado de resultados en t\*; la curva de beneficio (su máximo es descriptivo); el mapa de calor de I y G y el tornado; el paper contra la realidad (diferencias pareadas, correlación de Spearman y el mapa agregado de desacuerdos).
- **Exploratorios (se dicen exploratorios):** la robustez (etiquetas alternativas, solo el subtipo café, sin la alcaldía, con las coordenadas crudas); t\* por alcaldía; la interpretación (permutación en test y en CV, SHAP, dependencia parcial, razones de momios de M1 y reglas de M2); la ética por quintil de escolaridad y por alcaldía; y cualquier análisis posterior a la apertura del test que cambie el modelo.

## 12. Backtest [Nv2]

*Escrito el 2026-12-10, antes de construir la X de la cohorte B con su etiqueta, de entrenar cualquier modelo con ella y de abrir el test (D27, aprobada por el equipo).*

- **Pregunta:** si el modelo se hubiera entrenado antes del COVID, ¿habría ordenado bien a las cafeterías que abrieron después? Es la prueba de lo que le pasará al modelo desplegado: entrenar con el pasado y usarlo en otra época.
- **Cohorte B:** las cafeterías independientes fijas del DENUE 2015 con fecha de alta de 2010-08 a 2014-12; t0 = 2014-12-31.
    - **Etiqueta:** `y_id` contra el **DENUE 11/2019**, antes del COVID, con un horizonte de 4.75 años (A tiene 4.5). Se usa el mismo s\* y un r\* reestimado con los pares 2015 → 11/2019 (112.8 m). Contra 11/2020 se reporta como sensibilidad.
    - **No se audita:** es una limitación declarada.
- **Variables:** todas las candidatas de la cohorte A menos `cierre_hist_500`, que no existe para B porque el DENUE 2010 no tiene la clase 722515.
    - El Censo 2010 se dibuja con los polígonos del Marco 2020 de la misma clave (D27).
    - Las estaciones son las abiertas el 2014-12-31, sin el tramo de la Línea 12 cerrado de 2014 a 2015.
    - La afluencia es la de 2014.
- **Procedimiento, el mismo que el de A, aplicado solo a B:**
    1. la selección de variables, pasos 1 a 3 (D23);
    2. la CV espacial por bloques con banda;
    3. los candidatos M1 a M4b con sus espacios de Optuna;
    4. la regla de selección (§8) y la calibración.

  El modelo B queda congelado, con su SHA-256 en esta sección, **antes** de abrir el test.
- **Evaluación, después de abrir el test (D22), en toda la cohorte A** (entrenamiento, test y banda: 3,345 cafeterías, todas con la etiqueta congelada `y_id`):
    - **Lectura principal de esta sección:** el AUC con su límite t unilateral al 95%, por bootstrap de los bloques de A. *El modelo de 2014 ordena mejor que el azar en 2019* si ese límite queda arriba de 0.5.
    - **Secundarias:**
        - el log-loss contra la tasa base de B;
        - la calibración: el ECE y la diferencia entre la supervivencia media predicha y la observada (el drift);
        - el ΔVE_10 con los supuestos financieros de A;
        - el AUC de B1, B1b y B2a ajustados en B, como referencia;
        - el cambio de la importancia por permutación entre la CV de B y la evaluación en A (H2).
- **Alcance:** es un análisis del nivel 2. No cambia el modelo principal, ni sus criterios (§1), ni su lectura. Se reporta pase lo que pase.
- **Limitaciones declaradas:**
    - la etiqueta de B no está auditada;
    - B usa polígonos de 2020 para datos de 2010;
    - los horizontes son algo distintos;
    - las marcas de cadena se cuentan en cada edición.

**SHA-256 de `models/modelo_b.joblib`:** `0c499c02519f749b7b592eef9bfb4ac3281c1eae81bde1abccc4e131bf9f0bdb`

## 13. Hash del modelo congelado

**SHA-256 de `models/modelo_final.joblib`:** `895fc7f37795aefaa1f636863cd815fd42aef2677e75b0ea3dcae40e6a7b8b4e`

*`particion.cargar_test()` lee esta línea: el test solo se abre si existe el tag `modelo-congelado` y si el SHA-256 del modelo coincide con el que se escriba aquí, entre comillas invertidas.*
