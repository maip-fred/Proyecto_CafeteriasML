# Bitácora de hipótesis

Cada hipótesis se registra **antes** de probarla, y con su resultado aunque falle (PLAN.md §1.2 y §9.5).

- **Origen:** equipo o IA.
- **Estado:** ⬜ por probar · 🟡 en prueba · ✅ se sostiene · ❌ no se sostiene · ❔ no concluyente.

| # | Hipótesis | Origen | Fecha | Cómo se prueba | Resultado | Estado |
|---|---|---|---|---|---|---|
| H1 | Una cadena cercana se asocia con **más** supervivencia de las independientes (efecto "ancla" de la demanda) o con **menos** (canibalización) | IA, en la propuesta v2; el equipo la adoptó | 2026-12-08 | EDA (Fase 2): supervivencia según la distancia a la cadena más cercana. Causal en la Fase 7 [Nv3] | — | ⬜ |
| H2 | Las zonas de oficinas tuvieron más cierres en 2019→2024 que en 2014→2019, por el home office y el COVID | IA, en la propuesta v2; el equipo la adoptó | 2026-12-08 | Comparar las tasas de cierre por tipo de zona entre las cohortes B y A [Nv2] | *Descriptivo (2026-12-10, `04b` §3):* en el quintil con más oficinas el cierre sube de 48.6% (B) a 56.2% (A), pero en el de menos también sube (52.1% → 59.6%); la pendiente entre quintiles es igual (−3.5 y −3.4 puntos). Falta la prueba con el modelo (backtest) | 🟡 |
| H3 | Las cafeterías con teléfono, correo o página web registrados sobreviven más (proxy de profesionalización) | IA, en la propuesta v2; el equipo la adoptó | 2026-12-08 | EDA: tasa de supervivencia según `tiene_tel`, `tiene_correo` y `tiene_web`, con IC | — | ⬜ |
| H4 | La tasa de cierre histórica de la zona predice los cierres futuros | IA, en la propuesta v2; el equipo la adoptó | 2026-12-08 | EDA y una variable de historia de la zona, sin fuga (regla de t0) | — | ⬜ |
| H5 | El score del paper no predice la supervivencia mejor que la regla simple del inversionista | IA, en la propuesta v2; el equipo la adoptó | 2026-12-08 | AUC en la CV de B2a y B2b frente a B1 (Fase 4) | — | ⬜ |
| H6 | La relación entre la densidad de competencia y la supervivencia cambia de signo al condicionar por tipo de zona (paradoja de Simpson) | IA, en la propuesta v2; el equipo la adoptó | 2026-12-08 | EDA: pendiente global contra pendientes por tipo de zona | *Exploratorio con zonas K-Means (2026-12-10, `07` §5):* con mucha competencia (arriba de la mediana) se cierra 2.0 puntos menos en general, y menos también en 3 de las 4 zonas; en la residencial de alta densidad, 1.5 puntos más. Es un cambio de signo débil, sin intervalo. Falta la versión principal del EDA (`03`), por cuartiles de `pob_diurna_500` | 🟡 |
