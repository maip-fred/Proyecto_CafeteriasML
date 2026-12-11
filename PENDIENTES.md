# Pendientes

Lista viva de todo lo que falta, para que nada se quede en el aire. Se actualiza en cada sesión de trabajo y en cada cierre de fase (`PLAN.md` §1.2, paso 7). El orden general lo da el tablero de `PLAN.md`; aquí está **lo accionable**, empezando por lo que falta.

**Última actualización:** 2026-12-11.

**Leyenda:**

- ⬜ pendiente · 🟡 en curso · ⛔ bloqueado.
- **Responsable:** Alfredo · Equipo · IA (Claude). Los roles R1–R4 del plan no se asignaron.
- "**Bloquea**" dice qué no puede avanzar mientras esto siga abierto.

## Lo que falta para entregar

Entrega y exposición: **viernes 2026-12-11, 16:00**. Todo lo que se podía preparar está hecho; solo queda entregar y exponer.

| # | Qué | Quién | Estado |
|---|---|---|---|
| 49 | **Entregar los enlaces** del repositorio, el reporte y la presentación | Alfredo | ⬜ |
| 5 | Probarlo en otra computadora: pasos 1 a 5 del README | Equipo | ✅ (2026-12-11, informado por Alfredo) |
| 45 | Leer `explicacion.pdf` y el reporte | Los tres | ✅ (2026-12-11) |
| 46 | Video de respaldo del mapa; lo guarda el equipo | Alfredo | ✅ (2026-12-11) |
| 47 | Tres ensayos con cronómetro, con el reparto nuevo: Valentina 1–5, Alfredo 6–9, Jorge 10–13 | Los tres | ✅ (2026-12-11) |
| 50 | **Ensayar las diapositivas nuevas:** la 7 (los datos) y la 9 (por qué el random forest). Ahora son 15: Alfredo 6–11, Jorge 12–15. **El guion dura 10:25 y pasa del límite de 10 minutos por unos 25 segundos;** hay que hablar más rápido o se penaliza | Alfredo y Jorge | ⬜ |
| 48 | Aceptar la invitación de GitHub | Jorge y Valentina | ✅ (los dos, comprobado el 2026-12-11) |
| 10 | Cerrar la Fase 0: bitácora, tablero y tag `fase-0` | IA (PR) / Alfredo (fusión) | ✅ (2026-12-11, con el PR de la entrega) |

Todo lo que sigue es el historial: cada tarea, quién la hizo y cuándo se cerró. Las descripciones se dejan como se escribieron; lo que vale es la columna **Estado**.

## Auditoría y equipo

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 2 | **Auditoría manual del enlace.** **Revisión 1: hecha y congelada el 2026-12-10** (200 de 200, tres integrantes; salvedades en `PLAN.md` §7.4). **Revisión 2: hecha y congelada el 2026-12-10** (40 de 40, persona externa). No hubo desacuerdos (0 de 40; ver la nota de concordancia en `PLAN.md` §7.4). Falta correr el Gate 0 (notebook 02) | Alfredo / persona externa | Todo lo demás | `PLAN.md` §7.4 | ✅ (Gate 0 aprobado el 2026-12-10, etiqueta `y_id`) |
| 38 | **Tercera persona para los desacuerdos** entre la revisión 1 y la 2: alguien que no haya hecho ninguna de las dos. Solo revisa los casos en desacuerdo, que se ven al importar las dos hojas (`auditoria.desacuerdos`), y los anota en `data/manual/auditoria_resoluciones.csv` | Alfredo (decidir quién) | La decisión del Gate 0, si hay desacuerdos | `PLAN.md` §7.4 | ✅ (no hubo desacuerdos: 0 de 40) |
| 3 | *(2026-12-10: Alfredo S. Ibáñez Vargas, Jorge D. Lafarga Axotla y Valentina Covarrubias; decisiones en equipo. Quién expone cada parte está en `reports/exposicion.md`.)* Integrantes, usuarios de GitHub y reparto de los roles R1–R4 (P2). Invitarlos como colaboradores | Alfredo | El cierre de la Fase 0, el reparto de la auditoría y la revisión cruzada de los PR | `PLAN.md` §3.2 | ✅ (2026-12-10: equipo en la portada; `valecov` y `lafarch` invitados, falta que acepten) |

