# Pendientes

Lista viva de todo lo que falta, para que nada se quede en el aire. Se actualiza en cada sesión de trabajo y en cada cierre de fase (`PLAN.md` §1.2, paso 7). El orden general lo da el tablero de `PLAN.md`; aquí está **lo accionable**.

**Última actualización:** 2026-12-08.

**Leyenda:**

- ⬜ pendiente · 🟡 en curso · ⛔ bloqueado.
- **Responsable:** Alfredo · Equipo · R1–R4 (roles, cuando se asignen) · IA (Claude).
- "**Bloquea**" dice qué no puede avanzar mientras esto siga abierto.

## Ahora (bloquean el avance)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 2 | **Auditoría manual del enlace:** 240 revisiones en Street View (200 casos más 40 de doble revisión), repartidas entre el equipo | Equipo | La condición 1 del Gate 0 y, con ella, todas las fases que usan la etiqueta | `PLAN.md` §7.4 | ⬜ |
| 3 | Integrantes, usuarios de GitHub y reparto de los roles R1–R4 (P2). Invitarlos como colaboradores | Alfredo | El cierre de la Fase 0, el reparto de la auditoría y la revisión cruzada de los PR | `PLAN.md` §3.2 | ⬜ |
| 6 | **INPC (unos 10 minutos):** exportar del BIE del INEGI el índice general mensual (base 2a quincena de julio de 2018 = 100), de enero de 2018 a diciembre de 2024, y guardarlo como `data/manual/inpc_mensual.csv` con las columnas `periodo` (AAAA-MM) e `indice`. Pasos en `data/README.md`. Con eso la IA vuelve a correr el notebook `01` y cierra la Fase 1 | Alfredo o un compañero | El cierre de la Fase 1 (pesos de 2024) | `data/README.md` | ⬜ |
| 4 | Guardar una copia privada de `.env`, que tiene la sal de la auditoría (`CAFES_SAL`). Si se pierde, los archivos publicados de la auditoría ya no se pueden unir con la cohorte | Alfredo | La reproducibilidad de la auditoría | `auditoria.sal()` | ⬜ |

## Fase 0 (para cerrarla)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 5 | Prueba de humo de un segundo integrante: clonar y correr `just setup`, `just datos`, `just interim` y `just test` | Un compañero | El cierre de la Fase 0 | `PLAN.md` §6.2 | ⬜ |
| 8 | Asignar las estaciones a cada tramo en `aperturas_estaciones.csv`, con fuentes oficiales (STC Metro, Metrobús, SEMOVI) y la fecha de 2020 de la Línea 5 | IA | La Fase 3: variables de movilidad | `FUENTES.md` §5 | ⬜ |
| 9 | Verificar con las tablas de comparación del INEGI que la 722515 tiene el mismo contenido en SCIAN 2013, 2018 y 2023, y los códigos de las familias de demanda | IA | La Fase 3 | `PLAN.md` §6.3 | ⬜ |
| 10 | PR `fase-0-cierre`: entrada en la bitácora, tablero y tag `fase-0` | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §1.2 | ⬜ |

