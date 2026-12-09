# Preregistro

Lo que aquí se escribe se fija **antes** de abrir el test (Fase 3, tag `preregistro`). Después ya no se cambia. Si algo tuviera que cambiar, se agrega una nota fechada que explique por qué, y ese análisis se reporta como exploratorio.

**Fecha del commit de preregistro:** _(pendiente)_ · **Tag:** `preregistro`

## 1. Criterios de éxito y fórmulas

*Escrito en la Fase 1 (2026-12-08, `01_negocio.ipynb`). Se congela con el tag `preregistro` en la Fase 3.*

Todos se miden en test, con IC al 95% por bootstrap de bloques, en los **puntos de operación fijados en la §10**. El máximo de la curva de beneficio en test es solo descriptivo.

| # | Criterio mínimo | Meta |
|---|---|---|
| N1 | ΔVE_10 > 0 con un IC que excluye el 0, en el escenario base | Cierre del top 10% ≤ 0.8 × el cierre del test |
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
- **Umbrales de N2 (D18, `finanzas.umbrales_n2`):** t\* con r = 15% real (extremo alto de D4) = **0.598**; t\* con n = 3 años (extremo corto de D3), expresado como supervivencia a 5 años con p_n = p5^(n/5) = **0.697**. Se decide con la estimación puntual de p̄_top 10 y se reporta su IC.
- **Malla de (I, G):** solo descriptiva (mapa de calor de la §12.3 del plan), con los 7 valores de `finanzas.ESCALAS_MALLA` (0.5 a 2 en escala logarítmica).

**Cómo se lee un resultado no concluyente:**

- Si la estimación puntual de N1 alcanza la meta pero el IC del test incluye el 0, **y** el IC de las predicciones fuera de fold de la CV excluye el 0: "evidencia sugerente, no concluyente".
- Si ninguno de los dos excluye el 0: "no concluyente".
- Siempre se reporta también el top 20%.

## 2. Efecto mínimo detectable

**Fórmula.** p̄_top 10 − p̄ = 0.9·(p̄_top 10 − p̄_resto). Con varianza binomial y muestreo independiente:

EE = √(0.81·p(1 − p)·(1/(0.1n) + 1/(0.9n))), con p = 0.5 (el caso de mayor varianza).

El efecto mínimo detectable con 80% de poder y α = 0.05 bilateral es (1.960 + 0.842)·EE (`finanzas.efecto_minimo_detectable`).

| Muestra | n | Top 10% | Efecto mínimo detectable | Poder para la meta (10 puntos) |
|---|---|---|---|---|
| Test, 15% de A | 502 | 50 | 18.8 puntos | 0.32 |
| **Test, 20% de A** | **669** | **67** | **16.2 puntos** | **0.41** |
| Test, 25% de A | 836 | 84 | 14.5 puntos | 0.49 |
| CV fuera de fold, si la banda quita mucho | 2,000 | 200 | 9.4 puntos | 0.85 |
| CV fuera de fold | 2,500 | 250 | 8.4 puntos | 0.92 |

*Fuente: elaboración propia (`reports/tablas/negocio_mde.csv`). A tiene 3,345 cafeterías (Gate 0).*

**Consecuencias, escritas antes de ver el test:**

- El bootstrap por bloques ensancha los IC: estas cifras son una **cota inferior** del efecto detectable.
- La meta de N1 (unos 10 puntos) se detectaría en el test menos de la mitad de las veces aunque fuera real. Un N1 "no concluyente" en el test **no** se leerá como prueba de que el modelo no sirve; para eso está la lectura con la CV de la §1.

## 3. Etiqueta

_(Principal y alternativas; resultado del Gate 0.)_

## 4. Cohorte

_(Embudo de la cohorte A, con los conteos de cada paso.)_

## 5. Bloques de test

_(Cómo se crearon, cuáles son de test, su semilla y el hash de `data/manual/bloques.csv`.)_

## 6. Bandas de exclusión

## 7. Variables

_(Lista final, con la regla de t0 verificada.)_

## 8. Modelos y regla de selección

## 9. Escenario financiero base

| Supuesto | Valor base | Rango | Fuente |
|---|---|---|---|
| Tasa de descuento | 10% real anual | 4% a 15% real | D4 (Banxico y Damodaran) |
| Horizonte | 5 años | 3 y 7, con p_n = p5^(n/5) | D3 |
| π, utilidad económica anual | $182,103 (pesos de 2018) | 0.5× a 2× | CE 2019, estrato 0–10 (D19) |
| I, inversión inicial | $364,787 (pesos de 2018): activos fijos + 2 meses de gastos | 0.5× a 2× | CE 2019, estrato 0–10 (D19) |
| G = π × FA(10%, 5) | $690,312 (FA = 3.7908) | según π, r y n | Propia |
| R, recuperación al cerrar | 0 | 0 a 30% de I | Supuesto del equipo |
| V5, valor residual | 0 | 0 a $155,799 (Q000A − 5·Q000B) | CE 2019 |

Los pesos de 2018 se pasan a pesos de 2024 con el INPC en cuanto se tenga la serie (`PENDIENTES.md`). El deflactor no cambia t\*, los criterios ni el poder. Detalle y fuentes: `reports/tablas/supuestos_financieros.csv`.

**El VE es una cota superior:** por el truncamiento (la cohorte solo ve cafeterías que seguían abiertas en 2019), porque π es antes de impuestos y porque el acervo del censo ya está depreciado.

## 10. Puntos de operación

1. **t\* del escenario base = 0.528** (§9): abrir si p ≥ 0.528. No depende del deflactor.
2. **Top 10%** del test según la p del modelo.

El top 5% y el top 20% se reportan como secundarios.

## 11. Análisis principales y exploratorios

## 12. Backtest [Nv2]

## 13. Hash del modelo congelado

_(Se llena en la Fase 4, con el tag `modelo-congelado`.)_