## Fase 0

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 5 | Prueba de humo de un segundo integrante: clonar y correr `just setup`, `just datos`, `just interim` y `just test` | Un compañero | El cierre de la Fase 0 | `PLAN.md` §6.2 | ✅ (2026-12-11) |
| 9 | **SCIAN.** Ya se sabe (2026-12-09, `03_eda_calidad` §1.1): los diccionarios de 11/2019 a 11/2026 dicen SCIAN 2018, pero 05/2025 ya usa códigos del **SCIAN 2023** en algunos sectores; las nueve clases de 7225 no cambian. Falta: (1) confirmar con la tabla de comparación oficial del INEGI que la 722515 es la misma en 2018 y 2023; (2) la versión de 2015 (cohorte B); (3) revisar si alguna clase de las familias de demanda cambió de prefijo en el SCIAN 2023. Los cambios vistos (931410 → 931411/931412; 511 → 513; 515 → 516) quedan dentro de sus familias, porque estas usan prefijos amplios (`test_variables.py`) | IA | La Fase 3 (variables de demanda) y la Fase 6 (mapa) | `PLAN.md` §6.3 y §9.3 | ✅ (verificado el 2026-12-10 con las tablas comparativas del INEGI, `PLAN.md` v1.41) |
| 10 | PR `fase-0-cierre`: entrada en la bitácora, tablero y tag `fase-0` | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §1.2 | ✅ (2026-12-11) |

## Fase 2 (cerrada el 2026-12-10)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 26 | EDA de H1–H4 y H6, solo con el entrenamiento, registrado en `bitacora/hipotesis.md` (incluidas las que fallen). **Hecho el 2026-12-10** (`03` §7, `eda.py`): ninguna diferencia excluye el 0; H3 y H6 no se sostienen | IA | El cierre de la Fase 2 | `PLAN.md` §9.5 | ✅ |
| 28 | Cierre de la Fase 2: se cierra **con la etiqueta congelada**, después de volver a correr el EDA con ella (unos minutos) | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §1.2 | ✅ (cerrada el 2026-12-10, `PLAN.md` v1.40) |

## Fase 3 (cerrada el 2026-12-10)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 32 | *(2026-12-10: el tag `preregistro` se pone sin esta revisión, por decisión de Alfredo; se declara en el reporte. Sigue valiendo hacerla antes de abrir el test.)* **Revisar la tabla de fugas contra el código** (`reports/tablas/auditoria_fugas.csv`, `fugas.py`, `04_variables` §9): otra persona del equipo, no quien la hizo | Un compañero | El tag `preregistro` | `PLAN.md` §10.3 | ✅ (2026-12-10: Jorge D. Lafarga revisó la tabla, sin dudas, después de abrir el test; no la cotejó contra el código) |
| 33 | Selección de variables (§10.4). **Paso 1 hecho** (salen 3, entran 50). **Los pasos 2 y 3 y la tabla final ya están en `04_variables` §14** (2026-12-09), con su regla en `preregistro.md` §7 (D23); corren solos en cuanto se congele la etiqueta, y `just congelar variables` escribe la lista y el SHA-256 de su tabla en el preregistro | IA | El tag `preregistro` | `PLAN.md` §10.4 | ✅ (2026-12-10: entran 37 de 54; tag `preregistro`) |

## Fases 4 a 6 (cerradas el 2026-12-10)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 37 | **(1), (2), (3) y (3b) hechos el 2026-12-10: etiqueta `y_id`, 37 variables (tag `preregistro`), modelo B y modelo final M3 congelados, con el tag `modelo-congelado` y su *release* (los dos modelos).** **(1) hecho el 2026-12-10: etiqueta `y_id` congelada. Antes del paso (2) van la afluencia del Metro (#16) y la cohorte B (#22, #17), porque el equipo decidió hacer los tres niveles (`PLAN.md` §1.1).** **Al cerrar el Gate 0, en este orden** (todo ya está programado y ensayado con `just ensayo`): (1) `just congelar etiqueta y_…` y commit; (2) `just nb 04_variables` (pasos 2 y 3, §14) y `just congelar variables`; commit y tag `preregistro`; (3) `just nb 05_modelado` (unas 5 horas, sobre todo la CV anidada) y `just congelar modelo`; commit, tag `modelo-congelado` y *release* con `models/modelo_final.joblib`; (3b) [Nv2] `just nb 04b_cohorte_b`, `just nb 05b_modelo_b` y `just congelar modelo-b` (el SHA-256 del modelo B en el preregistro §12), con `models/modelo_b.joblib` en la misma *release*; (4) `just evaluar-test` (el `06` incluye el backtest, §10) (abre el test **una vez** y corre el `06`) y tag `test-abierto`; (5) `just nb 08_despliegue` y `just nb 09_monitoreo`; (6) escribir las lecturas y conclusiones de cada notebook con los resultados | IA (PR) / Alfredo (fusión) | Las Fases 5 y 6 | `PLAN.md` §10.8, §11 a §13 | ✅ (2026-12-10: los seis pasos, con sus tags) |