## Gate 0 (después de la auditoría)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 11 | Concordancia (kappa), métricas con IC y cotas, regla de "posible reemplazo", etiqueta principal y decisión del Gate 0 | IA | La Fase 2: sellar el test con la etiqueta congelada | `PLAN.md` §7.4–7.5 | ⛔ (espera el #2) |
| 12 | Cohorte B y **backtest B → A**: primera prioridad del nivel 2 (D21). Se decide si se adelanta con la fecha de la exposición (P3) | IA | — | `PLAN.md` §13.6 | ⬜ |
| 13 | Cerrar el Gate 0 con un PR `gate-0-cierre` desde `main`: entrada en la bitácora, tablero, tag `gate-0` y **publicar la sal** en `data/manual/auditoria_sal.txt` (D20) | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §7.6 | ⛔ (espera el #11) |

## Puede avanzar ya, en paralelo a la auditoría

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 14 | **Fase 1:** `finanzas.supuestos()` desde el CE 2019, `01_negocio.ipynb`, criterios de éxito y efecto mínimo detectable en `preregistro.md` | IA | El preregistro (Fase 3) | `PLAN.md` §8 | 🟡 Todo listo salvo el INPC (#6); PR de `fase-1` |
| 19 | Cerrar la Fase 1 con un PR `fase-1-cierre` desde `main`: volver a correr `01` con el INPC, entrada en la bitácora, tablero y tag `fase-1` | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §1.2 | ⛔ (espera el #6) |
| 15 | Fecha de la exposición (P3) | Equipo | El calendario de la §17 | `PLAN.md` §3.2 | ⬜ |

## Nivel 2 y 3 (no bloquean el núcleo)

| # | Pendiente | Responsable | Origen | Estado |
|---|---|---|---|---|
| 16 | Afluencia del Metro: resolver la URL mensual con la API CKAN | IA | `data/README.md` | ⬜ |
| 17 | Marco Geoestadístico 2010 (cohorte B) | IA | `PLAN.md` §4.3 | ⬜ |
| 7 | **Censos Económicos 2024 (opcional, D19):** exportar del manejador en línea del INEGI la clase 722515 de la CDMX, estrato de 0 a 10 personas, para una sensibilidad de π e I | Quien tenga tiempo | `PLAN.md` D19 | ⬜ |

## Hechos recientemente

| Fecha | Qué |
|---|---|
| 2026-12-08 | Revisión de coherencia de todo el repositorio (PLAN v1.11): propuesta v2.3 con los criterios del plan, `just reproducir` en lugar de `just todo`, la sal descrita igual en todos los archivos (D20), tablas de módulos y pruebas y checklist de la §16 al día |
| 2026-12-08 | PR #6 (criterios) fusionado |
| 2026-12-08 | P6 resuelta como D21: T0, N1 unilateral, CV espacial anidada y tabla de lectura (rama `criterios`) |
| 2026-12-08 | D19 confirmada; N2 rediseñado (D18): la versión con malla era imposible de cumplir; ahora usa los escenarios desfavorables de la tasa y el horizonte (rama `criterios`) |
| 2026-12-08 | PR #5 (reproducibilidad) fusionado |
| 2026-12-08 | Privacidad del correo activada en GitHub; `main` reescrito sin el Gmail (force push, mismo contenido); PR #2 y #3 cerrados y ramas `gate-0` y `fase-1` borradas |
| 2026-12-08 | Reproducibilidad verificada en un clon limpio, sin `.env`: mismas tablas y misma cohorte. `just reproducir`; docstrings en todo el código (rama `reproducibilidad`) |
| 2026-12-08 | PR #4: el Gate 0 y la Fase 1 entraron a `main` (antes de sus cierres) |
| 2026-12-08 | Fase 1 casi completa: π, I y t\* desde el CE 2019, notebook `01`, preregistro §1, §2, §9 y §10, D18 y D19 |
| 2026-12-08 | Fechas corregidas: las entradas con 2026-12-09 usaban la fecha UTC; todo fue el 2026-12-08 en hora local |
| 2026-12-08 | Cadenas dudosas decididas: 13 marcas, ninguna es cadena (`cadenas_revisadas.csv`) |
| 2026-12-08 | P4 resuelta: D17, estimación puntual ≥ 0.90, con IC y sensibilidad |
| 2026-12-08 | Repo configurado: solo *squash merge*, borrado de ramas y GitHub Pages en <https://maip-fred.github.io/Proyecto_CafeteriasML/> |
| 2026-12-08 | Gmail retirado del historial de `main` (force push) |
| 2026-12-08 | Gate 0 hasta la muestra de auditoría (PR #2, borrador) |
| 2026-12-08 | Fase 0: entorno, descarga, formato común del DENUE y plantillas (PR #1) |
