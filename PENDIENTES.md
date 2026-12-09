# Pendientes

Lista viva de todo lo que falta, para que nada se quede en el aire. Se actualiza en cada sesión de trabajo y en cada cierre de fase (`PLAN.md` §1.2, paso 7). El orden general lo da el tablero de `PLAN.md`; aquí está **lo accionable**.

**Última actualización:** 2026-12-09.

**Leyenda:**

- ⬜ pendiente · 🟡 en curso · ⛔ bloqueado.
- **Responsable:** Alfredo · Equipo · R1–R4 (roles, cuando se asignen) · IA (Claude).
- "**Bloquea**" dice qué no puede avanzar mientras esto siga abierto.

## Ahora (bloquean el avance)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 1 | Activar en GitHub *Settings → Emails*: "Keep my email addresses private" y "Block command line pushes that expose my email" | Alfredo | Fusionar PR desde la web sin publicar el Gmail | Merge del PR #1 (2026-12-09) | 🟡 |
| 2 | **Auditoría manual del enlace:** 240 revisiones en Street View (200 casos más 40 de doble revisión), repartidas entre el equipo | Equipo | La condición 1 del Gate 0 y, con ella, todas las fases que usan la etiqueta | `PLAN.md` §7.4 | ⬜ |
| 3 | Integrantes, usuarios de GitHub y reparto de los roles R1–R4 (P2). Invitarlos como colaboradores | Alfredo | El cierre de la Fase 0, el reparto de la auditoría y la revisión cruzada de los PR | `PLAN.md` §3.2 | ⬜ |
| 4 | Guardar una copia privada de `.env`, que tiene la sal de la auditoría (`CAFES_SAL`). Si se pierde, los archivos publicados de la auditoría ya no se pueden unir con la cohorte | Alfredo | La reproducibilidad de la auditoría | `auditoria.sal()` | ⬜ |

## Fase 0 (para cerrarla)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 5 | Prueba de humo de un segundo integrante: clonar y correr `just setup`, `just datos`, `just interim` y `just test` | Un compañero | El cierre de la Fase 0 | `PLAN.md` §6.2 | ⬜ |
| 6 | **INPC:** el INEGI no publica un zip directo. Exportar la serie mensual del índice general desde el BIE, o usar su API con un token en `.env`, y citarlo | R1 / IA | La Fase 1: deflactar a pesos de 2024 | `data/README.md` | ⬜ |
| 7 | **Censos Económicos 2024:** exportar del manejador en línea del INEGI la clase 722515 de la CDMX, estrato de 0 a 10 personas, y citarlo | R1 / IA | La Fase 1: actualizar π, I y R (si no, se usa el CE 2019) | `PLAN.md` §6.3 | ⬜ |
| 8 | Asignar las estaciones a cada tramo en `aperturas_estaciones.csv`, con fuentes oficiales (STC Metro, Metrobús, SEMOVI) y la fecha de 2020 de la Línea 5 | IA | La Fase 3: variables de movilidad | `FUENTES.md` §5 | ⬜ |
| 9 | Verificar con las tablas de comparación del INEGI que la 722515 tiene el mismo contenido en SCIAN 2013, 2018 y 2023, y los códigos de las familias de demanda | IA | La Fase 3 | `PLAN.md` §6.3 | ⬜ |
| 10 | PR `fase-0-cierre`: entrada en la bitácora, tablero y tag `fase-0` | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §1.2 | ⬜ |

## Gate 0 (después de la auditoría)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 11 | Concordancia (kappa), métricas con IC y cotas, regla de "posible reemplazo", etiqueta principal y decisión del Gate 0 | IA | La Fase 2: sellar el test con la etiqueta congelada | `PLAN.md` §7.4–7.5 | ⛔ (espera el #2) |
| 12 | Cohorte B, embudo preliminar [Nv2] | IA | — | `PLAN.md` §7.5 | ⬜ |
| 13 | Cerrar el Gate 0: entrada en la bitácora, tablero, tag `gate-0` y fusión del PR #2 | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §7.6 | ⛔ (espera el #11) |

## Puede avanzar ya, en paralelo a la auditoría

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 14 | **Fase 1:** `finanzas.supuestos()` calculado directamente del CE 2019, `01_negocio.ipynb` y criterios de éxito | IA | El preregistro (Fase 3) | `PLAN.md` §8 | ⬜ |
| 15 | Fecha de la exposición (P3) | Equipo | El calendario de la §17 | `PLAN.md` §3.2 | ⬜ |

## Nivel 2 y 3 (no bloquean el núcleo)

| # | Pendiente | Responsable | Origen | Estado |
|---|---|---|---|---|
| 16 | Afluencia del Metro: resolver la URL mensual con la API CKAN | IA | `data/README.md` | ⬜ |
| 17 | Marco Geoestadístico 2010 (cohorte B) | IA | `PLAN.md` §4.3 | ⬜ |

## Hechos recientemente

| Fecha | Qué |
|---|---|
| 2026-12-09 | Cadenas dudosas decididas: 13 marcas, ninguna es cadena (`cadenas_revisadas.csv`) |
| 2026-12-09 | P4 resuelta: D17, estimación puntual ≥ 0.90, con IC y sensibilidad |
| 2026-12-09 | Repo configurado: solo *squash merge*, borrado de ramas y GitHub Pages en <https://maip-fred.github.io/Proyecto_CafeteriasML/> |
| 2026-12-09 | Gmail retirado del historial de `main` (force push) |
| 2026-12-09 | Gate 0 hasta la muestra de auditoría (PR #2, borrador) |
| 2026-12-08 | Fase 0: entorno, descarga, formato común del DENUE y plantillas (PR #1) |