## Fase 6 (mapa y despliegue)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 39 | Sensibilidad del mapa con el DENUE 11/2026 (§10.6): `matriz.contexto_despliegue("2026_11", fecha=…)` y correlación de rangos con el mapa base. Necesita el modelo congelado | IA | — | `PLAN.md` §10.6 | ✅ (2026-12-10, `08` §2.1: correlación de rangos de 0.97) |
| 40 | Dominio de aplicabilidad del mapa. **Programado** (`mapa.dominio()`, `08_despliegue` §2): fuera de soporte si no hay cafeterías de la cohorte a 1 km o si alguna de las 10 variables principales cae fuera de p1–p99; corre con el modelo de despliegue | IA | El mapa final | `PLAN.md` §13.1 | ✅ (2026-12-10: 51% de los hexágonos con soporte) |
| 41 | **Aprobar D24** (precisiones de implementación de las Fases 4 a 6, `PLAN.md` §4): la lista de variables congelada con su SHA-256; la incertidumbre de la ficha con las p de los remuestreos por celda; las razones en la escala del modelo; los vacíos no cuentan para el dominio; la robustez sin volver a medir la etiqueta contra 11/2024 y 11/2026; el monitoreo en `09`; la alcaldía de B2b por polígono; los empates del top k con peso proporcional; la referencia del PSI (entrenamiento y, al abrir el test, toda la cohorte A); el mapa con dos capas; la ficha sin rango con otro perfil | Alfredo | Nada por ahora (el código ya las usa; si alguna no se aprueba, se cambia antes del Gate 0) | `PLAN.md` D24 | ✅ (aprobada el 2026-12-10) |
| 42 | *(2026-12-10: hechas la línea de comando de la ficha [Nv2] (con perfil, inversión y utilidad propias) y la ficha técnica en HTML (`08`, `docs/ficha_tecnica.html`); la etiqueta contra 11/2024 y 11/2026 ya está cubierta por `gate0_robustez.csv` (98.8% a 99.7% de coincidencia); "251 y más" con 500 programado como variante de robustez del `06` §5 (`variables.personal_500`; Spearman de 0.996 a 0.998 con las de 300 en el entrenamiento); la cohorte completa, programada en el `06` §5.1 (`robustez.py`, 7,107 cafeterías); solo falta el video del mapa, que se graba con el mapa final.)* **Pendientes del Nv1 de las Fases 5 y 6 que el código todavía no hace:** robustez con la cohorte completa y con la etiqueta medida contra 11/2024 y 11/2026 (§12.5); en el tornado, la sensibilidad de "251 y más" con 500 y el ajuste por truncamiento (que se declaró imposible: el VE es una cota superior) (§12.3); la ficha técnica en HTML en `docs/` (hoy solo `model_card.md`); el video de respaldo del mapa (§13.2); la línea de comando de la ficha [Nv2] | IA | El cierre de las Fases 5 y 6 | `PLAN.md` §12.3, §12.5, §13.2 a §13.4 | ✅ (todo menos el video, que pasó a #46; el ajuste por truncamiento no se puede calcular y se declara) |
| 43 | **Calibrar el bootstrap por bloques antes de abrir el test:** simular con el entrenamiento (12 bloques al azar como test falso y un score sin señal, unas 500 veces) qué tan seguido T0 y N1 "excluyen" sin que haya señal. Si pasa de 5%, cambiar el método (por ejemplo, una prueba de permutación por bloques) con una nota fechada en el preregistro, **antes** de abrir el test. Motivo: la duda del revisor y que, en un ensayo con etiquetas al azar, N1 salió ✔ por $1,940 (T0 no, y la lectura fue "no concluyente") | IA | Abrir el test | Revisión del PR #20 | ✅ |
| 44 | *(2026-12-10: redactadas la interpretación de la figura del enlace, la auditoría (§2.4), la calidad (§2.5), el EDA (§2.6), las variables (§3.2) y la selección (§3.4), con sus cifras desde las tablas; y después del modelo congelado, **F4 (§4.1 a §4.4) y las limitaciones (§7)**; faltan el resumen ejecutivo, la figura de t\* (§1.2), F5, F6 y las conclusiones, que esperan el test.)* **Redactar lo pendiente del reporte** (`reports/reporte.md`, marcado con "Pendiente"): resumen ejecutivo, interpretación de cada figura, calidad (F2), EDA de H1 a H6 (#26), variables y selección (F3), F4 a F6, limitaciones y conclusiones. Las cifras ya se llenan solas (`just pdf`); se cierra cuando `just pdf --final` pasa y otra persona revisó cada sección (§15.1) | IA + equipo | La apertura del test | `PLAN.md` §15.1 y §15.3 | ✅ (2026-12-10: completo; la lectura del equipo pasó a #45) |

## Gate 0 (cerrado el 2026-12-10)

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 11 | Concordancia (kappa), métricas con IC y cotas, regla de "posible reemplazo", etiqueta principal y decisión del Gate 0. **El código ya está y se ensayó** (`auditoria.decidir_gate0`, notebook `02` §4 y §5): al terminar la auditoría solo hay que importar las respuestas, resolver los desacuerdos y correr el notebook | IA | Congelar la etiqueta. El test ya está sellado (D22); al congelarla, se vuelven a correr el EDA y lo demás con ella | `PLAN.md` §7.4–7.5 | ✅ (Gate 0 aprobado el 2026-12-10) |
| 12 | *(2026-12-10: preregistrado en el §12; X de B armada; **modelo B congelado** (M4a, SHA-256 en el §12); falta su evaluación en toda A, en el `06` §10 al abrir el test; `modelo_b.joblib` ya está en la *release*.)* Cohorte B y **backtest B → A**: primera prioridad del nivel 2 (D21). Se decide si se adelanta con la fecha de la exposición (P3) | IA | — | `PLAN.md` §13.6 | ✅ (2026-12-10: AUC 0.570, límite t de 0.547, `06` §10) |
| 13 | Cerrar el Gate 0 con un PR `gate-0-cierre` desde `main`: entrada en la bitácora, tablero, tag `gate-0` y **publicar la sal** en `data/manual/auditoria_sal.txt` (D20) | IA (PR) / Alfredo (fusión) | — | `PLAN.md` §7.6 | ✅ (2026-12-10: bitácora, tablero, sal y tag `gate-0`) |

## Otras tareas

| # | Pendiente | Responsable | Bloquea | Origen | Estado |
|---|---|---|---|---|---|
| 15 | Fecha de la exposición (P3). Aún no se conoce (2026-12-09); mientras, se trabaja para terminar lo antes posible | Equipo | El calendario de la §17 y la decisión de hacer el Nv2 | `PLAN.md` §3.2 | ✅ (2026-12-11, 16:00) |
| 20 | *(2026-12-10: **no se evaluó antes de congelar las variables.** El modelo capta parte de eso con `dist_indep` (`06` §6.1). Agregarla ahora, después de ver la CV, cambiaría lo preregistrado: queda como limitación y como primera mejora a futuro.)* **Puntos aproximados en el DENUE:** ya reportado en `03_eda_calidad` §5: 25.2% del entrenamiento comparte el punto exacto con 3 o más negocios, y 58% de esas están en un mercado o plaza. En la Fase 3, evaluar `en_plaza_o_mercado` (del DENUE 11/2020, válida en t0) como variable candidata y si las variables por radio necesitan un ajuste | IA | — | Revisión de la hoja de auditoría (2026-12-09) | ⛔ (ya no se puede sin romper el preregistro; se declara en el reporte) |
| 22 | Cohorte B, embudo preliminar [Nv2]. **Hecho el 2026-12-10:** 2,616 entrantes; cierre `y_id` de 53.2% contra 11/2019 (D27) | IA | El backtest B → A (D21) | `PLAN.md` §7.5 | ✅ |

## Nivel 2 y 3 (no bloquean el núcleo)

| # | Pendiente | Responsable | Origen | Estado |
|---|---|---|---|---|
| 16 | Afluencia del Metro. **Hecho el 2026-12-10** (D25): el portal empieza en 2021, así que 2014 y 2019 salen del STC; `just afluencia`, `data/manual/afluencia_metro_anual.csv` | IA | `data/README.md` | ✅ |
| 17 | Marco Geoestadístico 2010 (cohorte B). **Resuelto el 2026-12-10 (D27):** ya no se puede bajar del INEGI; se usan los polígonos del Marco 2020 con la misma clave (2,430 de 2,432 AGEB) | IA | `PLAN.md` D27 | ✅ |
| 7 | **Censos Económicos 2024 (opcional, D19):** exportar del manejador en línea del INEGI la clase 722515 de la CDMX, estrato de 0 a 10 personas, para una sensibilidad de π e I | Quien tenga tiempo | `PLAN.md` D19 | ✂️ (no se usa: no hay archivo descargable; D19) |

## Hechos recientemente

| Fecha | Qué |
|---|---|
| 2026-12-11 | **Diapositiva 7 nueva:** los datos y cómo se partieron para entrenar. Son 15 y el guion dura 10:25, por encima del límite de 10 minutos |
| 2026-12-11 | **Diapositiva 8 nueva:** los cinco modelos y por qué gana el random forest. Son 14 diapositivas y el guion dura 9:55 |
| 2026-12-11 | **Cierre para la entrega:** Fases 0 y 8 terminadas y versión `v1.0-entrega`. El equipo leyó los textos, ensayó, grabó el video y probó el proyecto en otra computadora |
| 2026-12-10 | **Auditoría final del proyecto.** Corrige la reproducción en otra computadora (descargas, modelos y `05b`), completa el reporte (matriz de confusión, F1, limpieza, K-Means), los notebooks `02` y `04`, el mapa, la ficha y todos los documentos. El detalle está en `PLAN.md` §19 (v1.48) y en `bitacora/uso_ia.md` |
| 2026-12-10 | **Mapa y ficha en lenguaje claro:** razones "a favor" o "en contra"; en el mapa, solo las del lugar. Mismas cifras. Checklist del profesor al día (`PLAN.md` §16) |
| 2026-12-10 | **Fase 3 cerrada** (#32): revisión de fugas de Jorge D. Lafarga, sin dudas. Equipo en la portada y exposición repartida (#3) |
| 2026-12-10 | **Test abierto** (18:13) y Fases 5, 6 y 7 cerradas. Concluyente con T0 en el filo; N1 firme; backtest con AUC 0.570; Double ML con −9.8 puntos. Reporte, 12 diapositivas, README y bitácora escritos |
| 2026-12-10 | **Segundo ensayo completo** antes de abrir el test, ya con el `06` §6.1: 16 de 16 pasos en 25 minutos; con etiquetas al azar, T0 y N1 salen ✘. Conclusiones del `07`; `08` §2.1 programada (#39); respuestas a las 22 preguntas y borrador de las diapositivas (`just diapositivas`). Alfredo aprobó abrir el test |
| 2026-12-10 | **Reporte F4 y limitaciones** (#44) redactados con sus cifras desde las tablas. **`06` §6.1** nueva: qué mide `dist_indep` (compartir el punto y estar en un mercado o plaza), con `eda.punto_compartido`. Ensayo completo antes de abrir el test: 16 de 16 pasos en 24 minutos, AUC con etiquetas al azar de 0.475 a 0.512 |
| 2026-12-10 | **Fase 4 cerrada, modelo congelado** (#37 paso 3): el `05` corrió completo (208 min). Gana **M3** (random forest) a menos de un error estándar de M4b; CV anidada con AUC 0.577 y ΔVE₁₀ +90,925 pesos (T0 y N1 se cumplen con el límite t). SHA-256 en el preregistro §13 |
| 2026-12-10 | **Tag `preregistro`** en `main` y **notebook 05** lanzado, desacoplado de la sesión (13:41). Reporte: §2.3 a §3.4 redactadas (#44). Double ML: sensibilidad de recorte [0.01, 0.99] decidida en la etapa de diseño |
| 2026-12-10 | **Modelo B congelado** (#12): M4a con 26 variables, AUC 0.58 en la CV de B; SHA-256 en el preregistro §12 |
| 2026-12-10 | **Zonas K-Means [Nv2]** (`07`): K = 4; **Double ML [Nv3]** programado (`10`, corre tras abrir el test); **ficha por línea de comando** (`just ficha`); evaluación del **backtest** programada en el `06` §10 |
| 2026-12-10 | **Variables congeladas** (#33, #37 paso 2): entran 37 de 54; la afluencia no entra. **Cohorte B armada** (#12): 2,616 cafeterías; H2 descriptiva |
| 2026-12-10 | **Cohorte B [Nv2]** (#17, #22, D27 aprobada): 2,616 entrantes; etiqueta contra 11/2019; Censo 2010 con polígonos de 2020; cierre de 2014 de la Línea 12; **backtest preregistrado** (§12) antes de entrenar |
| 2026-12-10 | **Afluencia del Metro** (#16, D25): variable `afluencia_metro` y baseline B1b; tag `gate-0` puesto. D26: el tag `preregistro` irá sin la revisión de #32 |
| 2026-12-10 | **Decisión: se hacen los tres niveles del plan.** La afluencia del Metro y la cohorte B van antes de congelar variables y modelo |
| 2026-12-10 | **D24 aprobada** (#41) y **sal publicada** (#13, D20) en `data/manual/auditoria_sal.txt` |
| 2026-12-10 | **Gate 0 aprobado** (#2, #37 paso 1): la etiqueta `y_id` pasa la auditoría (precision y recall entre 0.935 y 0.953) y queda congelada en el preregistro. Regla de posible reemplazo: "cierre" por empate |
| 2026-12-10 | **Revisión 2 de la auditoría importada y congelada** (#2): 40 de 40, persona externa, mismas salvedades que la revisión 1. Corregido el importador (años como `2020.0`) |
| 2026-12-10 | **Revisión 1 de la auditoría importada y congelada** (#2): 200 de 200, sin valores fuera de las listas, ids iguales a la plantilla. Salvedades declaradas en `PLAN.md` §7.4 |
| 2026-12-09 | **Esqueleto del reporte y guion de la exposición** (PR #22): `just pdf` llena cada número desde las tablas (lo pendiente sale resaltado; `--final` falla); F1 a F3 redactadas con cifras reales; 12 diapositivas y 20 preguntas probables. Queda #44 |
| 2026-12-09 | **#43, bootstrap calibrado** (notebook 05 §0, la regla subida antes de correrla): el percentil 5 decía "hay señal" sin señal hasta 8.2% de las veces y no cumple; el límite t, hasta 6.5%, sí. T0 y N1 se deciden con el límite t, y los IC que deciden la meta de N3, la de T1, T2 y H5, con el intervalo t. Anotado en el preregistro §1 con su fecha |
| 2026-12-09 | **Revisión independiente del PR #20** (subagente) y correcciones: H5 en el test; la CV anidada repite la selección de variables; Optuna y la caché con la huella del experimento; el modelo de despliegue con la banda; el candado exige la apertura registrada; el 05 en un clon limpio; el preregistro §1, §7, §8 y §11 precisados antes de ver la etiqueta. **Ejemplo ficticio de auditoría ideal** para Alfredo (fuera del repositorio: casos inventados, no importable) |
| 2026-12-09 | **Fases 4 a 6 listas para correr al congelar la etiqueta:** pasos 2 y 3 de la selección (`04` §14), notebooks `05` (modelado), `06` (evaluación, con `just evaluar-test` y su registro), `08` (mapa, dominio, ficha y ficha técnica) y `09` (monitoreo). **Ensayo de punta a punta** con etiquetas al azar en una copia aislada (`just ensayo`). El PSI de las entrantes 11/2020 → 05/2025 ya tiene valores reales. D24 propuesta |
| 2026-12-09 | PR #19 fusionado (malla H3 del despliegue) |
| 2026-12-09 | **Malla H3 del despliegue** (#35; `04_variables` §13): 8,828 celdas con la información al 2025-05-31, el mismo código y el perfil típico; estaciones con los cierres del tramo poniente de la Línea 1, con fuentes. #36 resuelto: 8 clubes de nutrición en 11/2020 y 12 en 05/2025, con la clasificación del INEGI en las dos. Cinco nombres genéricos ya no cuentan como cadena (corrigió 11 unidades de 2015; la cohorte sellada no cambia). La tabla de fuentes ya incluye las tablas de estaciones |
| 2026-12-09 | PR #18 fusionado (D23 y la revisión 2) |
| 2026-12-09 | **D23 aprobada** (selección: sale una variable solo si la L1 y la permutación coinciden). La revisión 2 de la auditoría la hará una persona fuera del equipo. PR #17 fusionado (código de la Fase 4) |
| 2026-12-09 | **Código de la Fase 4** (baselines, M1–M4, Optuna, calibración, regla de selección y CV anidada) y de los pasos 2 y 3 de la selección, probado con etiquetas al azar; sus reglas quedaron en `preregistro.md` §7 y §8 antes de entrenar |
| 2026-12-09 | **Fase 3:** variables casi repetidas (paso 1 del #33: salen 3, entran 50), reporte de atípicos y **`Pipeline`** (#34; `pipeline.py`, ajustado dentro de cada fold), con el mapa de calor de correlaciones (`04_variables` §10 a §12) |
| 2026-12-09 | PR #15 fusionado (auditoría de fugas y X del test sellada) |
| 2026-12-09 | **Fase 3: auditoría de fugas** (#31; `04_variables` §9, `reports/tablas/auditoria_fugas.csv`). Ninguna variable enciende la alarma de AUC; las bajas del directorio en 2020, el registro propio y las estaciones dudosas cambian el AUC en milésimas. `just sellar-variables` escribe la X del test (690 filas) con el mismo código que la del entrenamiento, sin mostrarla. Hallazgo: clubes de nutrición en la 722515 de 11/2019 |
| 2026-12-09 | PR #12, #13 y #14 fusionados (fuentes y calidad, variables del DENUE, Censo y movilidad) |
| 2026-12-09 | **Fase 3:** variables del Censo 2020 (interpolación por área) y de movilidad (`04_variables`, 53 variables). El #8 (estaciones) quedó resuelto con el `AÑO` del archivo oficial de SEMOVI y `estaciones_sin_anio.csv`, con fuentes |
| 2026-12-09 | Variables del DENUE del entrenamiento (`04_variables`, 45 variables) y diccionario de datos, primera versión. Se corrigió una fuga: la edición de t0 incluía 6,816 negocios posteriores a la fecha t0 |
| 2026-12-09 | Fuentes y calidad de la Fase 2 (`00_datos`, `03_eda_calidad` §1 a §6): punto del Pacífico de 11/2020, puntos compartidos, duplicados en mercados y SCIAN 2023 parcial en 05/2025 |
| 2026-12-09 | PR #9, #10 y #11 fusionados (pendientes, Gate 0 listo y test sellado); `PENDIENTES.md` con la sección de la Fase 2 |
| 2026-12-09 | **D22 aprobada y test sellado** (`just sellar`): 690 cafeterías en 12 bloques (semilla 2028), banda de 1 km, entrenamiento de 2,261. La Fase 2 empieza con el Gate 0 abierto |
| 2026-12-09 | `particion.py` programado y probado, sin correrlo con datos (espera la etiqueta congelada) |
| 2026-12-09 | Decisión del Gate 0 programada y ensayada con respuestas inventadas; hojas de auditoría con la dirección del INEGI, en Drive (las primeras, sin dirección, a la papelera) |
| 2026-12-09 | Respaldo privado de `.env` (sal de la auditoría y clave del INEGI), guardado por Alfredo fuera del repositorio |
| 2026-12-09 | P2 (integrantes y roles) se deja para después por decisión del equipo; sigue pendiente (#3) |
| 2026-12-09 | PR #8 fusionado (00:04) y tag `fase-1`; la fecha de cierre del tablero se corrige al 2026-12-09 (la de la fusión) |
| 2026-12-08 | **Fase 1 cerrada** (PR `fase-1-cierre`): INPC de la API del INEGI (serie 910392, `just inpc`), comprobado contra los boletines; todo en pesos de 2024 (deflactor 1.3504); entrada en la bitácora |
| 2026-12-08 | PR #7 (coherencia) fusionado |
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
