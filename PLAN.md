# PLAN.md — ¿Dónde sobrevive una cafetería nueva en la CDMX?

Hoja de ruta completa del proyecto final de Minería de Datos (ITAM 2026, Prof. Saúl Caballero).

- La **propuesta v2** (`propuesta/Propuesta_v2_Cafeterias_CDMX.md`) es el documento aprobado: dice **qué** vamos a hacer y **por qué**.
- Este plan dice **cómo**, **en qué orden**, **qué archivo produce cada paso** y **cuándo una fase está terminada**.
- **Si el plan y la propuesta difieren, manda el plan.** Todas las diferencias están en la §19.
- La propuesta solo se actualiza, regenerando su PDF, cuando cambia el diseño: la pregunta, la población, la etiqueta, las ediciones, los criterios o el alcance.

**Última actualización:** 2026-12-11 (v1.52: diapositiva de los datos; el guion pasa del límite). El historial completo está en la §19.

---

## Tablero de estado

| Fase | Nombre | Nivel | Estado | Inicio | Cierre | Entrada en `bitacora/readme.md` | Tag |
|---|---|---|---|---|---|---|---|
| — | Propuesta y verificación de datos | — | ✅ Terminada | 2026-12-07 | 2026-12-08 | "Antes de empezar" | — |
| 0 | Setup: repositorio, entorno y datos | Nv1 | ✅ Terminada: repositorio, entorno, 18 fuentes verificadas y pruebas. El equipo siguió los pasos 1 a 5 del README en otra computadora (#5) | 2026-12-08 | 2026-12-11 | "Fase 0: setup" | `fase-0` |
| G0 | Gate 0: viabilidad de la etiqueta | Nv1 | ✅ Pasa: etiqueta `y_id` (precision y recall entre 0.935 y 0.953) | 2026-12-08 | 2026-12-10 | "Gate 0: la etiqueta pasa la auditoría" | `gate-0` |
| 1 | Entendimiento del negocio | Nv1 | ✅ Terminada | 2026-12-08 | 2026-12-09 | "Fase 1: entendimiento del negocio" | `fase-1` |
| 2 | Entendimiento de los datos | Nv1 | ✅ Terminada: test sellado (D22), fuentes, calidad, variables y diccionario, y el EDA de las hipótesis con la etiqueta congelada (`03` §7) | 2026-12-09 | 2026-12-10 | "Fase 2: entendimiento de los datos" | `fase-2` |
| 3 | Preparación de los datos | Nv1 + Nv2 | ✅ Terminada: 37 variables congeladas, X de A, B y la malla, afluencia del Metro y `Pipeline`. Jorge D. Lafarga revisó la tabla de fugas el 2026-12-10, sin dudas, después de abrir el test (D26) | 2026-12-09 | 2026-12-10 | "Fase 3: preparación de los datos" | `fase-3`, `preregistro` |
| 4 | Modelado | Nv1 | ✅ Terminada: gana **M3** (random forest) por la regla de un error estándar y queda congelado (SHA-256 `895fc7f3…` en el preregistro §13); CV anidada con AUC 0.577 y ΔVE₁₀ +90,925 pesos (T0 y N1 se cumplen con el límite t). Tag y *release* publicados | 2026-12-09 | 2026-12-10 | "Fase 4: modelado" | `fase-4`, `modelo-congelado` |
| 5 | Evaluación | Nv1 + Nv2 | ✅ Terminada: test abierto una sola vez (2026-12-10 18:13). Lectura: **concluyente, con T0 en el filo** (AUC 0.544, límite 0.5018; pasa con 64 de 100 semillas). N1 firme (+163,472 pesos). No se cumplen T2 ni T3. Backtest: AUC 0.570, límite 0.547. Tags publicados | 2026-12-09 | 2026-12-10 | "Fase 5: evaluación" | `test-abierto`, `fase-5` |
| 6 | Despliegue | Nv1 + Nv2 | ✅ Terminada: mapa con leyenda y avisos (4,502 de 8,828 hexágonos con calificación), ficha, ficha técnica y monitoreo. El mapa está publicado y el equipo tiene el video de respaldo | 2026-12-09 | 2026-12-10 | "Fase 6: despliegue" | `fase-6` |
| 7 | Extra causal (Double ML) | Nv3 | ✅ Terminada: una cadena a 250 m va con −9.8 puntos de supervivencia en zonas comerciales (IC de −19.5 a −0.1); placebo en cero. Sugerente, no demostrado | 2026-12-10 | 2026-12-10 | "Fase 7: ¿una cadena cerca perjudica?" | `fase-7` |
| 8 | Entregables: reporte, README final y exposición | Nv1 | ✅ Terminada: reporte con portada e índice, presentación interactiva de 15 diapositivas, guion de 10:25 (pasa del límite por decisión del equipo), explicación en palabras simples, README y auditoría final (v1.49). El equipo leyó los textos, ensayó tres veces y grabó el video. Entrega y exposición: 2026-12-11, 16:00 | 2026-12-09 | 2026-12-11 | "Fase 8: entregables" | `v1.0-entrega` |

**Leyenda:**

- ⬜ pendiente · 🟡 en curso · ✅ terminada · ⛔ bloqueada (se anota por qué) · ✂️ descartada (con el motivo en §19) · ⏸ diferida (tareas de Nv2 o Nv3 que no bloquean el cierre).
- **Nv1** = núcleo, **Nv2** = nivel 2, **Nv3** = nivel 3. Se escriben así para no confundirlos con los criterios de éxito N1–N3.

---

## Contenido

1. Cómo usar este plan
2. El proyecto en una página
3. Decisiones tomadas y pendientes
4. Inventario de datos (verificado)
5. Arquitectura del repositorio, el código y los notebooks
6. Fase 0: setup
7. Gate 0: viabilidad de la etiqueta
8. Fase 1: entendimiento del negocio
9. Fase 2: entendimiento de los datos
10. Fase 3: preparación de los datos
11. Fase 4: modelado
12. Fase 5: evaluación
13. Fase 6: despliegue
14. Fase 7: extra causal (Nv3)
15. Fase 8: entregables
16. Checklist final contra los requisitos del profesor
17. Calendario, dependencias, esfuerzo y roles
18. Riesgos detectados en la verificación y en la revisión
19. Registro de cambios (incluidas las diferencias con la propuesta)
20. Glosario

---

## 1. Cómo usar este plan

### 1.1 Reglas del documento

- Cada tarea es una casilla `- [ ]`. Se marca `- [x]` cuando se cumple, no cuando "ya casi".
- Cada fase tiene la misma estructura:
    - objetivo;
    - **entradas**;
    - tareas;
    - **salidas** (archivos concretos);
    - criterio de salida;
    - responsable sugerido y esfuerzo.
- **Se conservan los tres niveles.** El orden de prioridad es Nv1 → Nv2 → Nv3. Si en algún momento el núcleo estuviera en riesgo, se diferiría trabajo de Nv3 y luego de Nv2, nunca del núcleo.
- **Las tareas de Nv2 que cambian los datos o el modelo** (cohorte B y afluencia del Metro) se hacen **antes de congelar el modelo** (Fase 4). Después ya no se puede cambiar el modelo sin que el resultado cuente como exploratorio.

### 1.2 Protocolo de cierre de fase (obligatorio)

**Quién.** Lo ejecuta el responsable de la fase y lo verifica la persona que revisa el PR. Todo va en **un solo PR**, llamado `fase-N-cierre`, con la lista de `.github/pull_request_template.md`:

1. **Casillas.** Cada casilla de la fase queda marcada, descartada (✂️, con el motivo en la §19) o diferida (⏸). Solo se pueden diferir tareas de Nv2 o Nv3 que no cambian X ni el modelo; esas no bloquean el cierre.
2. **Evidencia** del criterio de salida, pegada en la descripción del PR: tabla, número o captura.
3. **Entrada nueva al final de `bitacora/readme.md`**, con la plantilla de la §1.3.
    - Las entradas anteriores no se reescriben. Si algo cambió, se agrega una nota fechada ("Nota del AAAA-MM-DD: …").
4. **`bitacora/hipotesis.md`**, actualizado con las hipótesis nuevas y los resultados (incluidas las fallidas) y con su origen: equipo o IA.
5. **`bitacora/uso_ia.md`**, actualizado: qué propuso la IA, qué aceptamos, qué rechazamos y **dónde se equivocó**.
6. **Fuentes** (regla 12 de la §1.4):
    - cada cifra nueva de la fase está en el registro de `FUENTES.md` §2;
    - cada fuente externa nueva tiene su entrada verificada en `referencias.bib`;
    - `just pdf` corre sin advertencias de citas.
7. **§19 de este plan**, si algo cambió, y **`PENDIENTES.md`**: se cierra lo que se terminó y se agrega lo nuevo.
8. **Tablero:** estado ✅, fecha de cierre (la de la fusión), nombre de la entrada y tag. También la línea "Última actualización".
9. **Fusión** con *squash* y el mensaje `fase N: cierre`. Después: `git tag -a fase-N -m "…"` y `git push origin fase-N`. Un `git push` normal no sube los tags.

**Al abrir una fase:** estado 🟡 y fecha de inicio, en un commit pequeño.

**Si una fase se reabre** (CRISP-DM es iterativo): vuelve a 🟡 con la nota "reabierta el AAAA-MM-DD por …". Al cerrarla otra vez se agrega una entrada nueva en la bitácora.

### 1.3 Plantilla de `bitacora/readme.md`

**Para qué sirve.** Es el borrador del README final. Ahí se cuenta, fase por fase, qué hicimos, por qué y qué aportó, de modo que al final no se nos olvide nada.

**Para quién se escribe.** Para alguien que no estudió minería de datos: un inversionista, un familiar, un reclutador. Si hace falta un término técnico, se explica en una línea. Máximo una página por entrada.

**Por qué no se llama `readme.md` en la raíz.** En Windows y en macOS los nombres de archivo no distinguen mayúsculas, así que `readme.md` y `README.md` en la misma carpeta chocan. Además, GitHub crea `README.md` al hacer el repositorio. Por eso vive en `bitacora/readme.md`.

```markdown
## Fase N: <nombre> (AAAA-MM-DD a AAAA-MM-DD)

**En una frase:** qué logramos.

**Qué hicimos:** de 3 a 6 viñetas sin jerga.

**Por qué lo hicimos:** qué problema resolvía o qué riesgo evitaba.

**Qué encontramos:** los números clave con contexto y su fuente (tabla o notebook). Por ejemplo, "de cada 10 cafeterías nuevas, 5 ya no estaban cinco años después (reports/tablas/gate0_embudo.csv)".

**Qué le aporta al proyecto:** cómo usa este resultado la siguiente fase.

**Cómo ayuda al cliente:** qué gana el inversionista con esto.

**Decisiones que tomamos y por qué:** incluidas las que cambian el plan.

**Qué salió mal o nos sorprendió:** también cuenta.

**Qué propuso la IA y qué hicimos con eso** (opcional): una o dos líneas.

**Dónde está:** notebooks, archivos y figuras.
```

### 1.4 Reglas de trabajo para todas las fases

1. **Regla de t0.** Cada variable debe existir en la fecha en que se decide.

    | Uso | Edición del DENUE | Fecha t0 (estaciones) | Censo | Año de afluencia |
    |---|---|---|---|---|
    | Cohorte A | 11/2020 | 2019-12-31 | 2020 | 2019 |
    | Cohorte B [Nv2] | 2015 | 2014-12-31 | 2010 | 2014 |
    | Despliegue (mapa y ficha) | 05/2025 | 2025-05-31 | 2020 | 2024 |

2. **El test está sellado.**
    - Al inicio de la Fase 2 la cohorte se parte en dos archivos: `cohorte_a_train.parquet` y `test_sellado.parquet`. Solo `cafes.particion.cargar_test()` lee el segundo.
    - `cargar_test()` y `just evaluar-test` fallan salvo que se cumplan dos condiciones: que exista el tag `modelo-congelado` y que el SHA-256 de `models/modelo_final.joblib` coincida con el registrado en `preregistro.md`.
    - Una prueba automática falla si algún notebook, salvo `02` y `06`, menciona `test_sellado` o `cohorte_a_completa`.
    - Dentro de `src/`, además de `cargar_test()`, solo `sellar_variables()` (Fase 3) lee el archivo sellado. Lo hace para escribir `X_a_test.parquet` y no devuelve datos: solo sus filas, columnas y SHA-256 (`reports/tablas/x_test_resumen.json`).
    - `X_a_test.parquet` solo se abre con `cargar_x_test()`, con el mismo candado que `cargar_test()`, y ningún notebook salvo `06` lo menciona (misma prueba automática).
3. **Semilla global** `SEMILLA = 2026`, definida en `src/cafes/config.py`. Todo lo aleatorio la usa.
4. **Privacidad (LFPDPPP).**
    - `leer_edicion(…, con_pii=False)` es el valor por defecto: la razón social, el teléfono, el correo y la web solo se cargan donde se necesitan, que es en el enlace y los nombres. Fuera de ahí se convierten de inmediato a indicadores 0/1.
    - Ningún notebook imprime razón social, datos de contacto ni nombres de personas; se muestran `id`, agregados o marcas de cadena.
    - Los resultados por establecimiento solo se publican agregados, en hexágonos de resolución 8 con al menos 10 casos.
5. **IA como tutor, no como chofer.**
    - Las hipótesis sugeridas por la IA se anotan con su origen en `bitacora/hipotesis.md`. Las decisiones, en la tabla de la §3.1, con su origen (del equipo, o propuesta por la IA y aprobada por el equipo), y en `bitacora/uso_ia.md`.
    - La nota de uso (`bitacora/uso_ia.md`) es un anexo del reporte.
    - Cada integrante debe poder explicar cualquier línea del código.
6. **Notebooks delgados.**
    - La lógica vive en `src/cafes/`. Los notebooks llaman funciones, muestran resultados e **interpretan**.
    - Cada notebook corre de arriba abajo en un kernel limpio y se sube **con sus salidas**.
    - `just datos` baja todo. Con la variable de entorno `CAFES_NIVEL` (1, 2 o 3) baja solo hasta ese nivel. *(2026-12-10: antes el valor por omisión era 1, y en un clon limpio faltaban 5 fuentes.)*
7. **Cada figura lleva** título, ejes con unidades, la fuente en el pie y un párrafo de interpretación debajo. El pie sigue el formato que exigen los términos del INEGI: *Fuente: elaboración propia con datos de INEGI, DENUE 11/2020.*
8. **Ningún número se escribe a mano en el reporte.**
    - `reporte.md` usa marcadores del tipo `{{ test.auc }}`, y `cafes.reporte` los llena desde `reports/tablas/*.csv`.
    - Un número sin tabla de origen hace fallar la generación.
9. **Git.**
    - Una rama por tema (`fase-3-variables`, por ejemplo) y PR con revisión de otra persona.
    - `main` siempre corre.
    - Los mensajes de commit van en español y en imperativo.
    - Los tags se suben con `git push origin <tag>`.
10. **Pruebas.** Toda función de `src/` que calcula algo con riesgo de fuga o de error silencioso lleva su prueba en `tests/` (§5.4).
11. **Documentación.** Cada función pública lleva un docstring que dice qué hace, sus entradas, sus salidas y sus supuestos. `ruff` verifica las reglas `D` (pydocstyle).
12. **Fuentes y citas** (detalle en `FUENTES.md`).
    - **Estilo:** APA 7 en español. La única fuente de las referencias es `referencias.bib`, que se formatea con pandoc y `estilos/apa.csl`.
    - **Dónde se cita:** el reporte y la propuesta citan con `[@clave]`. Los notebooks, el README y este plan citan en forma corta: "(INEGI, DENUE 11/2020)".
    - **Cifras externas:** todo número que venga de otro lado lleva cita. Incluye porcentajes, tasas, fechas, pesos del paper y definiciones legales.
    - **Cifras propias:** todo número nuestro calculado con datos de otros dice "elaboración propia con datos de …".
    - **Supuestos:** los supuestos del equipo se marcan como tales.
    - **Registro:** cada cifra queda en el registro de `FUENTES.md` §2.
    - **Verificación:** antes de agregar una referencia se verifica. Si tiene DOI, en doi.org; si es un conjunto de datos, con sus metadatos; si es una página, abriéndola y anotando la fecha de consulta.
    - **Generación:** una cita sin entrada hace fallar `just pdf` (`--fail-if-warnings`).

---

## 2. El proyecto en una página

- **Pregunta.** Si abro una cafetería independiente en este punto de la CDMX, ¿qué probabilidad tengo de seguir abierto cinco años después? ¿Cuánto vale eso en pesos y por qué?
- **Cliente.** La persona que invierte en su propia cafetería pequeña y la opera (D1).
- **Etiqueta.**
    - Tomamos las cafeterías independientes que **están en el DENUE 11/2020 y no estaban en el de 2015**: abrieron entre el levantamiento censal de 2014 y el de 2019.
    - Vemos si siguen en el DENUE 05/2025.
    - Es la supervivencia real entre los Censos Económicos 2019 y 2024 (§7.1).
- **Datos.**
    - DENUE (INEGI) en varias ediciones.
    - Censo de Población 2020 y 2010 por AGEB.
    - Estaciones de Metro y Metrobús.
    - Censos Económicos 2019 y 2024, para la inversión y la utilidad.
- **Método.**
    - Variables medidas en t0.
    - Validación por bloques espaciales con banda de exclusión y test sellado.
    - Cuatro baselines: la tasa base, la regla del inversionista y dos réplicas del paper.
    - Cuatro modelos: logística, árbol, Random Forest y boosting con Optuna, cada uno calibrado.
- **Evaluación.**
    - Métricas con intervalos de confianza.
    - La matriz de confusión como estado de resultados, el VE y el umbral t\*.
    - Ranking y sensibilidad.
    - El paper contra la realidad.
- **Producto.**
    - Mapa H3 en GitHub Pages, con dominio de aplicabilidad.
    - Ficha por ubicación y ficha técnica del modelo.
    - Monitoreo con drift medido de verdad.
- **Niveles.**
    - Nv1: todo lo anterior.
    - Nv2: cohorte B y backtest, afluencia del Metro, EDN, K-Means de zonas y ficha con perfil editable.
    - Nv3: Double ML del efecto de las cadenas.
- **Entregables.** Reporte PDF, repositorio con notebooks reproducibles y exposición de 10 minutos.

---

## 3. Decisiones tomadas y pendientes

### 3.1 Decisiones tomadas

| # | Decisión | Valor | Por qué | Fecha |
|---|---|---|---|---|
| D1 | Cliente | Inversionista-operador **independiente** que abre su primera o segunda cafetería de **0 a 10 personas** | (1) El 96.7% de las unidades de la clase 722515 en la CDMX tiene de 0 a 10 personas (CE 2019: 8,323 de 8,605). (2) Es la población que podemos etiquetar. (3) Las cadenas tienen sus propios estudios y sus cierres son decisiones corporativas. (4) Los Censos Económicos dan las cifras financieras de ese estrato. (5) Nos separa del paper, que modela a las cadenas | 2026-12-08 |
| D2 | Niveles | Se conservan Nv1, Nv2 y Nv3, con ese orden de prioridad (§1.1) | Decisión del equipo | 2026-12-08 |
| D3 | Horizonte de G | **5 años**. Sensibilidad con 3 y 7, ajustando también p (§8.2) | Es la ventana que mide la etiqueta (censo 2019 → censo 2024). Usar más años supondría saber qué pasa después del año 5, y eso no lo medimos | 2026-12-08 |
| D4 | Tasa de descuento | **10% real anual**, que equivale a unos 14% nominales. Rango de 4% a 15% real; el 8% anterior se reporta como sensibilidad | (1) Todo se expresa en pesos constantes de 2024, así que la tasa debe ser real. (2) Base: tasa real libre de riesgo de 2.9% (Cetes a 364 días, 6.88%, deflactados con la inflación esperada de 3.89%) a 3.7% (Udibonos a 3 años), más la prima de riesgo de capital para México, de 6.69%. La suma da de 9.6% a 10.4%. Fuentes: Banxico, consulta del 08/12/2026; Banxico, Encuesta de expectativas de noviembre de 2026; Damodaran, 2026. Sustituye al 8% de la v1.1, cuya prima de "unos 5 puntos" no tenía fuente (P5, resuelta por el equipo). (3) **No** se agrega prima por riesgo de cierre, porque el cierre ya está en p(x) y sumarla lo contaría dos veces. (4) La tasa no cambia el ranking de ubicaciones; solo mueve el nivel del VE y el umbral t\* | 2026-12-08 (10%: decisión del equipo sobre P5) |
| D5 | Resolución H3 | **Resolución 9** (0.105 km², hexágonos de unos 350–400 m de ancho) para calificar y para el mapa. **Resolución 8** (0.737 km²) como capa de resumen y para publicar agregados. **Resolución 7 u 8**, con al menos 10 casos por hexágono, para los mapas descriptivos del EDA | La resolución 9 equivale a la zona de influencia caminable y al radio de enlace medido (r\* ≈ 182 m). Un hexágono de resolución 8, de casi 1 km, mezclaría calles muy distintas. Áreas verificadas con `h3.average_hexagon_area` | 2026-12-08 |
| D6 | Repositorio | **Público**, creado por el equipo: <https://github.com/maip-fred/Proyecto_CafeteriasML>. La carpeta local se conecta a ese repositorio | Decisión del equipo (P1). Al ser público, GitHub Pages es gratis y el profesor tiene acceso directo | 2026-12-08 |
| D7 | Notebooks | Sí: 13 notebooks, del 00 al 10, con 04b y 05b para el backtest [Nv2] (§5.3), y la lógica en `src/cafes/` | El profesor pide código 100% reproducible en `.ipynb` | 2026-12-08 |
| D8 | Ediciones del DENUE | **t0 de A:** 11/2020. Sus metadatos dicen que se actualizó con los resultados definitivos de los CE 2019. **Etiqueta de A:** 05/2025; robustez con 11/2024 y 11/2026. **t0 de B:** 2015 (archivo del 25/02/2015, CE 2014). **Etiqueta de B:** 11/2020. **Historia de la zona de B:** 2010. **Despliegue:** 05/2025. **11/2026** solo para monitoreo y como sensibilidad | El CE 2024 entra en la edición 11/2024 (mismo `fecha_alta` = 2024-11), y la 05/2025 conserva el 98.6% de sus `id`. Las ediciones intermedias casi no dan de baja negocios pequeños: de 05/2025 a 11/2026 se conserva el 99.8% de los `id`. Calcular las variables del mapa con 11/2026 contaría como competencia a cafeterías ya cerradas. Por eso el despliegue usa la edición con calidad de censo más reciente | 2026-12-08 |
| D9 | Cómo se detecta un entrante | **A:** su `id` no existe en el DENUE 2015 en ninguna clase, **y** 2016-01 ≤ `fecha_alta` ≤ 2019-11. Las que tienen `fecha_alta` 2020-04 o 2020-11 (unas 69) entraron después del censo y se reportan aparte. **B:** `fecha_alta` posterior a JULIO 2010 en el DENUE 2015, es decir, MARZO 2011, JUNIO 2012, JULIO 2013 o DICIEMBRE 2014. La edición 2010 no tiene `id`, así que no se puede usar el otro criterio | Verificado (§4.2) | 2026-12-08 |
| D10 | Bitácora narrativa | `bitacora/readme.md` | Para que no choque con `README.md` (§1.3) | 2026-12-08 |
| D11 | Formato del reporte | Markdown → PDF, con el generador de la propuesta (weasyprint) y marcadores que se llenan con las tablas (§1.4.8). *2026-12-09: `cafes.pdf` (común a la propuesta y al reporte) y `cafes.reporte` (`just pdf`; en borrador lo que falta sale resaltado y `--final` falla)* | Una sola fuente de verdad, en git; ningún número se copia a mano | 2026-12-08 |
| D12 | Alcaldía como variable | One-hot de las 16 alcaldías, en lugar de la codificación por objetivo de la propuesta | Más simple, sin riesgo de fuga, y con unos 3,000 casos 16 niveles no son problema | 2026-12-08 |
| D13 | Orden de los notebooks | El enlace (02) va antes del EDA (03) | El EDA necesita la etiqueta | 2026-12-08 |
| D14 | Modelo de despliegue | Al abrir el test, el modelo se reentrena con **toda** la cohorte A (entrenamiento y test, sin banda), con los hiperparámetros congelados y el calibrador reajustado con las predicciones fuera de fold de toda A | Las métricas de test describen al modelo de entrenamiento. Sin este paso, el mapa dejaría en gris las zonas de test, porque la banda de exclusión quita las cafeterías de entrenamiento cercanas | 2026-12-08 |
| D15 | Licencia | MIT para el código y los documentos del equipo. Excepciones: `estilos/apa.csl` (CC BY-SA 3.0) y los datos, que siguen los términos del INEGI y CC BY 4.0 | Decisión del equipo; el repositorio es público | 2026-12-08 |
| D16 | Commits | **Desde el 2026-12-08, los commits, los push y los PR los hace la IA**, con el correo privado de GitHub del equipo y la línea `Co-Authored-By`. La fusión a `main` la hace una persona del equipo después de revisar el PR. Los `push --force` necesitan autorización expresa | Decisión del equipo (antes los hacía un integrante, 2026-12-08). La revisión humana del PR cumple la política de IA del curso | 2026-12-08 |
| D17 | Criterio de la condición 1 del Gate 0 (P4) | Se decide con la **estimación puntual ≥ 0.90** de las cuatro cifras. El IC al 95% y las cotas de los no verificables se reportan siempre. Si el límite inferior de alguna cifra queda debajo de 0.85, se declara como limitación y en la Fase 5 se agrega un análisis de sensibilidad al ruido de la etiqueta | Con 200 casos ponderados, el IC de cada cifra mide unos ±5 a 8 puntos. Exigir su límite inferior podría mandar al Plan B por pura falta de muestra, y el Plan B (`y_sitio`) resultó medir densidad (§7, avance). Reportar el IC y la sensibilidad conserva la transparencia sin cambiar a una etiqueta peor. Decisión delegada a la IA por el equipo | 2026-12-08 |
| D18 | Criterio N2 y malla de (I, G) | **N2 se mide con los escenarios desfavorables ya fijados:** mínimo, p̄_top 10 > t\* con r = 15% real (0.598); meta, p̄_top 10 > t\* con n = 3 años, expresado a 5 años (0.697) (`finanzas.umbrales_n2`). La malla de 7 × 7 (0.5 a 2 veces la base, **en escala logarítmica**) queda solo como mapa de calor descriptivo (§12.3) | (1) La versión anterior de N2 (VE_top 10 > 0 en 80% de la malla) **era imposible de cumplir**: ni con supervivencia de 100% en el top 10% pasaba de 79.6% (con pasos lineales, 81.6% solo con 100%). (2) Suponía que I y π se equivocan por separado, y el censo muestra que se mueven juntos (correlación de 0.90 entre alcaldías, `01_negocio.ipynb` §3.1). (3) Los nuevos umbrales salen de los rangos de D3 y D4, no de valores nuevos, y se pueden explicar al cliente. (4) En la malla, la escala logarítmica pone 0.5× y 2× a la misma distancia de la base | 2026-12-08: propuesta de la IA, aprobada por el equipo |
| D19 | Censo para π, I y V5 | **CE 2019** (año de referencia 2018), pasado a pesos de 2024 con el INPC. El CE 2024 queda como sensibilidad si alguien exporta la clase 722515 del manejador en línea del INEGI | (1) Los datos abiertos del CE 2024 son un manejador en línea, sin archivo descargable (INEGI, documento de datos abiertos del CE 2024, verificado el 2026-12-08), así que no serían reproducibles con `just datos`. (2) La cohorte A abrió de 2015 a 2019: el CE 2019 describe la economía de esa época. (3) t\* no depende del deflactor. Propuesta de la IA en la Fase 1 | 2026-12-08: aprobada por el equipo |
| D20 | Sal de la auditoría | Se **publica al cerrar el Gate 0**, en `data/manual/auditoria_sal.txt`. *(Publicada el 2026-12-10 con permiso de Alfredo; `auditoria.sal()` la lee si no hay `.env` y falla si las dos no coinciden.)* Mientras dure la auditoría sigue privada. Sin la sal, el notebook `02` usa los archivos publicados y no los regenera | La sal solo protege que la auditoría sea ciega. Los `id` del DENUE son públicos y no son datos personales. Publicarla permite que cualquiera rehaga la muestra, como pide el profesor (código 100% reproducible). Decisión de la IA; el equipo la revisa en el PR | 2026-12-08 |
| D21 | Poder de la evaluación (antes P6) | (1) **T0:** AUC > 0.5 con IC unilateral al 95%, con todo el test. (2) **N1 unilateral.** (3) **CV espacial anidada** como segunda fuente de evidencia (§11.1), con la tabla de lectura de la §8.3. (4) ΔVE_10 siempre en pesos con su IC. (5) El backtest B → A [Nv2] es la primera prioridad del nivel 2 | El ruido de N1 viene de las unas 67 cafeterías del top 10%, y no lo arregla ningún algoritmo. Con un modelo moderado (AUC 0.58), T0 tiene poder de 0.97 en el test y N1 en la CV anidada de 0.99, contra 0.58 de N1 bilateral en el test (`01_negocio.ipynb` §7.1). N1 es unilateral porque la hipótesis es que el modelo es mejor que el azar. No cambia datos, etiqueta ni modelo | 2026-12-08: opción (b) de P6, propuesta por la IA y aprobada por el equipo |
| D22 | Sellar el test antes de terminar la auditoría (aprobada por Alfredo el 2026-12-09) | La regla del test (entre 15% y 25% de las cafeterías y cierre a ±5 puntos del global) se exige **a la vez con las cuatro etiquetas candidatas** (`y_id`, `y_enlace_rs`, `y_enlace_rc` e `y_sitio`). Así el test sirve con la que elija el Gate 0 y nunca se vuelve a elegir. Si la auditoría obligara a una etiqueta nueva (por ejemplo, otro r\* o s\*), el test **no** se vuelve a elegir: se reporta su cierre en el test y, si queda fuera de ±5 puntos, se declara como limitación. Mientras llega la auditoría, el entrenamiento se trabaja con la etiqueta provisional `y_enlace_rs`, con la etiqueta como parámetro, y todo se vuelve a correr con la congelada | La elección del test solo usa la etiqueta para revisar el balance del cierre; los bloques y la banda dependen de las coordenadas. Con la regla original, sellar con una etiqueta provisional y luego cambiarla obligaba a elegir el test dos veces. La regla nueva es más estricta, se fijó antes de ver respuestas y no usa la auditoría. Se descartó usar respuestas inventadas para cerrar el Gate 0: habrían sido resultados falsos y, además, habrían elegido la etiqueta por construcción |
| D24 | Precisiones de implementación de las Fases 4 a 6 (propuestas por la IA el 2026-12-09; **aprobadas por el equipo el 2026-12-10**, antes de abrir el test) | (1) La lista de variables se congela con el SHA-256 de su tabla (preregistro §7) y el `05` solo entrena con ella. (2) **Ficha:** los 50 modelos de los remuestreos no se guardan (un random forest pesa decenas de MB); se guardan sus p en cada celda de la malla y la ficha usa las de la celda del punto. (3) **Razones:** en la escala del modelo sin calibrar: log-odds en la logística y el boosting; probabilidad en el árbol y el random forest, donde SHAP no da log-odds aditivos. El orden de las razones no cambia. (4) **Dominio:** un valor vacío no cuenta como fuera de rango; se informa aparte. (5) **Robustez:** no se vuelve a medir la etiqueta contra 11/2024 y 11/2026 (ya coincide 98.8% a 99.7%); la cohorte completa queda pendiente. (6) El monitoreo vive en `09_monitoreo`, con el backtest [Nv2] como sección pendiente. (7) **B2b:** la alcaldía de las cafeterías fijas de t0 sale del polígono del Marco Geoestadístico, como en la malla. (8) **Empates en el top k:** el grupo empatado en el corte entra con peso proporcional (`evaluacion.media_top`, preregistro §1); importa en el árbol M2. (9) **Referencia del PSI:** el entrenamiento mientras el test siga sellado, y toda la cohorte A después: el entrenamiento excluye los bloques de test y la banda, y eso solo ya mueve la distribución por alcaldía. (10) **Mapa:** la p y el VE van en dos capas que se alternan (repiten la geometría) en lugar de una capa con selector de color; el archivo sigue debajo de 15 MB (4.9 MB en el ensayo). (11) **Ficha con otro perfil [Nv2]:** no muestra el rango de los remuestreos, porque se calcularon con el perfil típico. (12) **Intervalos t:** la calibración del bootstrap (PENDIENTES #43) puso T0 y N1 en el límite t, según la regla fijada antes. Por coherencia, los demás IC que deciden un criterio (la meta de N3, la de T1, T2 y H5) también son t | La lógica de cada punto está en `PLAN.md` §11 a §13 y en los módulos; ninguna cambia un criterio ni una regla del preregistro |
| D25 | Afluencia del Metro [Nv2] (antes: el portal de la CDMX como única fuente; **aprobada por el equipo el 2026-12-10**) | (1) El portal solo tiene **2021 en adelante**: 2014 y 2019 salen de las páginas *Afluencia de estación por línea* del STC, y el despliegue usa 2024 del portal. Las dos cuentan entradas por torniquete por estación y línea; no hay un año común para compararlas (supuesto declarado). (2) Una tabla del STC solo se usa si en cada bloque la suma de estaciones es igual a los totales por línea y al gran total publicado (2019: 1,655,049,615). (3) Una estación con 0 entradas en todo el año estuvo cerrada: queda faltante. (4) Entra como conteo (log(1 + x) en los lineales). (5) B1b es descriptivo, porque los criterios preregistrados ya nombran a B1, B2a y B2b. (6) Como sí hay 2014, la afluencia entra a las variables comunes de A y B (§10.7) | Usar 2021 habría violado la regla de t0 y además es un año de COVID. Las validaciones contra los totales publicados son lo que hace confiable leer una página web. Propuesta por la IA, dentro del mandato del equipo de hacer el Nv2; aprobada por Alfredo | 2026-12-10 |
| D26 | Tag `preregistro` sin la revisión de la tabla de fugas por un compañero (#32) | Se pone el tag con la etiqueta y las variables congeladas aunque #32 siga pendiente; se declara en el reporte | Decisión de Alfredo (2026-12-10), para no detener el modelado | 2026-12-10 |
| D27 | Cohorte B [Nv2] (antes: Marco Geoestadístico 2010, etiqueta contra 11/2020 y "alta posterior a julio de 2010"; **aprobada por el equipo el 2026-12-10**) | (1) El Censo 2010 se dibuja con los polígonos del **Marco 2020 de la misma clave**: el Marco 2010 ya no se puede descargar del INEGI (las rutas conocidas responden con la página de "no existe"), y 2,430 de las 2,432 AGEB de 2010 conservan su clave, con 8,810,268 de 8,810,393 personas. (2) La etiqueta de B es `y_id` contra el **DENUE 11/2019** (antes del COVID; horizonte de 4.75 años, contra 4.5 de A), con r\* reestimado (112.8 m); contra 11/2020 queda como sensibilidad. (3) Entrante = alta de 2010-08 a 2014-12 (el DENUE 2010 no tiene `id` comparables; se corta en el t0 de B). (4) El tramo Culhuacán–Tláhuac de la Línea 12, cerrado del 2014-03-12 al 2015-11-29, se agrega a `cierres_temporales.csv` | Contra 11/2020 salen *menos* cierres que contra 11/2019 (51.5% contra 53.2%) aunque el horizonte es más largo: el levantamiento en pandemia no dio de baja a negocios cerrados, y además ese año incluye el COVID, que el backtest debe dejar fuera del entrenamiento. Propuesta por la IA; aprobada por Alfredo | 2026-12-10 |
| D23 | Regla de la tabla final de la selección de variables (§10.4; propuesta por la IA, aprobada por Alfredo el 2026-12-09) | Una variable del paso 1 sale **solo si las dos señales coinciden** en que no aporta: la ruta L1 la deja en cero en el C elegido **y** su importancia por permutación media (RF preliminar, folds de validación) es ≤ 0. Las protegidas (las que usan las hipótesis y los baselines) se quedan siempre | Cada método tiene un punto ciego. La L1 no ve efectos no lineales y, entre variables parecidas, deja una casi al azar. La permutación subestima las variables correlacionadas, porque al barajar una la otra la cubre, y es ruidosa con unas 2,000 cafeterías. Exigir que coincidan evita tirar una variable útil por el punto ciego de uno. Se descartaron: no quitar nada más (la selección se quedaría en el paso 1) y quitar con una sola señal (tiraría variables útiles). Se espera poca ganancia en AUC: el beneficio es la justificación (requisito de la F3) y un modelo más fácil de explicar. **Sesgo declarado:** la selección se hace una vez con la CV del entrenamiento y la CV anidada no la repite, así que la CV queda un poco optimista; el test lo corrige | 2026-12-09 |

### 3.2 Decisiones pendientes (las toma el equipo; se anotan aquí con fecha)

*No queda ninguna abierta (2026-12-10).*

| # | Decisión | Opciones | Cuándo |
|---|---|---|---|
| P2 | Integrantes y reparto de los roles R1–R4 | **Integrantes (2026-12-10):** Alfredo S. Ibáñez Vargas, Jorge D. Lafarga Axotla y Valentina Covarrubias. No se asignaron los roles R1–R4: las decisiones se tomaron en equipo | Fase 0 |
| P3 | Fecha de la exposición (D) | **2026-12-11, 16:00** (entrega y exposición; se supo el 2026-12-10 a las 21:58) | En cuanto se conozca. No cambia los niveles (D2), pero sí el calendario de la §17. *2026-12-09: aún no se conoce; el equipo pide terminar lo antes posible. Mientras, se avanza en la ruta crítica sin esperar la fecha, y el Nv2 se decide cuando se sepa* *2026-12-10: **el equipo decide hacer todo el plan (Nv1, Nv2 y Nv3).** Por la §1.1, la afluencia del Metro y la cohorte B van antes de congelar las variables y el modelo; se detuvo la corrida de los pasos 2 y 3 de la selección (`04_variables` §14) antes de que terminara, sin escribir resultados, para repetirla con la afluencia.* |

Resueltas el 2026-12-08: **P1** (repositorio público, ver D6), **P5** (tasa base de 10% real, ver D4) y **P4** (criterio del Gate 0, ver D17). Resuelta el 2026-12-08: **P6** (poder de la evaluación, ver D21).

---

## 4. Inventario de datos (verificado el 2026-12-08)

### 4.1 DENUE: qué hay y qué usamos

- El INEGI publica **26 ediciones del DENUE para la CDMX**: 2010, 2011, 2012, 07/2013, 10/2013, 2015 y luego dos por año, de 01/2016 a **11/2026**, que es la vigente.
- No existen las ediciones 05/2023 ni 11/2025.
- La lista oficial se obtiene de la API del portal de descarga masiva del INEGI.
- Las URL siguen el patrón `https://www.inegi.org.mx/contenidos/masiva/denue/<carpeta>/<archivo>_csv.zip`.
- **Cuidado:** una URL que no existe responde 200 con una página HTML. Hay que revisar que el `Content-Type` sea de zip.

Las ediciones que usamos ya están descargadas en `data/raw/denue/<edición>/`:

| Edición | Uso | Archivo (dentro de `/contenidos/masiva/denue/`) | Zip | Filas en la CDMX | Clase 722515 (fijas) | `id` | CLEE | `fecha_alta` | Codificación |
|---|---|---|---|---|---|---|---|---|---|
| 2010 | Historia de la zona, cohorte B [Nv2] | `2010/denue_09_2010_csv.zip` | 18.5 MB | 416,898 | No existe: es SCIAN 2007 y las cafeterías están en la 722219, que es mixta | No | No | No | latin-1 |
| 2015 | t0 de B; referencia de los entrantes de A | `2015/denue_09_25022015_csv.zip` | 36.7 MB | 452,347 | 7,864 (6,576) | Sí | No | Sí ("JULIO 2010", "MARZO 2011", "JUNIO 2012", "JULIO 2013", "DICIEMBRE 2014") | UTF-8 |
| 11/2019 y 04/2020 | Apoyo: consistencia del `id` | `2019_11/denue_09_1119_csv.zip`, `2020_04/denue_09_0420_csv.zip` | 37 MB c/u | 466,301 / 470,363 | 9,216 / 9,073 | Sí | No | Sí | latin-1 |
| **11/2020** | **t0 de A**; etiqueta de B | `2020_11/denue_09_1120_csv.zip` | 38.1 MB | 474,328 | 9,226 (7,752) | Sí | No | Sí | latin-1 |
| 11/2024 | Robustez de la etiqueta A | `2024_11/denue_09_1124_csv.zip` | 44.9 MB | 458,228 | 9,574 (8,206) | Sí | Sí | Sí | latin-1 |
| **05/2025** | **Etiqueta de A; despliegue** | `2025_05/denue_09_0525_csv.zip` | 44.9 MB | 460,762 | 9,797 (8,432) | Sí | Sí | Sí | latin-1 |
| 05/2026 | Robustez y monitoreo | `2026_05/denue_09_0526_csv.zip` | 45.4 MB | 462,732 | 9,860 (8,472) | Sí | Sí | Sí | latin-1 |
| 11/2026 (vigente) | Monitoreo y sensibilidad del mapa | `denue_09_csv.zip`. Esta URL apunta siempre a la edición vigente; la fechada se agrega a `config.py` cuando exista (probablemente `2026_11/denue_09_1126_csv.zip`) | 48.2 MB | 463,740 | 9,884 (8,497) | Sí | Sí | Sí | latin-1 |

**Esquemas.** Hay cuatro, y la armonización (§6.3) los lleva a uno solo:

- **2010:** nombres largos en español, sin `id` ni `fecha_alta`.
- **2015:** nombres largos en español; la fecha se llama "Fecha de incorporación al DENUE", con el mes en palabras.
- **11/2019 a 05/2026:** nombres cortos en minúsculas (`id`, `nom_estab`, …). Desde **11/2024** se agrega `clee`. Hay al menos un `fecha_alta` con espacio en lugar de guion ("2017 03").
- **11/2026:** los mismos nombres en mayúsculas, más `CVEGEO`.

**Sobre la CLEE.** El DENUE 11/2020 no la trae, así que el enlace de la cohorte A es por `id`. La CLEE solo sirve como verificación cruzada entre 11/2024, 05/2025 y las ediciones de 2026.

### 4.2 Hallazgos de la verificación

Son cifras **preliminares**, calculadas con un script exploratorio. El Gate 0 las rehace con el código definitivo.

| Pregunta | Resultado | Lectura |
|---|---|---|
| ¿Se conserva el `id` entre ediciones intermedias? | 11/2019 → 04/2020: 100%; 04/2020 → 11/2020: 98.0%; 11/2024 → 05/2025: 98.6%; 05/2025 → 11/2026: 99.8% | El `id` es estable. Las ediciones intermedias casi no dan de baja negocios pequeños |
| ¿Y entre censos? | De las cafeterías de 2015, 61.1% siguen en 11/2020. De las de 11/2020, 61.0% siguen en 05/2025 | Consistente con una mortalidad real de negocios |
| ¿Cuántas desaparecidas reaparecen con otro `id`? | Mismo nombre normalizado, a 100 m o menos, con un `id` nuevo: 2.1% (2015 → 2020) y 1.4% (2020 → 2025) | El cambio de clave es raro; el rescate es un ajuste fino |
| Entrantes de la cohorte A | 4,267 cafeterías de 11/2020 cuyo `id` no estaba en 2015: 3,702 fijas y 565 semifijas. Al quitar la lista cruda de cadenas, quedan **3,141** independientes fijas | Mucho más que el mínimo de 1,000 del Gate 0 |
| ¿Coinciden los dos criterios de entrante? | De las 4,267, solo 13 tienen `fecha_alta` de 2010 o 2014; 3,949 tienen 2019-11 y 69 tienen 2020-04 o 2020-11 | Coincidencia mayor al 99%. Las de 2020 se excluyen (D9) |
| Cierre aparente de A | **49.3%** de las independientes fijas no aparecen en 05/2025 | Dentro del rango del Gate 0 (de 20% a 80%) |
| Efecto de la edad | Siguen en 05/2025 el 69.2% de las que ya existían en 2015, contra el 51.4% de las nuevas | Confirma la premisa: las nuevas cierran más |
| Enlaces por `id` | 58.2% conservan exactamente el nombre normalizado; 92.8% conservan la clase SCIAN | **42% cambian de nombre**: puede ser una corrección o un negocio distinto en el mismo local. La auditoría lo resuelve (§7.4) |
| Desplazamiento de las coordenadas | Mediana 1 m; p90 68 m; **p95 182 m**; p99 2,463 m | r\* preliminar ≈ 180 m; radio de `y_sitio` ≈ 70 m (§7.3) |
| Subtipo "café" por palabras clave | 1,309 de 3,141 (42%), con un cierre de 49.0% | La prueba de robustez con solo cafeterías tiene tamaño suficiente |
| Definición de cadena | "Cinco o más con el mismo nombre" atrapa nombres **genéricos** ("jugos y licuados", "cafeteria sin nombre", "fuente de sodas") | Hacen falta una lista de nombres genéricos y la agrupación por razón social (§7.2) |
| Entrantes de B | En 2015 hay cafeterías fijas con `fecha_alta` de MARZO 2011 (30), JUNIO 2012 (49), JULIO 2013 (11) y DICIEMBRE 2014 | B se define como "posterior a JULIO 2010" (D9) |

### 4.3 Otras fuentes

| Fuente | Uso | Dónde | Estado |
|---|---|---|---|
| Censo de Población 2020, AGEB urbana CDMX | Población residente (A y despliegue) | `inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/ageb_manzana/ageb_mza_urbana_09_cpv2020_csv.zip` (13.0 MB) | ✔ Descargado. Variables verificadas: `POBTOT`, `P_15A17`, `P_18A24`, `GRAPROES`, `VPH_INTER`, `VPH_AUTOM`, `TVIVPARHAB`. Mezcla filas de AGEB y de manzana |
| Censo de Población 2010, AGEB urbana CDMX | Población residente (B) [Nv2] | `inegi.org.mx/contenidos/programas/ccpv/2010/datosabiertos/ageb_y_manzana/resageburb_09_2010_csv.zip` (9.8 MB) | ✔ Descargado. Mismas variables, con nombres en minúsculas |
| Marco Geoestadístico (versión de 2020), CDMX | Polígonos de AGEB y alcaldías; contorno de la CDMX | `inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/marcogeo/889463807469/09_ciudaddemexico.zip` (83.2 MB) | ✔ Descargado el 2026-12-08. Versión confirmada en su `léeme.txt`: corte al cierre del Censo de Población y Vivienda 2020 |
| Marco Geoestadístico 2010 | Polígonos de las AGEB de 2010 para la cohorte B [Nv2] | inegi.org.mx | ✂️ Ya no se puede bajar; se usan los de 2020 con la misma clave (D27) |
| Líneas y estaciones del Metro | Distancia a las estaciones abiertas en t0 | `datos.cdmx.gob.mx/dataset/lineas-y-estaciones-del-metro` (SHP, XLSX y KMZ; actualizado 2026-09-01) | ✔ Descargado. El archivo SHP trae el `AÑO` de apertura; las que no lo traen están en `estaciones_sin_anio.csv` |
| Líneas y estaciones del Metrobús | Igual que el Metro | `datos.cdmx.gob.mx/dataset/geolocalizacion-metrobus` | ✔ Descargado. Igual que el Metro |
| Afluencia diaria del Metro | Afluencia de la estación más cercana; variante B1b [Nv2] | `datos.cdmx.gob.mx/dataset/afluencia-diaria-del-metro-cdmx` (2021 a 10/2026) y, para 2014 y 2019, `metro.cdmx.gob.mx/afluencia-de-estacion-por-linea-<año>` (STC) | ✔ *2026-12-10:* el portal empieza en 2021; 2014 y 2019 salen del STC, validados contra sus totales publicados (D25). `just afluencia` |
| Censos Económicos 2019, datos abiertos CDMX | I, G y R: estrato 0–10 de la clase 722515 | `inegi.org.mx/contenidos/programas/ce/2019/Datosabiertos/ce2019_cdmx_csv.zip` (8.5 MB) | ✔ Descargado. Tiene 48 filas de la 722515 por alcaldía y estrato |
| Censos Económicos 2024 | Actualizar I, G y R | SAIC o datos abiertos. La URL de datos abiertos con el patrón de 2019 no existe | ✂️ No hay archivo descargable; la base es el CE 2019 en pesos de 2024 (D19) |
| INPC (INEGI) | Pasar todo a pesos de 2024 | API del INEGI, serie 910392 | ✔ `data/manual/inpc_mensual.csv` (`just inpc`) |
| Tasas de Banxico | Fundamento de la tasa (D4) | Banxico, "Tasas de interés en el mercado de valores" (SIE) | ✔ Consultado el 08/12/2026: Cetes a 364 días en 6.88% nominal; Udibonos a 3 años en 3.66% real |
| Encuesta de expectativas de Banxico | Inflación esperada, para pasar de tasa nominal a real | Banxico, Encuesta de noviembre de 2026, cuadro 2 | ✔ Mediana a 12 meses: 3.89% |
| Primas de riesgo por país (Damodaran) | Prima de riesgo de capital (D4) | NYU Stern, `ctryprem.html` (actualizado el 2026-01-05) | ✔ México, Baa2: diferencial por incumplimiento de 1.62%, prima país de 2.46%, prima total de 6.69% |
| Tablas de comparación del SCIAN (2007↔2013, 2013↔2018, 2018↔2023) | Estabilidad de la clase 722515; descripción de 2010 | inegi.org.mx (SCIAN) | ✔ Verificado el 2026-12-10 (§6.3) |
| EDN 2020, 2021 y 2023, y simulador de esperanza de vida de los negocios | Validación externa [Nv2]; ajuste por truncamiento (§8.2) | inegi.org.mx | ✔ Usado en `06_evaluacion` §11 (§12.6) |

**Cifras del CE 2019 para la clase 722515 en la CDMX, estrato de 0 a 10 personas.** Son 8,323 unidades. Cifras por unidad, en pesos de 2018 (el año de referencia del censo):

| Concepto (variable del CE) | Por unidad |
|---|---|
| Ingresos (M000A) | $891,750 al año |
| Gastos por consumo de bienes y servicios (K000A) | $585,330 al año |
| Remuneraciones (J000A) | $61,689 al año |
| Excedente antes de pagar el trabajo del dueño | $244,731 al año |
| Propietarios y familiares sin remuneración (H020A / UE) | 1.25 personas |
| Remuneración media por trabajador remunerado (J000A / H010A) | $50,087 al año |
| **Utilidad económica π**, ya descontado el trabajo no pagado | **$182,103 al año** |
| Activos fijos (Q000A) | $267,232 |
| Activos fijos menos 5 años de depreciación (Q000A − 5·Q000B) | $155,799 |

**Lo que se sigue de estas cifras.** Con I ≈ activos fijos + 2 meses de gastos ≈ $364,787, G = π × FA(10%, 5) = π × 3.7908 ≈ $690,312 y R = 0 (con π sin redondear; `finanzas.supuestos()` las reproduce desde el archivo del censo):

- **t\* ≈ 0.53.** Queda por encima de la tasa base de supervivencia de la cohorte A: 0.476 con la etiqueta provisional del Gate 0 (`y_enlace_rs`; la estimación de la verificación era de unos 0.507). Con 8% real sería 0.50.
- En promedio, abrir una cafetería pequeña en un punto cualquiera no recupera su inversión: VE_azar ≈ 0.476 × $690,312 − $364,787 ≈ −$36 mil (con la estimación de la verificación, unos −$15 mil). El valor del modelo está en **distinguir los puntos que sí convienen**, y por eso la sensibilidad (§12.3) es un resultado central.
- t\* no depende del deflactor: I y G se deflactan igual.

---

## 5. Arquitectura del repositorio, el código y los notebooks

### 5.1 Estructura

```
<repo>/                         # el nombre lo define el equipo
├── README.md                   # la portada: qué es, resultados y cómo reproducirlo paso a paso
├── PLAN.md                     # este documento
├── PENDIENTES.md              # lista viva de lo que falta, con responsable y qué bloquea
├── FUENTES.md                  # reglas de citas, registro de cifras externas y referencias verificadas
├── referencias.bib             # única fuente de las referencias (APA 7)
├── estilos/apa.csl             # estilo APA 7 (CSL, CC BY-SA 3.0) con dos ajustes para español documentados
├── pyproject.toml · uv.lock · .python-version · justfile · .gitignore · LICENSE (MIT)
├── .github/pull_request_template.md   # lista del protocolo de cierre (§1.2)
├── preregistro.md              # criterios, etiqueta, test, variables, modelos, hash del modelo
├── model_card.md               # ficha técnica del modelo (Fase 6)
├── bitacora/
│   ├── readme.md               # narración por fase en lenguaje natural; insumo del README final
│   ├── hipotesis.md            # bitácora de hipótesis, incluidas las fallidas, y su origen (equipo o IA)
│   └── uso_ia.md               # qué propuso la IA, qué aceptamos, dónde se equivocó (anexo del reporte)
├── data/
│   ├── README.md               # fuentes: URL, fecha, checksum, licencia y cómo se obtuvo cada una
│   ├── manifest.csv            # lo genera `just datos`
│   ├── raw/                    # NO se sube: zips originales, una carpeta por fuente y edición
│   ├── interim/                # NO se sube: parquet armonizados
│   ├── processed/              # NO se sube: cohortes, test sellado, matrices de variables, malla
│   └── manual/                 # SÍ se sube: tablas hechas a mano, sin datos personales
│       ├── estaciones_sin_anio.csv    # estaciones sin AÑO en SEMOVI, con fecha y fuente
│       ├── cierres_temporales.csv     # cierres temporales de estaciones, con fuente
│       ├── cadenas_revisadas.csv      # marca, ¿es cadena?, motivo
│       ├── nombres_genericos.csv      # nombres que no son marca
│       ├── inpc_mensual.csv           # inflación, de la API del INEGI
│       ├── afluencia_metro_anual.csv  # y afluencia_nombres.csv [Nv2]
│       ├── bloques.csv                # centroides de los 60 bloques y cuáles son de test
│       └── auditoria_*.csv            # la auditoría, con el id cifrado y la sal publicada
├── src/cafes/                  # paquete instalable (uv sync lo instala en modo editable)
├── tests/                      # pytest
├── notebooks/                  # 00 a 10, con 04b y 05b (§5.3)
├── models/                     # NO se sube: los dos congelados se bajan con `just modelos`; los demás se regeneran
├── reports/
│   ├── reporte.md · reporte.pdf          # `just pdf`
│   ├── exposicion.md · guion.pdf         # guion, reparto y preguntas probables (`just pdf`)
│   ├── explicacion.md · explicacion.pdf  # el proyecto en palabras simples (`just pdf`)
│   ├── diapositivas.html · diapositivas.pdf   # `just diapositivas`
│   ├── recursos/               # logo del ITAM y código QR del mapa
│   ├── figuras/                # PNG a 200 dpi, generadas por los notebooks
│   ├── tablas/                 # CSV de todos los números citados en el reporte
│   └── optuna/                 # estudios de Optuna (SQLite)
├── docs/                       # GitHub Pages: index.html (mapa), presentacion.html y ficha técnica en HTML
└── propuesta/                  # propuesta v2 (md, pdf y generador) y v1/ (el borrador original)
```

**Lo que NO se sube** (`.gitignore`):

```
/data/raw/
/data/interim/
/data/processed/
/models/
.venv/
__pycache__/
.ipynb_checkpoints/
/notas_curso/
/Location-Recommendation-System-for-Opening-a-New-Coffee-Shop*.pdf
*.zip
.env
```

- `notas_curso/` es la copia de las notas del profesor.
- El PDF del paper tiene derechos de IEEE: se cita con su DOI.
- La sal que cifra el `id` de la auditoría vive en `.env` (§7.4).

### 5.2 Módulos de `src/cafes/`

| Módulo | Responsabilidad | Funciones principales |
|---|---|---|
| `config.py` | Rutas, `SEMILLA`, ediciones, URL (incluida la de respaldo de la vigente), fechas t0, radios, constantes financieras base, `CAFES_NIVEL` | `variable_entorno()` |
| `descarga.py` | Descargar sin repetir lo ya descargado; verificar que sea un zip y que dé el SHA-256 de `manifest.csv`; bajar los modelos congelados | `descargar_todo()`, `verificar_manifest()`, `bajar_modelos()` |
| `inpc.py` | INPC mensual de la API del INEGI (serie 910392), sin imprimir la clave | `parsear_serie()`, `recortar()`, `bajar()`, `main()` |
| `archivos.py` | Escritura de archivos publicados que nunca los cambia en silencio | `escribir_o_verificar()` |
| `comparar.py` | Dice si volver a correr los notebooks dio los mismos resultados que los publicados; el redondeo no cuenta | `comparar()`, `diferencias()` |
| `calidad.py` | Tabla de fuentes y calidad por edición (§9.2 y §9.3); no usa la etiqueta | `tabla_fuentes()`, `calidad_edicion()`, `vacios()`, `compartidos()`, `scian_declarado()`, `esquema_edicion()` |
| `censo.py` | Variables del Censo por AGEB, interpoladas por área en círculos de 500 m | `leer_ageb_2020()`, `poligonos_ageb_2020()`, `ageb_con_datos()`, `interpolar()` |
| `movilidad.py` | Estaciones de Metro y Metrobús abiertas en t0 (cohorte A) o en cualquier fecha (despliegue), con el `AÑO` de SEMOVI, `estaciones_sin_anio.csv` y `cierres_temporales.csv` | `estaciones()`, `abiertas_en_t0_a()`, `abiertas_en()`, `cierres()`, `unicas()`, `variables_movilidad()` |
| `afluencia.py` [Nv2] | Afluencia del Metro por estación: lee y valida las tablas del STC (2014 y 2019) y el archivo diario del portal (2024 y 2025), lleva los nombres a la capa y escribe `data/manual/afluencia_metro_anual.csv` (`just afluencia`) | `leer_stc()`, `anual_stc()`, `anual_ckan()`, `por_estacion()`, `normalizar()`, `canonico()`, `reparar()`, `bajar_y_tabular()` |
| `denue.py` | Leer y armonizar los cuatro esquemas | `leer_edicion(ed, con_pii=False)` |
| `nombres.py` | Normalizar nombres y razones sociales; nombres genéricos; cadenas; subtipo | `normalizar()`, `es_generico()`, `marcar_cadenas()`, `subtipo()` |
| `enlace.py` | Enlace por `id`, similitud, rescate, r\*, las tres etiquetas | `enlazar_por_id()`, `radio_empirico()`, `rescatar()`, `etiquetar()` |
| `auditoria.py` | Muestra estratificada; precision y recall ponderados con bootstrap estratificado; cotas con no verificables; kappa; sal y archivos publicados que nunca se sobrescriben (D20) | `muestra_auditoria()`, `metricas_auditoria()`, `sal()`, `decidir_gate0()` |
| `hoja_auditoria.py` | Excel de la auditoría, uno por revisión, con instrucciones, listas y enlaces; importación de respuestas sin borrar las capturadas | `exportar()`, `leer_excel()`, `combinar()` |
| `geo.py` | Haversine, `BallTree`, vecinos en un radio, proyección EPSG:6372 y el contorno de la CDMX | `haversine_m()`, `arbol()`, `vecinos_en_radio()`, `a_metros()`, `contorno_cdmx()`, `dentro_cdmx()` |
| `malla.py` | Malla H3 de resolución 9 del despliegue (§10.6): celdas, alcaldía, perfil típico y su X | `celdas()`, `celdas_cdmx()`, `alcaldias()`, `perfil_tipico()`, `construir()` |
| `variables.py` | Variables del DENUE; nada posterior a t0 | `preparar_universo(edicion, hasta)`, `hasta_t0()`, `marcar_cadenas_universo()`, `cierre_historico()`, `construir_variables(puntos, t0, anterior, anios)`, `diccionario()` |
| `matriz.py` | La **misma** función arma la X completa (DENUE, Censo y movilidad) para el entrenamiento, el test, B y la malla; falla si X trae una columna fuera del diccionario | `contexto_a()`, `contexto_despliegue()`, `construir(puntos, ctx, solo_ubicacion=False)`, `columnas()`, `verificar_columnas()` |
| `fugas.py` | Auditoría de fugas (§10.3): la tabla por variable, las bajas posteriores a t0, el registro previo, las estaciones dudosas y la alarma de AUC de cada variable sola | `tabla()`, `universo_con_bajas()`, `registro_previo()`, `estaciones_alternativas()`, `comparar()`, `auc_univariada()`, `alarma()` |
| `seleccion.py` | Selección de variables (§10.4): paso 1, pares con \|r\| de Spearman > 0.9, sin la etiqueta; pasos 2 y 3 (ruta L1 y permutación de un RF preliminar en los folds de validación) y la tabla final, que corren con la etiqueta congelada | `pares_correlacionados()`, `quitar_correlacionadas()`, `ruta_l1()`, `permutacion_rf()`, `tabla_final()`, `pasos_2_y_3()` (los pasos 2 y 3 juntos: los usa la CV anidada en cada fold externo), `figura_ruta_l1()` |
| `pipeline.py` | Preprocesamiento dentro del `Pipeline` (§10.1 y §10.5): imputación, indicador de faltante, winsorizador, log(1 + x), escala y one-hot; el tipo sale de la unidad del diccionario | `preprocesador(variables, modelo)`, `tipos()`, `Winsorizador`, `atipicos()` |
| `particion.py` | Bloques, sellado del test, `GroupKFold` con banda, candados (modelo congelado **y** apertura registrada), X del test sellada, registro de aperturas y la banda para el modelo de despliegue | `crear_bloques()`, `sellar()`, `cargar_train()`, `cargar_test()`, `sellar_variables()`, `cargar_x_test()`, `cargar_banda()`, `registrar_apertura()`, `aperturas()`, `GroupKFoldConBanda` |
| `baselines.py` | B0, B1, B1b [Nv2], B2a y B2b como estimadores de scikit-learn, para que pasen por la misma CV que los modelos; B1b [Nv2] cuando exista `afluencia_metro` | `b0()`, `b1()`, `b2a()`, `ScoreAHP`, `b2b()`, `entrenar_cadena()`, `score_cadena_oof()` |
| `modelos.py` | Folds, M1–M4, Optuna con estudios guardados, calibración, regla de un error estándar, modelo final y CV anidada (D21) | `Datos`, `Ajustes`, `folds()`, `ajustar_m1()` … `ajustar_boosting()`, `estudio()`, `elegir_calibrador()`, `seleccionar()`, `cv_anidada()`, `ModeloFinal` |
| `evaluacion.py` | Métricas de la §11.6 (log-loss, AUC, PR-AUC de cierre, Brier, ECE) por fold y su resumen; top k, deciles con lift, matriz de confusión, reporte de clasificación, curva de confiabilidad y **bootstrap por bloques** (§12.2) | `metricas()`, `ece()`, `por_fold()`, `resumen()`, `top()`, `deciles()`, `confusion()`, `reporte_clasificacion()`, `curva_confiabilidad()`, `bootstrap_bloques()`, `intervalo()` |
| `criterios.py` | Los criterios del preregistro §1 (T0–T4, N1–N3, H5) con sus reglas exactas, en el test y en la CV anidada, y la tabla de lectura; los intervalos t que deciden; la calibración del bootstrap con scores sin señal | `cifras()`, `evaluar()`, `resumen()`, `tabla()`, `excluye()`, `lectura()`, `limite_t()`, `intervalo_t()`, `auc_rangos()`, `score_nulo()`, `calibrar_bootstrap()`, `resumen_calibracion()` |
| `preregistro.py` | Escribe una sola vez, y lee, lo que se congela: la etiqueta (§3), la lista de variables con el SHA-256 de su tabla (§7) y el SHA-256 del modelo (§13) | `escribir_etiqueta()`, `escribir_variables()`, `variables_congeladas()`, `escribir_hash_modelo()`, `estado()` |
| `modelado.py` | El flujo del notebook `05`: datos, score de B2b, modelo sin entrenar con los hiperparámetros congelados, importancia en CV, guardar sin reemplazar el congelado, caché de la CV anidada, y la clave de los estudios de Optuna, que solo cambia si cambia el código que decide el modelo | `datos()`, `cafes_t0_ubicacion()`, `score_b2b_oof()`, `modelo_b2b()`, `estimador_fijo()`, `importancia_cv()`, `guardar_modelo()`, `clave_experimento()`, `codigo_decisivo()`, `en_cache()` |
| `etiqueta.py` | La etiqueta congelada del Gate 0, leída del preregistro §3; mientras no exista, nada corre con la etiqueta real | `congelada()` |
| `cohortes.py` | Embudo de la cohorte A (§7.1) | `embudo_cohorte_a()`, `ids_edicion()` |
| `graficas.py` | Estilo común de las figuras, pie de fuente y tablas deterministas para los notebooks | `estilo()`, `pie_fuente()`, `guardar()`, `tabla()` |
| `finanzas.py` | Lectura del CE 2019; π, I, G, R, V5, VE, t\*, ΔVE, sensibilidad, umbrales de N2, malla descriptiva, deflactor del INPC y efecto mínimo detectable, y simulación de poder de T0 y N1 (D21); estado de resultados, curva de beneficio y tornado del VE (§12.3) | `leer_ce2019()`, `cifras_ce()`, `supuestos()`, `ve()`, `umbral()`, `delta_ve()`, `valor_politica()`, `escenarios()`, `sensibilidad()`, `tornado_ve()`, `estado_resultados()`, `curva_beneficio()`, `umbrales_n2()`, `malla_ve()`, `por_alcaldia()`, `simular_poder()`, `deflactor()`, `efecto_minimo_detectable()` |
| `zonas.py` [Nv2] | K-Means de zonas, perfiles y asignación a la malla | `elegir_k()`, `ajustar()`, `centroides()`, `nombres()`, `asignar()`, `cierre_por_zona()` |
| `mapa.py` | Calificar la malla, dominio de aplicabilidad, razones (SHAP o coeficiente × valor) y el mapa de folium (§13.1 y §13.2) | `calificar()`, `dominio()`, `contribuciones()`, `razones()`, `resumen_res8()`, `mapa_html()` |
| `ficha.py` | La ficha por ubicación (§13.3) y las p de los 50 remuestreos por bloques en cada celda | `evaluar_ubicacion()`, `remuestreos()`, `Recursos`, `como_tabla()`, `como_texto()`, `contexto_guardado()`; línea de comando: `just ficha` |
| `monitoreo.py` | PSI de las variables y las entrantes entre ediciones censales (§13.5) | `psi()`, `psi_categorica()`, `tabla_psi()`, `nivel()`, `entrantes()` |
| `backtest.py` [Nv2] | La cohorte B (población, etiquetas contra 11/2019 y 11/2020, bloques), sus datos, la selección de variables con el procedimiento de A y la parte descriptiva de H2 | `construir_cohorte()`, `variables_candidatas()`, `datos()`, `seleccionar_variables()`, `cierre_por_quintil()` |
| `ensayo.py` | Ensayo de punta a punta con etiquetas al azar en una copia aislada (`just ensayo`) | `preparar()`, `verificar_aislamiento()`, `correr()`, `resumen()` |
| `pdf.py` | Markdown → PDF con citas APA 7 (pandoc y weasyprint), común a la propuesta y al reporte | `css()`, `a_html()`, `indice()`, `documento()`, `escribir()` |
| `reporte.py` | Llena los marcadores `{{ nombre }}` del reporte, el guion y la explicación con las tablas, numera figuras y tablas, arma el índice y genera los tres PDF (`just pdf`) | `CIFRAS`, `DOCUMENTOS`, `valor()`, `llenar()`, `numerar()`, `generar()` |
| `diapositivas.py` | Llena `reports/diapositivas.html` con las mismas cifras del reporte, dibuja sus gráficas y genera la página interactiva y el PDF (`just diapositivas`) | `GRAFICAS`, `armar()`, `a_web()`, `generar()` |
| `eda.py` | El EDA de las hipótesis: intervalos de Wilson, diferencias y pendientes con bootstrap por bloques, y qué mide `dist_indep` | `wilson()`, `diferencia()`, `pendiente()`, `simpson()`, `por_clase()`, `punto_compartido()` |
| `edn.py` [Nv2] | Comparación de la tasa de cierre con las cifras del INEGI (§12.6) | `anualizar()`, `tabla()`, `dentro_del_rango()` |
| `robustez.py` | La cohorte completa, con las cafeterías que ya existían (§12.5) | `datos_cohorte_completa()`, `resumen_por_grupo()` |
| `causal.py` [Nv3] | Double ML (el `dml()` del capítulo 9, con folds por bloque y error estándar agrupado) | `controles()`, `tratamiento()`, `placebo()`, `iv_agrupado()`, `dml_plr()` |

### 5.3 Notebooks

Cada notebook empieza con una celda que dice qué pregunta responde, qué entra y qué sale, y termina con "Conclusiones de este notebook". Si un mapa interactivo hace pesado un notebook, se muestra como PNG con el enlace a Pages.

| Notebook | Fase | Nivel | Contenido |
|---|---|---|---|
| `00_datos.ipynb` | 0 y 2 | Nv1 | Inventario de las fuentes, manifest, esquemas y conteos por edición |
| `01_negocio.ipynb` | 1 | Nv1 | Cliente, pregunta, supuestos financieros (π, I, G, R, t\*), criterios de éxito y poder de la evaluación (T0 y N1). No usa la etiqueta; la comparación de t\* con la tasa base está en `02` y en `06` |
| `02_enlace_etiqueta.ipynb` | G0 | Nv1 | Embudo de la cohorte A, enlace, r\*, las tres etiquetas, auditoría, decisión del Gate 0 y comparación de t\* con la tasa base |
| `03_eda_calidad.ipynb` | 2 | Nv1 | Sellado del test, calidad, variables del DENUE (primera versión), EDA de H1–H4 y H6, diccionario |
| `04_variables.ipynb` | 3 | Nv1 + Nv2 | Censo, movilidad, auditoría de fugas, selección, pipeline y malla |
| `04b_cohorte_b.ipynb` | 3 | Nv2 | Cohorte B: embudo, etiqueta, variables y la parte descriptiva de H2 |
| `05_modelado.ipynb` | 4 | Nv1 | Baselines, M1–M4, Optuna, calibración, selección, congelamiento y H5 en CV |
| `05b_modelo_b.ipynb` | 4 | Nv2 | El modelo del backtest, con el mismo procedimiento que el principal |
| `06_evaluacion.ipynb` | 5 | Nv1 + Nv2 | Apertura del test, métricas, finanzas, el paper contra la realidad, robustez, interpretación, ética, decisión, modelo de despliegue, backtest y validación con el EDN [Nv2] |
| `07_zonas.ipynb` | 5 | Nv2 | K-Means de zonas y perfiles con nombre |
| `08_despliegue.ipynb` | 6 | Nv1 (zonas: Nv2) | Malla calificada, dominio de aplicabilidad, mapa, ficha y ficha técnica |
| `09_monitoreo.ipynb` | 6 | Nv1 | PSI real, calidad del dato y estrategia de mantenimiento |
| `10_dml_cadenas.ipynb` | 7 | Nv3 | Efecto de una cadena cercana con Double ML y placebo |

### 5.4 Pruebas automáticas (`tests/`)

| Prueba | Qué garantiza |
|---|---|
| `test_geo.py` | Los anillos cuentan bien en datos de juguete con distancias conocidas; la propia cafetería **no** cuenta como su competencia; haversine contra un valor calculado a mano |
| `test_descarga.py` | La página HTML de "no existe" no se acepta como zip; la fecha del diccionario del DENUE se lee bien; un archivo ya registrado no se vuelve a bajar; un archivo que cambió respecto al manifest es error, también si se acaba de bajar; `just datos` baja todo lo que `just verificar` revisa; un modelo solo se guarda con el SHA-256 del preregistro |
| `test_denue.py` | Los cuatro esquemas dan las mismas columnas y tipos; "JULIO 2010" → 2010-07; "2017 03" → 2017-03; con `con_pii=False` no hay columnas de datos personales |
| `test_nombres.py` | La normalización quita acentos y sufijos societarios; los nombres genéricos no cuentan como cadena |
| `test_enlace.py` | Un `id` que reaparece sobrevive; un cambio de `id` con el mismo nombre a r\* o menos sobrevive; una mudanza a más de r\* cuenta como cierre |
| `test_auditoria.py` | Precision y recall ponderados contra un ejemplo hecho a mano con dos estratos; sin la sal no se inventa una; un archivo de auditoría publicado nunca se sobrescribe |
| `test_hoja_auditoria.py` | Un Excel por revisión, con listas y enlaces; las respuestas se importan sin borrar nunca una ya capturada; una categoría fuera de la lista es error |
| `test_gate0.py` | Desacuerdos y resoluciones; la regla de posible reemplazo sigue a la mitad que decide, y en empate es "cierre"; la etiqueta principal y su empate de F1; con una auditoría de juguete sin errores, la condición 1 se cumple |
| `test_particion.py` | Ninguna cafetería de entrenamiento está a menos de la banda de una de test o de validación; `cargar_test()` falla sin el tag `modelo-congelado` o si el hash no coincide; ningún notebook salvo `02` y `06` menciona los archivos sellados, y ninguno salvo `06` la X del test; `sellar_variables()` escribe la X sin devolver ningún valor y `cargar_x_test()` tiene el mismo candado; la apertura del test se registra una vez y la segunda exige `--forzar`; sin la apertura registrada no se abre el test; la banda es lo que no es entrenamiento ni test, con el mismo candado; las distancias se comprueban por fuerza bruta, par por par |
| `test_fugas.py` | X trae exactamente las columnas del diccionario (una etiqueta no puede colarse); `matriz.construir` es la suma de sus tres familias; devolver las bajas no duplica negocios y vuelve a marcar las cadenas; el registro previo, las estaciones alternativas, el AUC de una variable sola y su alarma dan lo esperado en datos de juguete; la tabla cubre el diccionario y cita solo pruebas que existen |
| `test_censo.py` | Un círculo completamente dentro de una AGEB da exactamente las variables de esa AGEB; los porcentajes se ponderan por su denominador |
| `test_variables.py` | La matriz X de un punto no cambia si se agregan establecimientos posteriores a t0 (y sin el filtro sí cambiaría); en un barrio de juguete, cada anillo, familia, distancia, suma de personal, historia y variable del establecimiento da lo esperado; 250 m exactos van al primer anillo; los códigos del SCIAN 2023 caen en su familia |
| `test_pipeline.py` | El winsorizador y el imputador aprenden sus percentiles solo en entrenamiento, y con la CV espacial cada fold aprende los suyos; la binaria rara no se recorta; una categoría nueva da ceros; los árboles no recortan ni transforman; el reporte de atípicos cuenta bien |
| `test_seleccion.py` | Los pares se miden por rangos; de cada par se queda la protegida o, si no, la primera del diccionario; un par ya resuelto no quita otra variable; las protegidas existen en el diccionario; con datos de juguete, la L1 y la permutación encuentran la variable con señal; en la tabla final una variable sale solo si las dos señales coinciden; la tabla final ignora las filas del paso 1 sin variable que sale |
| `test_evaluacion.py` | El ECE contra un valor calculado a mano; la PR-AUC usa "cierra" como clase positiva; el error estándar entre folds; el top k desempata en orden; deciles, lift y captura; la matriz de confusión y el reporte en un umbral; el intervalo unilateral es el percentil 5 |
| `test_criterios.py` | Las cifras contra un cálculo a mano; con señal se cumplen T0, N1, T1 y T2 y sin señal T0 no; sin un baseline, N3 y T2 quedan sin decidir; H5 compara al paper con B1 y se rechaza si el paper es el modelo con señal; los pesos no salen como "$-0"; la lectura es la del preregistro; el bootstrap remuestrea bloques completos; el AUC por rangos es el de scikit-learn con empates; T0 y N1 usan el límite t y T2 el intervalo t; sin señal, la calibración da pocos falsos positivos; el score nulo no usa la etiqueta y se parece dentro del bloque |
| `test_reporte.py` | Una cifra se lee de un CSV con filtros o de un JSON, con su formato; lo que no existe es pendiente y un filtro ambiguo es error; sin "$-0"; el borrador marca las pendientes y el final falla; cada marcador del reporte y de la exposición está registrado; toda cifra cuya tabla ya existe se resuelve |
| `test_preregistro.py` | La etiqueta, la lista de variables y el hash del modelo se escriben una vez y no se reemplazan; si la tabla de la selección cambia después de congelarla, se detecta, pero no por los finales de línea de Windows; el preregistro real tiene cada línea pendiente una vez |
| `test_modelado.py` | `estimador_fijo` reproduce al modelo final en M1–M4b; la importancia en CV encuentra la variable con señal; `guardar_modelo` no reemplaza uno congelado y, en un clon limpio, solo guarda el reentrenado si tiene el SHA-256 congelado; la caché calcula una vez y su clave cambia con la etiqueta y los ajustes; el código que decide el modelo sigue igual que al congelarlo; la CV anidada repite la selección de variables en cada fold |
| `test_mapa.py` | La decisión usa t\*; las razones encuentran la variable con señal (M1, M3 y M4a); el dominio marca lo lejano, lo fuera de rango y la categoría nueva; el mapa sale idéntico en dos corridas y con los avisos; los remuestreos dan un rango; el PSI vale 0 sin cambio y pasa 0.25 con un corrimiento de una desviación; el cuadro de cada hexágono no se sale de la pantalla; la ficha cabe en la terminal; el contexto que se guarda en disco no lleva nombres ni razón social |
| `test_etiqueta.py` | La etiqueta se lee del preregistro, y una que no es candidata es error |
| `test_baselines.py` | B0 es la tasa del entrenamiento; POI suma todas las familias a 1 km; el score AHP respeta pesos y signos con la escala del entrenamiento; B2b califica cada cafetería con un modelo que no vio su zona y sin variables de cadenas |
| `test_modelos.py` | Con una cohorte de juguete: los folds son siempre los mismos; el early stopping aparta bloques completos; la regla de un error estándar; el calibrador corrige una probabilidad exagerada; toda la selección de punta a punta aprende una señal conocida y, con una etiqueta al azar, ningún modelo parece bueno; el estudio de Optuna se carga sin reoptimizar; el modelo final se guarda y predice igual; la CV anidada valida cada fila una vez |
| `test_finanzas.py` | t\* = (I − R)/(G + V5 − R); el VE en t\* vale 0; FA(10%, 5) = 3.7908 y FA(8%, 5) = 3.9927; π, I y V5 contra un censo de juguete calculado a mano; el deflactor no cambia t\*; el efecto mínimo detectable contra un cálculo a mano; el estado de resultados no cuenta dos veces lo que no se abre; la curva de beneficio acumula en orden de p; el tornado en la base da el VE base; con los datos, el CE 2019 reproduce π = $182,103 e I = $364,787 |
| `test_inpc.py` | La respuesta de la API se lee y se recorta bien; otra serie (no mensual o el indicador viejo 628194) es error; la clave nunca aparece en un mensaje; con los datos, el CSV publicado coincide con los boletines del INEGI (diciembre de 2024 = 137.949; 4.21% anual) |
| `test_calidad.py` | Duplicados, puntos compartidos, coordenadas fuera, semifijos, estrato vacío, fechas censuradas y posteriores a la edición, en una edición de juguete; con los datos, las filas de la tabla de fuentes coinciden con el inventario |
| `test_censo.py` (cont.) | Con dos AGEB cuadradas y un círculo en su borde, los conteos y los cocientes ponderados dan lo esperado; una AGEB suprimida no entra en ese cociente; con los datos, faltan exactamente las 2 AGEB sin polígono |
| `test_movilidad.py` | Solo cuentan las estaciones abiertas en t0 (ni las de 2020, ni las sin verificar, ni las de la ruta de 2022); un transbordo cuenta una vez; en otra fecha cuentan lo que ya abrió y se quitan los cierres temporales; con los datos, las 195 de Metro están abiertas en 2019, `abiertas_en(2019-12-31)` da lo mismo que la regla de la cohorte A, y el 2025-05-31 la Línea 1 tiene 17 estaciones y Tacubaya sigue con las Líneas 7 y 9 |
| `test_afluencia.py` | Las tablas del STC se suman por trimestre y los nombres se llevan a la capa; el bloque anual debe ser la suma de los trimestres; una tabla que no cuadra con su gran total se rechaza; una estación que falta en un trimestre es error; el texto mal codificado se repara; el archivo diario exige el año completo y una estación con 0 en todo el año queda faltante |
| `test_malla.py` | Una celda entra si toca una AGEB urbana o tiene un negocio a 1 km o menos; el perfil típico es la mediana y la moda; la X del mapa tiene las columnas del modelo y una celda no se excluye a sí misma; con los datos, las celdas cubren la superficie de la CDMX y el Zócalo cae en Cuauhtémoc |
| `test_archivos.py` | Lo publicado no se reescribe; una diferencia de redondeo se acepta donde se pide; una decisión distinta siempre es error |
| `test_comparar.py` | El redondeo no es un cambio; un número, un texto, una fila o un archivo distintos sí se reportan |
| `test_eda.py` | Wilson, las tasas, las diferencias y las pendientes contra valores conocidos; Simpson cambia de signo en un caso hecho para eso; compartir el punto se separa de estar en una plaza |
| `test_backtest.py` [Nv2] | El cierre por quintil; la lectura usa el límite t; el cambio de importancia entre épocas; el modelo B solo se guarda con su SHA-256; las variables comunes no incluyen el cierre histórico |
| `test_edn.py` [Nv2] | La tasa anual contra un cálculo a mano; los meses entre ediciones; la tabla y su rango |
| `test_robustez.py` | No se arma si el test no está abierto; la antigüedad entra con su tipo; el resumen por grupo |
| `test_zonas.py` [Nv2] | La K se elige dentro del rango fijado; K-Means se ajusta, se nombra y se asigna a la malla; los nombres repetidos se numeran; el cierre por zona |
| `test_causal.py` [Nv3] | Con datos simulados, el Double ML recupera el efecto verdadero y la comparación ingenua no; sin efecto, da cero; el redondeo de θ₀ no llega al segundo paso; los controles no incluyen cadenas ni variables del establecimiento |
| `test_diapositivas.py` | Las cifras se llenan, las diapositivas se numeran y lo que falta se avisa; `--final` falla si falta algo; las barras miden lo que dicen; la página va en un solo archivo; el guion tiene una entrada por diapositiva, los mismos clics y no pasa de 10:25 |
| `test_ensayo.py` | Cada reemplazo del ensayo aparece una sola vez en el código; la cohorte completa no usa la etiqueta real en el ensayo |

### 5.5 Entorno

- Python 3.13 con **uv**, como el curso. Las versiones quedan fijadas en `uv.lock`.
- Dependencias del curso: `numpy`, `pandas`, `pyarrow`, `matplotlib`, `seaborn`, `scikit-learn`, `xgboost`, `lightgbm`, `optuna`, `jupyter`, `ipykernel`, `nbconvert`.
- Dependencias que agregamos, cada una justificada en el README:

| Paquete | Para qué |
|---|---|
| `geopandas`, `shapely`, `pyogrio` | Polígonos de AGEB y alcaldías; estaciones en SHP |
| `h3` (v4) | Malla hexagonal |
| `folium` | Mapa HTML |
| `shap` | Explicaciones (tiene ruedas para Python 3.13) |
| `rapidfuzz` | Similitud de nombres |
| `openpyxl` | Estaciones en XLSX |
| `scipy` | Inferencia |
| `weasyprint` y `pypandoc-binary` | PDF del reporte y de la propuesta, con las citas resueltas por pandoc (citeproc) |

- Desarrollo: `pytest` y `ruff`.
- **just**, para las recetas: `uv tool install rust-just`, ya verificado (instala `just` 1.59), o `sudo apt install just`.
- **Notas por sistema:**
    - macOS: LightGBM y XGBoost requieren `libomp` (`brew install libomp`).
    - Windows: weasyprint requiere Pango. Si da problemas, el PDF lo genera un integrante con Linux o macOS.

### 5.6 Recetas del `justfile`

| Receta | Qué hace |
|---|---|
| `just setup` | `uv sync` y registra el kernel `cafes` |
| `just datos` | Descarga todo, escribe `data/manifest.csv` y verifica los checksums. Si un archivo ya existe con el checksum correcto, no lo vuelve a bajar |
| `just interim` | Armoniza las nueve ediciones del DENUE a parquet |
| `just modelos` | Baja a `models/` los dos modelos congelados, de la *release* de GitHub, y comprueba su SHA-256 |
| `just verificar` | Revisa los SHA-256 de `data/raw` contra el manifest |
| `just inpc` | Baja el INPC de la API del INEGI (necesita `INEGI_TOKEN` en `.env`) y escribe o comprueba `data/manual/inpc_mensual.csv`. Para replicar no hace falta: el CSV está en el repositorio |
| `just sellar` | Sella el test (§9.1, D22). Si `data/manual/bloques.csv` existe, usa esos bloques y da el mismo test |
| `just auditoria-excel` / `just auditoria-importar <archivos>` | Arman los dos Excel de la auditoría (§7.4) y pasan sus respuestas a `data/manual/auditoria_respuestas.csv` |
| `just test` / `just test-rapido` / `just lint` / `just formato` | `pytest` (todas, o solo las que no necesitan `data/raw`); `ruff check` y `ruff format --check`; `ruff format` y `ruff check --fix` |
| `just propuesta` / `just referencias` | Regeneran el PDF de la propuesta y la lista de referencias de `FUENTES.md` |
| `just nb <nombre>` | Ejecuta un notebook en su lugar (`jupyter nbconvert --execute --inplace`) |
| `just notebooks` | Ejecuta los notebooks en el orden de sus dependencias: `02`, `01`, `00`, `sellar`, `04`, `04b`, `sellar-variables`, `03`, `05`, `05b`, `06`, `07`, `08`, `09` y `10`. Mientras falte la etiqueta o el modelo, `05`, `06` y `08` solo dicen que están pendientes. Al volver a correr `06` con el mismo modelo (mismo hash) **se reproducen** los resultados del test, no se hace una evaluación nueva |
| `just comparar` | Compara las tablas de `reports/tablas/` y `data/manual/` con las del último commit y dice si dan los mismos resultados, sin contar el redondeo (`comparar.py`). `just notebooks` lo corre al final |
| `just reproducir` | Desde un clon limpio: `setup`, `datos`, `verificar`, `modelos`, `interim`, `test` y `notebooks` |
| `just congelar etiqueta <y>` / `just congelar variables` / `just congelar modelo` | Escriben en `preregistro.md` la etiqueta (§3), la lista de variables con el SHA-256 de su tabla (§7) o el SHA-256 del modelo (§13). Nunca reemplazan un valor congelado |
| `just evaluar-test` | Abre el test por primera vez y corre el `06`. Exige el tag `modelo-congelado` y el hash correcto. Después se niega a correr otra vez salvo con `--forzar`, y ese uso queda registrado en `reports/tablas/registro_test.csv` (`particion.registrar_apertura`) |
| `just ensayo` | Ensayo de punta a punta con etiquetas al azar en una copia aislada (`ensayo.py`); `--completo` usa los ajustes del plan |
| `just nb 08_despliegue` | Regenera `docs/index.html` |
| `just mapa` | Abre el mapa en <http://localhost:8000> |
| `just ficha LAT LON` | La ficha de una ubicación, con `--inversion`, `--utilidad`, `--web`, `--estrato`, … |
| `just diapositivas` | Genera `docs/presentacion.html` (interactiva) y `reports/diapositivas.pdf` |
| `just pdf` | Genera `reports/reporte.pdf`, `guion.pdf` y `explicacion.pdf` (`--solo` para uno): llena los marcadores con las tablas y resuelve las citas con pandoc. Falla ante cualquier cita sin entrada |

---

## 6. Fase 0: setup

**Objetivo.** Que cualquier integrante pueda clonar el repositorio, instalar el entorno, bajar los datos y correr las pruebas en menos de 30 minutos.

**Entradas:** el link del repositorio (equipo), la carpeta local actual (propuesta, plan, bitácora y `data/raw` ya descargado).

**Responsable sugerido:** R1 (datos) y R2 (entorno). **Esfuerzo:** unos 1.5 días-persona.

### 6.1 Repositorio

- [x] Recibir el link del repositorio y resolver P1: público, <https://github.com/maip-fred/Proyecto_CafeteriasML> (2026-12-08).
- [x] Resolver P2 (integrantes y roles). *(2026-12-10)*
- [x] Conectar la carpeta local: primer push el 2026-12-08; PR #1 (`fase-0`) fusionado el 2026-12-08. *La fusión fue antes de cumplir el criterio de salida; la fase se cerró el 2026-12-11, con el PR de la entrega.*
    - Si el repositorio está vacío: `git init -b main`, `git remote add origin <url>` y el primer push.
    - Si GitHub ya creó un `README.md` o un `.gitignore`: primero `git pull origin main --allow-unrelated-histories` y luego se combinan.
- [x] Escribir el `.gitignore` de la §5.1 y verificar con `git status` que no se cuelan los datos, `notas_curso/` ni el PDF del paper.
- [x] Mover el borrador v1 (`Propuesta proyecto final - Cafeterias CDMX.pdf`) a `propuesta/v1/` y subirlo; es trabajo del equipo. El PDF del paper se queda local.
- [x] Escribir la portada provisional de `README.md`: qué es el proyecto, más enlaces al tablero de `PLAN.md` y a `bitacora/readme.md`. No repite el estado, para que no se desactualice.
- [x] Escribir `.github/pull_request_template.md` con la lista de la §1.2.
- [x] Configurar GitHub Pages desde `/docs` en `main`, con un `docs/index.html` provisional: <https://maip-fred.github.io/Proyecto_CafeteriasML/> (2026-12-08).
- [x] Dar acceso al profesor: el repositorio es público (D6).
- [x] Configurar el repo: solo *squash merge* y borrado automático de las ramas fusionadas (2026-12-08). La protección de `main` con aprobación obligatoria espera a que haya más integrantes.

### 6.2 Entorno

- [x] `pyproject.toml` con el paquete `cafes` (código en `src/`) y las dependencias de la §5.5; Python 3.13.
- [x] `uv lock` (152 paquetes; Python 3.13.12) y subir `uv.lock`.
- [x] `justfile`, al principio con `setup`, `datos`, `interim`, `test` y `lint`; también `verificar`, `test-rapido`, `formato`, `nb`, `propuesta` y `referencias`.
- [x] Configurar `ruff` (incluidas las reglas `D`) y `pytest` en `pyproject.toml`.
- [x] **Prueba de humo por integrante.** Cada quien corre `just setup`, `just datos`, `just interim` y `just test`, y marca su fila:

| Integrante | Sistema | Setup | Datos | Interim | Pruebas | Notas (libomp, Pango, …) |
|---|---|---|---|---|---|---|
| maip-fred | Linux (WSL2) | ✅ | ✅ | ✅ | ✅ | 2026-12-08. Corrida preparada por la IA en esta máquina; confirmar al clonar el repo |
| Equipo, en otra computadora | Sin anotar | ✅ | ✅ | ✅ | ✅ | 2026-12-11. Pasos 1 a 5 del README, informado por Alfredo |

### 6.3 Datos

- [x] `descarga.py` con las fuentes de la §4 y sus URL en `config.py`.
    - Ediciones del DENUE: 2010, 2015, 11/2019, 04/2020, 11/2020, 11/2024, 05/2025, 05/2026 y la vigente, guardada como `2026_11`.
    - Verifica que cada archivo sea un zip de verdad.
- [x] Bajar el resto *(2026-12-08: Marco Geoestadístico 2020 y estaciones bajados; el INPC se bajó en la Fase 1 con `just inpc`; la afluencia, el 2026-12-10 (D25); el Marco 2010 ya no se puede bajar (D27))*:
    - Censo 2020 y Censo 2010 por AGEB.
    - Marco Geoestadístico 2020, confirmando la versión, y el de 2010 [Nv2].
    - Estaciones de Metro y Metrobús en SHP.
    - CE 2019.
    - INPC.
    - Afluencia [Nv2].
- [x] **Localizar el CE 2024** de la clase 722515 en la CDMX por estrato: primero en datos abiertos, luego en el SAIC. Si no existe con ese detalle, se anota y la base queda en CE 2019 actualizada con el INPC. *(2026-12-08: los datos abiertos del CE 2024 son un manejador en línea, sin archivo descargable. La base queda en el CE 2019 (D19); el CE 2024 es sensibilidad opcional.)*
- [x] `manifest.csv` con `fuente`, `edicion`, `url`, `fecha_descarga`, `bytes`, `sha256`, `licencia` (y `archivo` y `cita`): 15 fuentes.
- [x] `data/README.md` con el origen de cada fuente, cómo se obtuvo, su licencia y cómo se cita: la clave de `referencias.bib` y la frase de atribución ("Fuente: INEGI, …" o CC BY 4.0 para la CDMX).
- [x] **Referencias pendientes** (`FUENTES.md` §5): *(2026-12-10: las aperturas salen del `AÑO` del archivo oficial de SEMOVI; lo que sigue con fuente de prensa está dicho en `FUENTES.md` §5)*
    - versiones del software tomadas de `uv.lock`;
    - el Marco Geoestadístico, con su versión confirmada;
    - fuentes oficiales para las fechas de apertura y cierre de las líneas;
    - el tramo de 2020 de la Línea 5.
    - Licencias: "Términos de Libre Uso de la Información del INEGI" y la licencia del portal de datos abiertos de la CDMX.
- [x] **`denue.py`: armonizar a un esquema común.** Las nueve ediciones están en `data/interim/` y sus conteos coinciden con la §4.1. Columnas de salida: `id`, `clee`, `nom_estab`, `raz_social`*, `codigo_act`, `per_ocu`, `per_ocu_medio`, `telefono`*, `correoelec`*, `www`*, `tiene_tel`, `tiene_correo`, `tiene_web`, `tipo_unidad`, `lat`, `lon`, `cve_mun`, `ageb`, `fecha_alta` (año-mes), `edicion`. (*Solo con `con_pii=True`.)
    - Codificación: UTF-8 en 2015 y latin-1 en las demás.
    - `id` como texto sin ceros a la izquierda.
    - `fecha_alta` acepta "JULIO 2010", "2010-07" y "2017 03".
    - `per_ocu` como categoría ordenada.
    - **`per_ocu_medio`**: 0–5 → 3, 6–10 → 8, 11–30 → 20.5, 31–50 → 40.5, 51–100 → 75.5, 101–250 → 175.5, 251 y más → 300.
        - En el primer estrato se usa 3, el punto medio de 1–5, porque un negocio en operación tiene al menos una persona.
        - El valor de "251 y más" se prueba también con 500, como sensibilidad. *(2026-12-10: variante de robustez del `06` §5 con `variables.personal_500`, que reproduce exactamente `oficinas_pd_500` y `pob_diurna_500` con 300; con 500, su correlación de rangos en el entrenamiento es de 0.998 y 0.996. Va en la robustez del modelo, no en el tornado, porque no toca los supuestos financieros.)*
    - Salida: `data/interim/denue_<ed>.parquet`.
- [x] **`data/manual/aperturas_estaciones.csv`**: sistema, línea, estación, fecha de apertura y fuente. *(2026-12-08: creada con las seis filas verificadas, por tramo. **Reemplazada el 2026-12-09:** el archivo de SEMOVI trae el `AÑO` de cada estación; las que no lo traen están en `estaciones_sin_anio.csv` y los cierres temporales en `cierres_temporales.csv`, todas con fuente. El código ya no la usa.)*
    - Si la línea abrió por tramos, la fecha es la del tramo.
    - Ampliaciones del Metrobús posteriores a 2019, como la de la Línea 5 (hasta Preparatoria 1 el 2021-05-03, según El Universal; el tramo San Lázaro–Las Bombas es de 2020, con la fecha por confirmar). La Línea 7 empezó a operar, parcialmente, el 2018-02-28 (Chilango), después del t0 de B. Cada fecha lleva su fuente en la tabla (ver `FUENTES.md`).
    - **Cierres temporales:** el tramo de la Línea 12 que cerró en mayo de 2021. Fechas verificadas en prensa (`FUENTES.md`): cierre el 2021-05-03, reapertura del subterráneo el 2023-01-15 y del elevado completo el 2024-01-30; confirmar con una fuente oficial. Para t0 = 2019-12-31 está abierta; para el despliegue (2025-05-31) también.
- [x] Primera versión de `nombres_genericos.csv` (con la lista de la §4.2) y de `cadenas_revisadas.csv` (solo el encabezado; se llena en el Gate 0).
- [x] Verificar con las tablas de comparación del INEGI que la clase 722515 tiene el mismo contenido en SCIAN 2013, 2018 y 2023. Anotar la equivalencia de la 722219 (SCIAN 2007), que solo se usa para describir 2010. *(2026-12-10: las tablas 2018–2013 [@inegi_scian2018_2013] y 2023–2018 [@inegi_scian2023_2018] solo listan las clases que cambiaron, y la 722515 no aparece en ninguna: **mismo contenido en 2013, 2018 y 2023**. En SCIAN 2007 [@inegi_scian2013_2007], la 722515 es una parte de la 722110 (servicio completo) más una parte de la 722219 (servicio limitado): por eso en el DENUE 2010 las cafeterías no se pueden aislar, y la cohorte B solo usa su total de establecimientos (D27). El SCIAN 2023 aclara que el café con pan propio o con tostado propio va en la 722515.)*
- [x] Verificar los códigos SCIAN de las familias de demanda (§10.2) contra SCIAN 2018 y 2023. *(2026-12-10: de las 186 clases de la tabla 2023–2018 y las 84 de la 2018–2013, ninguna fila empareja una clase de una familia con otra de fuera; los cambios (comercio 46, información 511 → 513 y 515 → 516, 931410 → 931411/931412, educación básica 6111) quedan dentro de la misma familia, como ya se había visto en los datos de 05/2025 (`variables.FAMILIAS`).)*

### 6.4 Esqueletos de documentos

- [x] `preregistro.md` con sus secciones vacías:
    - criterios y fórmulas;
    - efecto mínimo detectable;
    - etiqueta;
    - cohorte;
    - bloques de test;
    - bandas;
    - variables;
    - modelos y regla de selección;
    - escenario financiero base;
    - puntos de operación;
    - análisis principales y exploratorios;
    - backtest [Nv2];
    - hash del modelo.
- [x] `bitacora/hipotesis.md` con H1–H6 de la propuesta, en una tabla: hipótesis, origen (equipo o IA), fecha, cómo se prueba, resultado y estado.
- [x] `bitacora/uso_ia.md`: fecha, qué se pidió, qué propuso la IA, qué aceptamos, qué rechazamos, dónde se equivocó y cómo lo verificamos. Las primeras entradas ya se pueden escribir: la revisión de la propuesta, la verificación de datos y este plan.
- [x] `model_card.md` con su esqueleto (§13.4).

### 6.5 Salidas y criterio de salida

**Salidas:**

- El repositorio con su estructura, `uv.lock`, `justfile` y la plantilla de PR.
- `manifest.csv` y `data/README.md`.
- Los parquet de `interim/`.
- `test_denue.py` en verde.

**Criterio de salida:**

- Al menos dos integrantes completaron la prueba de humo.
- P1 y P2 están resueltas.
- La entrada "Fase 0" está en `bitacora/readme.md`.

---

## 7. Gate 0: viabilidad de la etiqueta (`02_enlace_etiqueta.ipynb`)

**Objetivo.** Demostrar que la etiqueta "sobrevivió / cerró" es confiable y que hay suficientes casos antes de invertir en lo demás.

**Entradas:** `interim/denue_{2015,2020_11,2024_11,2025_05,2026_05,2026_11}.parquet`, el contorno de la CDMX (Marco Geoestadístico), `nombres_genericos.csv` y `cadenas_revisadas.csv`.

**Responsable sugerido:** R1, con todo el equipo en la auditoría. **Esfuerzo:** unos 3.5 días-persona, de los cuales la auditoría son unas 240 revisiones de 4 a 6 minutos (16–24 horas-persona).

> **Avance al 2026-12-08** (en `main` desde el PR #4; notebook `02_enlace_etiqueta.ipynb`; todo es elaboración propia con datos del DENUE). Las cifras ya incluyen la revisión de cadenas dudosas:
>
> - **Cohorte A: 3,345 entrantes independientes** (`gate0_embudo.csv`). La cifra preliminar de la §4.2 era de unas 3,141.
> - **r\* = 120 m**: el p95 del desplazamiento de los 1,199 pares confiables. El preliminar de unos 180 m se había calculado con todos los enlaces.
> - **Estratos:** E1 1,199 · E2a (posible reemplazo) 248 · E2b 152 · E3 (rescatadas) 83 · E4 (sin enlace) 1,663.
> - **Tasa de cierre:** `y_id` 54.9% · `y_enlace_rs` 52.4% · `y_enlace_rc` 59.2% · `y_sitio` 32.6%.
> - **`y_sitio` mide densidad:** su cierre baja de 47% en el decil menos denso a 6% en el más denso (`gate0_sitio_densidad.csv`).
> - **Robustez:** `y_enlace_rs` coincide en 98.9% de los casos contra 11/2024 y en 99.7% contra 11/2026.
> - **t\* = 0.528 contra una supervivencia base de 0.476** (`y_enlace_rs`, provisional): abrir al azar tiene VE negativo.
> - **Condiciones 2 y 3 del Gate 0: se cumplen.** La 1 se cumplió el 2026-12-10, con la auditoría.
>
> **Desviaciones del plan, decididas antes de auditar:**
>
> 1. **Nombres genéricos por vocabulario** (`nombres.VOCABULARIO_GENERICO`). Sin esta regla, unas 700 cafeterías se contaban como cadena.
> 2. **Auditoría ciega con dos archivos publicados.** Las etiquetas van en `auditoria_enlace.csv` y las respuestas en `auditoria_respuestas.csv`. La hoja con coordenadas no se publica.
> 3. **Equivalencias de `estado_real`:**
>     - opera o cambió de nombre → sobrevivió;
>     - local vacío, otro negocio o se mudó → cerró, porque la pregunta es por la ubicación;
>     - no verificable → cotas.
> 4. **`id_cifrado`** usa los primeros 16 caracteres hexadecimales del SHA-256.
> 5. **Cadenas dudosas** (13 marcas: "La Michoacana" y sus variantes, "Jugos y licuados" más un nombre de pila, "El Oasis", "Cafetería El Cafecito"): **no son cadena** (`cadenas_revisadas.csv`). Son nombres compartidos por dueños independientes, sin franquiciante común.
>
> **La auditoría manual terminó el 2026-12-10** y el Gate 0 pasó con `y_id` (§7.4 y §7.5).

### 7.1 Cohorte A: embudo de selección

- [x] Aplicar los filtros en este orden y reportar cuántas cafeterías quedan en cada paso, en una tabla y en una figura de embudo:
    1. Clase 722515 en el DENUE 11/2020.
    2. Unidad fija; se excluyen los semifijos.
    3. Coordenadas válidas dentro del contorno de la CDMX.
    4. No es cadena (§7.2).
    5. Entrante: su `id` no está en el DENUE 2015 en ninguna clase.
    6. 2016-01 ≤ `fecha_alta` ≤ 2019-11. Las que no cumplen se reportan aparte, en especial las de 2020-04 y 2020-11.
- [x] Declarar la **población real**:
    - Son las cafeterías independientes que abrieron entre el levantamiento de 2014 y el de 2019 **y que seguían abiertas en 2019**.
    - Las que abrieron y cerraron antes de 2019 nunca se observan (truncamiento).
    - Por eso la etiqueta es la supervivencia de 2019 a 2024 de una cafetería de 0 a 5 años de edad. Sus consecuencias financieras se tratan en la §8.2.
- [x] Guardar `data/processed/cohorte_a_completa.parquet`. Solo lo leen `02` y `particion.sellar()`.

### 7.2 Definición operativa de cadena

Se aplica a la edición de t0 de cada uso (11/2020 para A, 2015 para B y 05/2025 para el despliegue):

- [x] **Marca:** un nombre normalizado con 5 o más unidades de la 722515 en la CDMX en esa edición, **sin contar** los nombres de `nombres_genericos.csv`.
    - Genéricos: "cafeteria", "cafeteria sin nombre", "jugos y licuados", "fuente de sodas", "neveria", "paleteria", "sin nombre", el nombre de la propia clase, etc.
- [x] **O razón social:** una persona moral con 5 o más unidades de la 722515 en la CDMX.
- [x] **O lista manual:** Starbucks, Cielito Querido, Punta del Cielo, The Italian Coffee Company, Finca Santa Veracruz, etc. Solo cuentan las marcas presentes en esa edición; la lista se completa al revisar las marcas detectadas.
- [x] Decidir los casos dudosos y anotar el motivo en `cadenas_revisadas.csv`. Por ejemplo, "La Michoacana": un mismo nombre usado por muchos dueños independientes, ¿es o no cadena?

### 7.3 Enlace y etiquetas

**Valores fijados antes de ver la auditoría:** s\* = 85, y el umbral de "posible reemplazo" es una similitud menor que 50.

- [x] **Paso 1, enlace por `id`.** Se busca el `id` de cada cafetería de 11/2020 en **todo** el DENUE 05/2025, en cualquier clase. Se calcula la distancia entre las dos coordenadas.
- [x] **Paso 2, similitud de nombre** en los pares enlazados.
    - Medida: `rapidfuzz.fuzz.token_set_ratio` sobre los nombres normalizados, y la coincidencia de razón social.
    - Se grafica su distribución.
- [x] **Paso 3, r\*.** Es el percentil 95 del desplazamiento entre los pares enlazados por `id` con similitud ≥ s\* o con la misma razón social. El valor preliminar es de unos 180 m.
- [x] **Paso 4, rescate.** Para los `id` que se perdieron, se buscan `id` nuevos del 05/2025 (que no existían en 11/2020) a r\* o menos.
    - Condición: similitud ≥ s\* o la misma razón social.
    - Si se cumple, sobrevivió con otra clave.
- [x] **Paso 5, posible reemplazo.** *(2026-12-10: en la mitad que decide sobrevivieron 4 de 8, empate → regla "cierre" (`y_enlace_rc`); en la mitad que mide acertó 1 de 9, es decir, la mayoría de los posibles reemplazos sí sobrevivió. No afecta a la etiqueta principal, `y_id`, que los cuenta como supervivencia porque conservan la clave; se reporta como hallazgo.)* Son los enlaces por `id` con similitud < 50 **y** distinta razón social, haya o no cambio de clase.
    - La regla para tratarlos (¿cierre o supervivencia?) se decide con la mitad de la auditoría (§7.4).
    - Los que no se auditan se etiquetan **con la regla**, no con la auditoría.
    - *Fijado el 2026-12-09, antes de ver respuestas* (`auditoria.regla_reemplazo`):
        - Los posibles reemplazos de la muestra son los casos en que `y_enlace_rs` e `y_enlace_rc` difieren: 18 de los 20 del estrato E2a.
        - Si en la mitad que decide, sin los no verificables, sobrevivió más de la mitad, la regla es "supervivencia" (`y_enlace_rs`); si sobrevivió menos, "cierre" (`y_enlace_rc`).
        - **En empate, "cierre"**: un enlace por `id` con otro nombre y otra razón social se lee por omisión como otro negocio, y la auditoría tiene que mostrar que la mayoría sobrevivió para cambiarlo.
        - La regla se aplica a **toda** la cohorte, auditados incluidos, para que la etiqueta se genere igual en todos los casos. La otra mitad solo mide su acierto.
- [x] **Tres etiquetas** en `cohorte_a_completa.parquet` (`y_enlace` en sus dos variantes, `_rs` y `_rc`, hasta decidir la regla):
    - **`y_id`**: el `id` está en 05/2025 a r\* o menos.
    - **`y_enlace`**: `y_id` más el rescate, con los posibles reemplazos tratados según la regla.
    - **`y_sitio`**: hay alguna unidad **fija** de la 722515 (cadenas incluidas) a 70 m o menos en 05/2025, sea o no la misma. 70 m es aproximadamente el p90 del desplazamiento.
        - Se usa un radio menor que r\* porque un círculo de 182 m en una zona densa casi siempre contiene otra cafetería; con ese radio, `y_sitio` mediría densidad.
        - Se reporta su tasa base por decil de densidad.
- [x] **Robustez.** Se calcula `y_enlace` contra 05/2025, contra 11/2024 y contra 11/2026, y se reporta en qué porcentaje coinciden.
    - Una cafetería que falta en 05/2025 pero aparece en 11/2026 indica ruido de cobertura; esos casos se cuentan.

### 7.4 Auditoría manual (200 casos, más 40 de doble revisión)

**Estratos.** Forman una partición: cada cafetería cae en uno y solo uno.

| Estrato | Definición | Casos |
|---|---|---|
| E1 | Enlazó por `id` con similitud ≥ s\* o con la misma razón social | 60 |
| E2 | Enlazó por `id` con similitud < s\* y distinta razón social. Se sobremuestrean los del Paso 5 (similitud < 50) | 40 |
| E3 | Rescatada en el Paso 4 | 20 |
| E4 | Sin enlace (cierre aparente) | 80 |

- Si un estrato tiene menos casos que los asignados, se toman todos y el sobrante pasa a E4.
- La muestra usa la `SEMILLA`.

**Procedimiento por caso.** Es manual, sin automatizar ni hacer scraping de Google, para respetar sus términos de uso:

1. `just auditoria-excel` arma **dos Excel**, uno por revisión, en `data/processed/` (no se suben): `auditoria_revision1.xlsx` (200 casos) y `auditoria_revision2.xlsx` (los 40 de doble revisión). Cada uno trae una pestaña de instrucciones, listas desplegables y enlaces para abrir cada punto en Google Maps y en Street View. Cada caso trae el nombre, el punto y la **dirección** que registró el INEGI en el DENUE 11/2020, y si está dentro de un mercado o plaza: el punto puede estar corrido, y la dirección ayuda a encontrar el local. La segunda revisión de un caso la hace **otra persona, sin ver el archivo de la primera**.
2. Abrir el punto en Street View y revisar alrededor (las coordenadas pueden estar corridas decenas de metros).
3. Con "Ver más fechas", tomar la imagen más cercana a 2019 y la más cercana a 2024–2025.
4. Buscar el nombre del negocio y anotar el caso en el Excel. **La hoja no muestra ni estrato ni etiquetas**: la auditoría es ciega.
5. `just auditoria-importar <archivos>` pasa las respuestas a `data/manual/auditoria_respuestas.csv` (se publica). Solo llena las vacías, nunca borra una respuesta ya capturada, y rechaza categorías que no sean de las listas. Se puede importar por partes.

**Columnas de respuesta** (`auditoria.COLUMNAS_RESPUESTA`). Se unen con las etiquetas de `data/manual/auditoria_enlace.csv` por `id_cifrado`:

| Columna | Contenido |
|---|---|
| `id_cifrado` | SHA-256 del `id` con la sal de `.env`, recortado a 16 caracteres. El archivo publicado no se enlaza con el DENUE mientras la sal sea privada (D20) |
| `revision` | 1 o 2 |
| `revisor` | Quién lo revisó |
| `fecha_revision` | Cuándo |
| `anio_imagen_inicial` | Año de la imagen cercana a 2019 |
| `anio_imagen_final` | Año de la imagen cercana a 2024–2025 |
| `estado_real` | `opera_mismo_negocio`, `cambio_nombre_mismo_negocio`, `cerro_local_vacio`, `otro_negocio_en_el_local`, `se_mudo` o `no_verificable` |
| `cafeteria_en_sitio_final` | `si`, `no` o `no_verificable` (sirve para validar `y_sitio`) |
| `confianza` | `alta`, `media` o `baja` |
| `nota` | Sin datos personales |

Las métricas se pueden recalcular **solo con los dos archivos publicados** (`auditoria_enlace.csv` y `auditoria_respuestas.csv`), sin el `id` original y sin la sal.

**Cálculo:**

- [x] **Concordancia.** 40 casos, repartidos en proporción a los estratos, los revisan dos personas por separado. *(2026-12-10; con la salvedad de abajo)*
    - Se calcula el **kappa de Cohen** sobre sobrevivió/cerró; las 6 categorías se reportan como dato secundario.
    - La meta es 0.7 o más. Los desacuerdos los resuelve una tercera persona.
    - *Precisión del 2026-12-09:* la revisión 2 la hace **una persona fuera del equipo**, porque los compañeros no pueden. No cambia el protocolo: lo que importa es que sea independiente. No ve la revisión 1, ni las etiquetas, ni el estrato; solo recibe la hoja de la revisión 2 con su pestaña de instrucciones. Falta definir quién es la tercera persona de los desacuerdos (`PENDIENTES.md`).
    - *Precisión del 2026-12-09:* hay desacuerdo cuando las dos revisiones no coinciden en sobrevivió/cerró. Que una diga `no_verificable` y la otra no también cuenta. La resolución va en `data/manual/auditoria_resoluciones.csv` (mismas columnas, `revision` = 3). Las métricas usan la revisión 1 o, si hubo desacuerdo, la resolución, y no se calculan mientras falte alguna (`auditoria.casos_resueltos`).
    - *Revisión 1 importada y congelada el 2026-12-10 (`just auditoria-importar`, 200 de 200 casos, commit con fecha).* La hicieron **tres integrantes del equipo**, no solo Alfredo. Salvedades declaradas: (1) `anio_imagen_inicial` y `anio_imagen_final` dicen 2020 y 2025 en los 200 casos, es decir, los años de las ediciones de referencia y no los de captura de Street View que pedía la hoja; esas columnas no entran a ninguna métrica, pero no sirven para fechar los desacuerdos; (2) ningún caso tiene nota; (3) 66 respuestas tienen fecha del 2026-12-10 porque dos compañeros actualizaron las suyas ese día; según Alfredo, ninguno vio la clave del algoritmo, que Alfredo recibió el 2026-12-09 en la tarde (`bitacora/uso_ia.md`). La revisión 2 sigue pendiente; el Gate 0 no se calcula hasta decidir qué hacer con ella.
    - *Revisión 2 importada y congelada el 2026-12-10 (40 de 40).* La hizo una persona distinta de los tres de la revisión 1, toda con fecha del 2026-12-09. Tiene las mismas salvedades: años de imagen 2020 y 2025 en los 40 casos y sin notas. Al importarla se corrigió un error del importador: reescribía los años de la revisión 1 como `2020.0` (`hoja_auditoria.leer_respuestas`); los bytes de la revisión 1 no cambiaron.
    - *Concordancia entre revisiones (2026-12-10).* En los 40 casos dobles, la revisión 2 es **idéntica** a la revisión 1 en todas las columnas: estado (las 6 categorías), cafetería en el sitio, **confianza** y años. Además, 14 de esas respuestas de la revisión 1 se actualizaron el 2026-12-10, mientras que la revisión 2 está fechada el 2026-12-09. El equipo afirma que las dos revisiones fueron independientes y honestas, y que puede haber un error en las fechas. **Cómo se trata:** (1) no hay desacuerdos, así que no hace falta tercera persona (#38) y las métricas del Gate 0 usan la revisión 1, como dice el protocolo: el resultado no depende de la revisión 2; (2) el kappa (1.0) se reporta junto con estos hechos y **no** se usa como evidencia de la confiabilidad entre revisores; la confiabilidad de la etiqueta se apoya en la robustez entre ediciones y en las cotas de los no verificables.
- [x] **Precision y recall** de "cerró" y de "sobrevivió", para cada etiqueta. *(2026-12-10, `gate0_auditoria.csv`)*
    - Cada estrato se pondera por su tamaño en la población.
    - Intervalos por **bootstrap estratificado** con 2,000 réplicas.
    - **No verificables:** se reportan cotas, contándolos todos como acierto y todos como error.
- [x] **Regla de "posible reemplazo".** Se decide con una mitad aleatoria de cada estrato y se mide con la otra mitad. *(2026-12-10, `gate0_regla_reemplazo.csv`)*
- [x] **Etiqueta principal: `y_id`** *(2026-12-10, `gate0_auditoria.csv`: F1 de cerró 0.949 contra 0.946 de `y_enlace` (variante `rc`) y 0.701 de `y_sitio`; gana `y_id`, que además es la más simple. Congelada en `preregistro.md` §3.)* Gana la de mayor F1 en la clase "cerró". Hay empate si |ΔF1| < 0.02, y en empate gana la más simple (`y_id`, luego `y_enlace`, luego `y_sitio`).

### 7.5 Decisión del Gate 0

- [x] Resolver P4 **antes** de calcular las métricas (D17).
- [x] Evaluar las tres condiciones: *(2026-12-10: se cumplen las tres, `gate0_decision.csv`)*
    1. Las **cuatro** cifras de la etiqueta principal (precision y recall de "cerró" y de "sobrevivió") son ≥ 0.90 en su estimación puntual, más el requisito del IC si así se decidió en P4. Es el criterio T4.
    2. Al menos 1,000 entrantes independientes.
    3. Una tasa de cierre entre 20% y 80%.
- [x] Decidir: *(2026-12-10: **seguir**, con `y_id`)*
    - **Seguir**, si se cumplen las tres.
    - **Plan B, `y_sitio`**, si falla la 1. Se valida con `cafeteria_en_sitio_final`.
    - **Cohorte completa con la antigüedad como variable**, si falla la 2.
    - **Ajustar la definición**, si falla la 3; por ejemplo, solo cafeterías por palabras clave.
- [x] **Primera comparación de t\* con la tasa base** (las cifras de la §8.2 contra la tasa de supervivencia de la etiqueta principal). *(2026-12-10: 0.528 contra 0.451)*
- [x] **Cohorte B, embudo preliminar [Nv2].** *(2026-12-10, `cohortes.embudo_cohorte_b`: 7,864 de la clase en 2015 → 6,576 fijas → 6,197 sin cadenas → **2,616 entrantes** (alta de 2010-08 a 2014-12, D27). Cierre `y_id`: 53.2% contra 11/2019 (r\* = 112.8 m) y 51.5% contra 11/2020 (r\* = 122.6 m).)*
    - Población: 722515 en 2015, fija, no cadena, `fecha_alta` posterior a JULIO 2010.
    - Etiqueta: por `id` y rescate en 11/2020, con r\* reestimado con los pares de 2015 → 2020 y la misma s\*.
    - Su etiqueta **no se audita**; se declara como limitación.
    - Se reportan su tamaño y su tasa de cierre.

### 7.6 Salidas y criterio de salida

**Salidas:**

- `cohorte_a_completa.parquet`, con su hash en el manifest.
- `auditoria_enlace.csv`.
- `reports/tablas/gate0_{embudo,enlace,auditoria,decision}.csv`.
- Las figuras del embudo, el desplazamiento y la similitud.

**Criterio de salida:**

- La decisión está escrita en el notebook y en el tablero.
- La etiqueta principal está **congelada**: no cambia después sin una entrada en la §19.
- Tag `gate-0` y entrada en la bitácora.

---

## 8. Fase 1: entendimiento del negocio (`01_negocio.ipynb`)

**Objetivo.** Dejar escritas la pregunta, el impacto esperado en pesos y los criterios de éxito antes de modelar.

**Entradas:** el CE 2019 (y el CE 2024 si se localizó), el INPC, la referencia de Cetes y la propuesta (§1).

**Responsable sugerido:** R3. **Esfuerzo:** unos 1.5 días-persona. Corre en paralelo con el Gate 0.

> **Avance al 2026-12-08** (en `main` desde el PR #4; notebook `01_negocio.ipynb`; elaboración propia con datos del CE 2019):
>
> - `finanzas.supuestos()` **reproduce desde el archivo del censo** las cifras de la §4.3: π = $182,103, I = $364,787, G = $690,312 y **t\* = 0.528** (pesos de 2018).
> - **Cliente:** 96.7% de la clase son unidades de 0 a 10 personas. La promedio tiene 2.73 personas (1.25 sin sueldo) y vende unos $74 mil al mes.
> - **Heterogeneidad por alcaldía** (`negocio_alcaldias.csv`): π va de 0.30 a 3.66 veces el de la CDMX e I de 0.29 a 2.63 veces, pero se mueven juntos (correlación de 0.90 entre sus logaritmos). t\* queda entre 0.38 y 0.65 en 9 de las 10 alcaldías con el estrato publicado. La sensibilidad de un supuesto a la vez exagera la incertidumbre de t\*; por eso N2 se mide con escenarios desfavorables de la tasa y el horizonte, y no con la malla (D18).
> - **Sensibilidad de t\*:** de 0.26 a 1.06 con I o π de 0.5× a 2×; de 0.45 a 0.60 con la tasa; de 0.53 a 0.70 con el horizonte. R, V5 y no imputar el trabajo del dueño solo lo bajan.
> - **Truncamiento:** no se calcula una versión ajustada, porque no sabemos la edad de cada cafetería en t0 (`fecha_alta` es la fecha de alta en el DENUE). El VE se declara **cota superior**; como orden de magnitud, con la supervivencia del primer año en los servicios (0.64, INEGI, boletín 087/15) el umbral sobre p subiría a 0.83.
> - **Efecto mínimo detectable de N1:** 16.2 puntos con un test de 669 (80% de poder, bilateral); la meta de 10 puntos se detectaría con poder de 0.41. Con D21 (N1 unilateral, T0 y CV anidada) mejora: 14.4 puntos en N1, y T0 detecta un modelo moderado (AUC 0.58) con poder de 0.97 (`01_negocio.ipynb` §7.1).
> - **Cordura:** I = $365 mil (pesos de 2018) cae en los rangos de dos sitios comerciales (de $120 mil a $600 mil; con mesas, de $300 mil a $450 mil), y algo debajo de otro (de $400 mil a $800 mil).
> - **Pesos de 2024** con el INPC del INEGI (deflactor 1.3504): π = $245,911, I = $492,608, G = $932,196. t\*, los criterios y el poder no cambian.
> - **Cerrada el 2026-12-09** (PR #8, `fase-1-cierre`, fusionado a las 00:04; tag `fase-1`; entrada "Fase 1: entendimiento del negocio" en la bitácora).

### 8.1 Cliente, decisión, pregunta e impacto

- [x] Describir al cliente con datos (D1): tamaño, personal, ingresos y activos según el CE. Se arma una persona ilustrativa para la exposición, presentada como tal.
- [x] Describir la decisión y sus alternativas: elegir entre varios locales y, para un local, abrir o no.
- [x] Escribir la pregunta (§2).
- [x] **Cota del impacto en el mercado:** aperturas por año en la CDMX × ΔVE por inversionista. Las aperturas por año salen de los entrantes de A dividido entre 5 años.

### 8.2 Modelo financiero (lo calcula `finanzas.py`)

**Estado de resultados de la decisión.** Se abre si p ≥ t:

| | Sobrevive (y = 1) | Cierra (y = 0) |
|---|---|---|
| **Abrir** | TP: G + V5 − I | FP: R − I |
| **No abrir** | FN: 0. El costo de oportunidad (G + V5 − I) se reporta aparte, sin sumarlo | TN: 0. La pérdida evitada (I − R) se reporta aparte |

No se suma el falso negativo como pérdida, para no contarlo dos veces; es la errata de las notas del curso.

**Fórmulas:**

- VE(x) = p(x)·(G + V5 − R) − (I − R)
- t\* = (I − R) / (G + V5 − R)
- ΔVE_k = (p̄_top k − p̄)·(G + V5 − R), donde p̄ es la supervivencia promedio (elegir al azar).
- VE_top k = p̄_top k·(G + V5 − R) − (I − R), y VE_azar = p̄·(G + V5 − R) − (I − R).
- **Valor de la política con la opción de no abrir:** max(VE_top k, 0) − max(VE_azar, 0).

**Supuestos:**

- [x] **π, la utilidad económica anual** por unidad del estrato 0–10:
    - π = M000A − K000A − J000A − H020A × (J000A / H010A), todo por unidad y **del mismo estrato**.
    - H020A son los propietarios y familiares sin remuneración. El personal no dependiente (I000A) **no** se imputa, porque su costo ya está en K000A.
    - **Por qué se imputa el trabajo no pagado:** sin ese ajuste, la "utilidad" incluye el sueldo que el dueño dejaría de ganar en otro trabajo, y el negocio parecería mejor de lo que es.
    - Preliminar: π ≈ $182,103 en pesos de 2018.
- [x] **Deflactar** a pesos de 2024 con el INPC (promedio anual). El año de referencia es 2018 para el CE 2019 y 2023 para el CE 2024. *Hecho el 2026-12-08:* serie 910392 de la API del INEGI (`just inpc`, `data/manual/inpc_mensual.csv`), comprobada contra los boletines de diciembre de 2018 y de 2024. Deflactor = 135.385 / 100.255 = **1.3504**. En pesos de 2024: π = $245,911, I = $492,608 y G = $932,196.
- [x] **I, la inversión inicial:** activos fijos por unidad (Q000A) más un capital de trabajo de 2 meses de K000A.
    - Rango: de 0.5 a 2 veces la base.
    - Limitación: el acervo del censo es de negocios en marcha (ya depreciado), no de una inversión nueva.
- [x] **G = π × FA(r, n)**, con FA(r, n) = (1 − (1 + r)^−n) / r. Base: r = 10% real (D4) y n = 5, así que FA = 3.7908.
- [x] **R**, lo que recupera quien cierra: base 0, rango de 0 a 30% de I.
- [x] **V5**, el valor residual de quien sobrevive: base 0, rango de 0 a Q000A − 5·Q000B (≈ $156 mil en pesos de 2018). Con la base en 0 es conservador.
- [x] **Horizonte en la sensibilidad:** para n = 3 o 7 se usa p_n = p^(n/5), que supone un riesgo de cierre constante (el mismo supuesto de la §12.6), y G_n = π·FA(r, n).
- [x] **Truncamiento.** p excluye la mortalidad de los primeros meses de vida, así que el VE está sesgado a favor de abrir.
    - Si el simulador de esperanza de vida del INEGI da la supervivencia por edad para servicios en la CDMX, se calcula una versión ajustada.
    - Si no, se declara que el VE es **una cota superior**.
    - **Hecho:** se declara cota superior. El simulador sí da tablas por sector y entidad, pero no sabemos la edad de cada cafetería en t0.
- [x] **Resultado preliminar: t\* = 0.528, arriba de la tasa base provisional de 0.476** (Gate 0, §7). Se anota como hallazgo de negocio: abrir al azar tiene VE negativo, y el valor del modelo es encontrar los puntos con p ≥ t\*.
- [x] Tabla `reports/tablas/supuestos_financieros.csv`: concepto, valor base, rango, fuente y fórmula.
- [x] Una comparación de cordura contra referencias públicas de lo que cuesta abrir una cafetería, si existen. Se presentan como referencia y no como dato.

### 8.3 Criterios de éxito (van al preregistro)

Todos se miden en test, con intervalos al 95% por bootstrap de bloques (unilaterales en T0 y N1, D21; los que deciden un criterio son intervalos t, por la calibración del preregistro §1), y en los puntos de operación **fijados de antemano**: el umbral t\* del escenario base y el top 10%. El máximo de la curva de beneficio en test es solo descriptivo.

| # | Criterio mínimo | Meta |
|---|---|---|
| T0 | **El modelo ordena mejor que el azar:** AUC > 0.5 con un IC unilateral al 95% que excluye 0.5, con todo el test (D21) | — |
| N1 | ΔVE_10 > 0 con un IC **unilateral** al 95% que excluye el 0, en el escenario base (D21). Siempre se reporta ΔVE_10 en pesos con su IC | Cierre del top 10% ≤ 0.8 × el cierre del test (20% menos en términos relativos) |
| N2 | VE_top 10 > 0 con la tasa desfavorable (r = 15% real): p̄_top 10 > 0.598 (D18) | VE_top 10 > 0 también con el horizonte corto (n = 3 años): p̄_top 10 > 0.697 |
| N3 | VE_top 10 del modelo > VE_top 10 de B1, de B2a y de B2b (estimación puntual) | IC de la diferencia con B1 que excluye el 0 |
| T1 | Log-loss del modelo < log-loss de B0 | IC de la diferencia que excluye el 0 |
| T2 | AUC del modelo mayor que el de B1, el de B2a **y** el de B2b, cada diferencia con un IC pareado por bloques que excluye el 0 | — |
| T3 | ECE ≤ 0.05 en estimación puntual, con su IC reportado | ECE ≤ 0.03 |
| T4 | Las cuatro cifras de precision y recall de la etiqueta ≥ 0.90 (Gate 0) | ≥ 0.95 |

- **ECE:** 10 bins de igual ancho; ECE = Σ_b (n_b / N)·|ȳ_b − p̄_b|.
- [x] **Efecto mínimo detectable.** Habrá unas 669 cafeterías de test, así que el top 10% tendrá unas 67.
    - Con 80% de poder, N1 unilateral solo detecta una mejora de unos **14 puntos** (16 con la prueba bilateral anterior). La meta de N1 es de unos 10 puntos.
    - El bootstrap por bloques ensancha todavía más los intervalos.
    - Está en el preregistro, §2, con la simulación de poder por AUC.
- [x] **D21 (P6):** T0 (el modelo ordena mejor que el azar, con todo el test), N1 unilateral y CV espacial anidada como segunda fuente de evidencia (§11.1). Con un modelo moderado (AUC 0.58), T0 tiene poder de 0.97 en el test, contra 0.58 de N1 bilateral (`01_negocio.ipynb` §7.1).
- [x] **Cómo se lee el resultado**, fijado de antemano (`preregistro.md` §1):

    | T0 en test | N1 en test | N1 en la CV anidada | Lectura |
    |---|---|---|---|
    | Excluye 0.5 | Excluye 0 | — | **Concluyente:** el modelo ordena y el top 10% gana más que el azar |
    | Excluye 0.5 | No excluye 0 | Excluye 0 | **El modelo ordena; la ganancia del top 10% es sugerente:** positiva en la CV anidada, sin confirmar en el test |
    | Excluye 0.5 | No excluye 0 | No excluye 0 | El modelo ordena, pero su ganancia en el top 10% no se pudo medir |
    | No excluye 0.5 | — | — | **No concluyente:** no hay evidencia de que el modelo ordene mejor que el azar |

    Siempre se reportan también el top 20% y ΔVE_10 en pesos con su IC.
- [x] Escribir todo en `preregistro.md`, con un commit fechado.

### 8.4 Salidas y criterio de salida

**Salidas:** `01_negocio.ipynb` ejecutado, la tabla de supuestos y las secciones de criterios y de efecto mínimo detectable de `preregistro.md`.

**Criterio de salida:** los supuestos tienen fuente o rango, los criterios tienen fórmula, y la entrada está en la bitácora.

---

## 9. Fase 2: entendimiento de los datos (`00_datos.ipynb` y `03_eda_calidad.ipynb`)

**Objetivo.** Conocer los datos, su calidad y las primeras respuestas a las hipótesis **sin tocar el test**.

**Entradas:** `cohorte_a_completa.parquet` (G0), `interim/*.parquet`, `manifest.csv` y el contorno y las alcaldías (Marco Geoestadístico).

**Responsable sugerido:** R1, con R2 en las variables. **Esfuerzo:** unos 2.5 días-persona.

### 9.1 Sellar el test (primera tarea de la fase)

> **Sellado el 2026-12-09 con `just sellar` (D22), antes de terminar la auditoría.** Detalle en `preregistro.md` §5 y §6 y en `reports/tablas/particion_resumen.json`.
> - Test: **690 cafeterías (20.6%)** en los bloques 12, 18, 19, 23, 27, 30, 39, 48, 54, 55, 56, 58. Semillas probadas: 2026, 2027, 2028; cumplió la 2028.
> - Banda de **1,000 m**: quita 394 cafeterías (14.8% del resto). Entrenamiento: **2,261**.
> - Verificado por fuerza bruta con los datos reales: ninguna cafetería de entrenamiento queda a menos de 1 km de una de test (mínimo: 1,001 m), y volver a sellar da el mismo test.

- [x] **Bloques.** `crear_bloques()` ajusta un K-Means con **K = 60** sobre las coordenadas de toda la cohorte A, en EPSG:6372 y con la `SEMILLA`.
    - Los centroides se guardan en `data/manual/bloques.csv`, que sí se sube, para que el test sea el mismo en cualquier máquina.
    - Cada cafetería se asigna al centroide más cercano.
- [x] **Bloques de test.** Se eligen 12 de los 60 al azar con la `SEMILLA`.
    - **Regla fijada de antemano:** el test debe tener entre 15% y 25% de las cafeterías, y una tasa de cierre a ±5 puntos de la global; por D22, con las cuatro etiquetas candidatas a la vez.
    - Si no se cumple, se usa la semilla siguiente y se anotan todas las semillas probadas (`data/manual/bloques_semillas.csv`).
- [x] **Banda externa.** Se quitan del entrenamiento las cafeterías a menos de 1 km de cualquier cafetería de test.
    - Si eso quita más de 25% del entrenamiento, la banda baja a 500 m (el radio de la población diurna y del Censo), y se anota.
    - Se reporta el tamaño final del entrenamiento.
- [x] **`particion.sellar()`** escribe `cohorte_a_train.parquet` (sin la banda) y `test_sellado.parquet`. Los bloques de test quedan en `bloques.csv` y en `preregistro.md`. Commit.
- [x] Desde aquí, todo el trabajo usa `cargar_train()`.

### 9.2 Fuentes (requisito de la F2)

- [x] `00_datos.ipynb`: una tabla por fuente con origen, cómo se obtuvo, fecha, edición, tamaño, filas, licencia y checksum. Se genera desde `manifest.csv`.

### 9.3 Calidad de los datos

- [x] Reporte por edición (`03_eda_calidad` §1 a §5, `reports/tablas/calidad_*.csv`):
    - duplicados por `id` y por la combinación nombre + coordenadas;
    - coordenadas faltantes o fuera de la CDMX;
    - porcentaje de vacíos por columna;
    - semifijos;
    - estrato de personal;
    - versión del SCIAN;
    - cambios de esquema.
- [x] Explicar la **censura de `fecha_alta`**: "2010-07" quiere decir "ya existía en 2010", no que abrió ese mes.
- [x] Resumen de la calidad del enlace, que viene del Gate 0. *La precisión, cuando termine la auditoría.*
- [x] Decisiones de limpieza con su justificación: qué se excluye y qué se imputa. La imputación ocurre dentro del `Pipeline` (Fase 3).

> **Hallazgos de calidad (2026-12-09, `03_eda_calidad`):**
> - En 11/2020, **550 establecimientos tienen una misma coordenada en el océano Pacífico** (10.26° N, 124.45° O), un error del INEGI que reaparece en 11/2024. No afecta la cohorte: el embudo del Gate 0 ya quitó las 14 cafeterías de afuera, y las que siguen en 05/2025 tienen todas coordenadas dentro de la ciudad. Se quitan del universo de las variables.
> - **Una de cada cuatro cafeterías del entrenamiento comparte el punto exacto con 3 o más negocios**; 58% de esas están en un mercado o plaza.
> - Los ~21 mil "duplicados" por nombre y coordenadas de 11/2020 son, en 90% de los grupos, negocios distintos (otro número de local, casi siempre en mercados); 595 grupos con la misma dirección completa podrían ser duplicados reales y se declaran como limitación.
> - **SCIAN:** los diccionarios de 11/2019 a 11/2026 dicen SCIAN 2018, pero **05/2025 ya usa códigos del SCIAN 2023 en algunos sectores** (931410 → 931411 y 931412; 511 → 513; 515 → 516). Las nueve clases de 7225 no cambian. Las variables del mapa de despliegue necesitan una equivalencia de códigos (`PENDIENTES.md` #9).
> - `fecha_alta` se amontona en 2010, 2014 y 2019, los años de los levantamientos censales: mide cuándo el INEGI registró el negocio, no cuándo abrió.
> - *(Hallazgo de la Fase 3, `04_variables` §9.1)* **En 11/2019 la 722515 tenía cientos de clubes de nutrición** (Herbalife y similares): en 2020 el INEGI pasó 588 cafeterías de 11/2019 a la 722519, y 481 de ellas son clubes de nutrición. Por eso la competencia y las cadenas usan la clasificación de 11/2020. En la Fase 6 hay que revisar si quedan clubes en la 722515 de 05/2025 (`PENDIENTES.md`).

### 9.4 Variables del DENUE, primera versión (para el EDA)

- [x] `construir_variables()` en su primera versión, solo con las familias que salen del DENUE (2026-12-09, `04_variables`; 2,261 cafeterías × 45 variables):
    - competencia;
    - cadenas;
    - demanda;
    - población diurna;
    - historia de la zona.

    Se calcula para `cohorte_a_train` con las definiciones de la §10.2. La Fase 3 agrega el Censo y la movilidad.

### 9.5 EDA guiado por hipótesis (solo entrenamiento)

Cada hipótesis se registra en `bitacora/hipotesis.md` con su resultado, **incluidas las que fallen**.

| Hipótesis | Qué calculamos | Figura | Cómo juzgamos |
|---|---|---|---|
| H1: cadena cercana ↔ supervivencia | Tasa de cierre con y sin cadena a 250 m o menos, y por rangos de distancia a la cadena más cercana | Barras con intervalo de Wilson | Diferencia con un IC que excluye el 0. Es asociación, no causa (la causa se busca en la Fase 7) |
| H2: las zonas de oficinas cerraron más en 2019–2024 | Cierre por quintil de `oficinas_pd_500` en A. La comparación contra B [Nv2] se completa cuando exista B (§10.7) | Líneas por quintil y cohorte | Pendiente de A contra la de B |
| H3: profesionalización | Cierre según si tiene teléfono, correo o web | Barras con intervalo | Diferencia con un IC que excluye el 0 |
| H4: la historia predice | Cierre de A contra `cierre_hist_500` | Puntos por deciles | Pendiente positiva |
| H5: el paper no supera la regla simple | Se evalúa en la F4 (CV) y en la F5 (test); aquí solo se enuncia | — | — |
| H6: paradoja de Simpson | Cierre contra la densidad de competencia, global y dentro de cada cuartil de `pob_diurna_500`. La versión con zonas K-Means es exploratoria (F5) | Panel por estratos | ¿Cambia el signo? |

- [x] **Figuras clave** (solo entrenamiento) *(2026-12-10, `03` §7.6: `eda_mapa_cierre.png` con 46 hexágonos de 10 o más casos, `eda_alcaldias.png`, `eda_supervivencia_cohortes.csv`; el histograma de r\* está en el `02` y el embudo en `gate0_embudo.csv`)*:
    - mapa de cierres por hexágono H3 de resolución 7 u 8, mostrando solo hexágonos con al menos 10 casos;
    - cierre por alcaldía con intervalos;
    - supervivencia por cohorte (A, y B [Nv2]);
    - histograma de desplazamientos (r\*);
    - mapa de calor de correlaciones *(hecho el 2026-12-09: `reports/figuras/variables_correlaciones.png`, `04_variables` §10; no usa la etiqueta)*;
    - embudo de la cohorte.
- [x] Estadística descriptiva de las variables por clase. *(2026-12-10, `03` §7.7, `eda_por_clase.csv`: la mayor diferencia estandarizada es de 0.18, `dist_mb`.)*
- [x] **EDA de H1 a H4 y H6** *(2026-12-10, `03` §7.1 a §7.5, con `eda.py`: barras con Wilson y diferencias con IC por bootstrap de bloques. Ninguna diferencia excluye el 0: H3 y H6 no se sostienen; H1, H2 y H4 siguen en prueba, con el modelo, el backtest y la Fase 7; ver `bitacora/hipotesis.md`)*.

### 9.6 Diccionario de datos

- [x] *(Primera versión, 2026-12-09: las variables del DENUE.)* `reports/tablas/diccionario.csv`: variable, descripción, tipo, unidad, fuente, edición, cómo se calcula y si es válida en t0. Se completa en la Fase 3 y va como anexo del reporte.

### 9.7 Salidas y criterio de salida

**Salidas:**

- `bloques.csv`, `cohorte_a_train.parquet` y `test_sellado.parquet`.
- `00` y `03` ejecutados.
- Las figuras, el diccionario (primera versión) y H1–H4 y H6 registradas.

**Criterio de salida:**

- El test está sellado y registrado en un commit.
- `test_particion.py` pasa.
- La entrada está en la bitácora.

---

## 10. Fase 3: preparación de los datos (`04_variables.ipynb`)

**Objetivo.** Completar la matriz de variables X con la regla de t0, sin fugas, y con el **mismo código** para A, B y la malla.

**Entradas:**

- `cohorte_a_train.parquet` y `test_sellado.parquet` (este último solo lo lee `sellar_variables()`, que arma su X con `matriz.construir` y la escribe en `X_a_test` sin mostrarla).
- `interim/*.parquet`, los Censos 2020 y 2010, el Marco Geoestadístico.
- Las tablas manuales: `estaciones_sin_anio.csv`, `cierres_temporales.csv`, `nombres_genericos.csv` y `cadenas_revisadas.csv`.

**Responsable sugerido:** R1 (Censo y movilidad) y R2 (competencia, demanda, selección, pipeline y malla). **Esfuerzo:** unos 2.5 días-persona, más 1 de Nv2.

### 10.1 Limpieza

- [x] Se excluyen las coordenadas fuera de la CDMX y los duplicados exactos; se reporta cuántos. *Fuera de la CDMX: `03_eda_calidad` §3, y los universos de las variables (`variables.preparar_universo`). Duplicados exactos: el `id` no se repite en 11/2020 (`04_variables` §11).*
- [x] Los conteos se transforman con `log1p` solo para los modelos lineales, dentro del `Pipeline` (`pipeline.py`).
- [x] Valores atípicos: se reportan (`reports/tablas/atipicos.csv`, `04_variables` §11). No se recortan para los árboles; para la logística se winsorizan en p1–p99, dentro del `Pipeline`.
- [x] Faltantes: `SimpleImputer` (mediana) dentro del `Pipeline`, con indicador de faltante.

> **Precisiones del 2026-12-09 (`pipeline.py`):**
>
> - El indicador de faltante va en su propia rama (`MissingIndicator`), no con `add_indicator=True`: así el winsorizador, el logaritmo y el escalador no lo tocan. Es el mismo resultado, sin transformar el 0/1.
> - Las binarias se imputan con la moda y no se winsorizan: con menos de 1% de unos, el p99 sería 0 y el recorte las borraría.
> - El tipo de cada variable sale de su unidad en el diccionario de datos, así que no hay una segunda lista que mantener.

### 10.2 Catálogo de variables (definición exacta)

**Reglas generales:**

- Distancias haversine con `BallTree(metric="haversine")`.
- Anillos de 0–250, 250–500 y 500–1000 m.
- Todo se mide en la edición de t0 (§1.4.1), y la propia cafetería **no** se cuenta.
- **Nada posterior a la fecha t0** *(precisión del 2026-12-09)*: la edición 11/2020 incluye 6,816 negocios que entraron al directorio en 2020, después de la fecha t0 de A (2019-12-31). Se quitan del universo **antes** de marcar las cadenas (`variables.hasta_t0`). Así, la X de un punto no cambia si aparecen establecimientos posteriores a t0 (`test_variables.py`).
- Los conteos de cafeterías usan solo unidades **fijas**; los semifijos van en su propia variable.

| Familia | Variable | Definición | Fuente (A / B / despliegue) |
|---|---|---|---|
| Competencia | `comp_indep_a1`, `a2`, `a3` | Cafeterías independientes fijas (722515, no cadena) por anillo | DENUE 11/2020 / 2015 / 05/2025 |
| | `dist_indep` | Metros a la independiente fija más cercana | Igual |
| | `semifijos_500` | Unidades semifijas de la 722515 a 500 m o menos | Igual |
| Cadenas | `cadenas_a1`, `a2`, `a3`, `dist_cadena`, `cadena_250` | Por anillo; distancia a la más cercana; 1 si hay una a 250 m o menos | Igual |
| Demanda | `oficinas_a*` | SCIAN 51, 52, 53, 54, 55, 56 y 931 | Igual |
| | `oficinas_pd_500` | Población diurna de oficinas: suma de `per_ocu_medio` de esas clases a 500 m o menos (se usa en H2) | Igual |
| | `educ_a*`, `univ_a*` | 611 sin 6113; y 6113 | Igual |
| | `salud_a*` | 621 y 622 | Igual |
| | `gimnasios_a*` | 71394x | Igual |
| | `comercio_a*` | 46 | Igual |
| | `restaurantes_a*` | 7225 sin 722515, más 7224 | Igual |
| | `hoteles_a*` | 7211 | Igual |
| | `pob_diurna_500` | Suma de `per_ocu_medio` de **todos** los establecimientos a 500 m o menos | Igual |
| Residente | `pob_500` | Población dentro del círculo de 500 m. Como el área es fija, también es la densidad, así que no hay variable de densidad aparte | Censo 2020 / 2010 / 2020 |
| | `p18a24_500`, `escolaridad_500`, `internet_500`, `auto_500` | Porcentaje de 18 a 24 años, escolaridad promedio (`GRAPROES`), y porcentaje de viviendas con internet y con auto, ponderados según la regla de abajo | Igual |
| Movilidad | `dist_metro`, `dist_mb`, `n_est_800` | Distancia a la estación de Metro o de Metrobús **abierta en la fecha t0**; número de estaciones a 800 m o menos | `AÑO` de SEMOVI, `estaciones_sin_anio.csv` y, en el despliegue, `cierres_temporales.csv` |
| | `afluencia_metro` [Nv2] | Afluencia diaria promedio, en el año de t0, de la estación de Metro abierta más cercana: entradas por torniquete de todas sus líneas en el año entre los días del año; 0 en todo el año = faltante (D25) | 2019 (STC) / 2014 (STC) / 2024 (portal de la CDMX) |
| Historia | `delta_estab_500` | Cambio **anualizado**: [log(n_t0 + 1) − log(n_anterior + 1)] / años transcurridos, con n = establecimientos a 500 m o menos y la edición censal anterior | 2015→11/2020 / 2010→2015 / 11/2020→05/2025 |
| | `cierre_hist_500` | Cierre por `y_id` de las cafeterías independientes fijas de la edición anterior a 500 m o menos. **No existe para B**, porque 2010 no tiene `id` | 2015→11/2020 / — / 11/2020→05/2025 |
| Del establecimiento | `estrato`, `tiene_tel`, `tiene_correo`, `tiene_web`, `subtipo`, `multi_unidad` | Estrato ordinal; indicadores 0/1; subtipo por nombre (café, nevería, jugos, fuente de sodas, otro); 1 si su razón social tiene 2 o más unidades | DENUE t0. En el despliegue se fija el **perfil típico** |
| Geografía | `alcaldia_*` | One-hot de las 16 alcaldías (D12) | Marco Geoestadístico |

**Perfil típico del despliegue:**

- `subtipo = "café"`, porque el mapa es para quien abre una cafetería.
- La moda de los entrantes de entrenamiento para las variables 0/1.
- La mediana para el estrato.

**Reglas del Censo:**

> **Hecho el 2026-12-09** (`censo.py`, `04_variables` §5): 2,433 AGEB urbanas; 2 sin polígono en la capa 09a (7,108 personas, 0.08%) quedan fuera. 116 círculos del entrenamiento están cubiertos en menos de 90% (junto al Estado de México o en zonas no urbanas) y 2 no tocan ninguna AGEB.
>
> **Movilidad** (`movilidad.py`, `04_variables` §6): abierta en t0 si su `AÑO` del archivo de SEMOVI es ≤ 2019. Las 20 estaciones de Metrobús sin `AÑO` se resolvieron en `data/manual/estaciones_sin_anio.csv`, con fuente: 13 filas abiertas desde 2012 o 2013 (renombradas, San Lázaro, aeropuerto, Archivo General y La Merced, esta última por inferencia), 4 de la ruta sur de 2022 y 2 sin verificar, que no se cuentan y no cambian ninguna distancia. Las 195 estaciones de Metro abrieron en 2012 o antes. `n_est_800` cuenta cada transbordo una vez.

- [x] **Filas.** Se usan solo las filas de AGEB (en el archivo de 2020, las de manzana "000"). Los totales de municipio y de localidad se descartan. Los valores suprimidos (`*`, `N/D`) se tratan como faltantes.
- [x] **Conteos** (como `POBTOT`). Se interpolan por área: cada AGEB aporta su conteo × (el área de la AGEB dentro del círculo / el área de la AGEB). Se calcula con geopandas en EPSG:6372.
- [x] **Porcentajes y promedios.** Se ponderan por su denominador, repartido de la misma forma:
    - `internet_500` = Σ(VPH_INTER repartido) / Σ(TVIVPARHAB repartido); `auto_500`, igual con VPH_AUTOM.
    - `escolaridad_500` = Σ(GRAPROES × población de 15 años o más repartida) / Σ(población de 15 años o más repartida).
- [x] **Cohorte B [Nv2].** Usa los polígonos del Marco Geoestadístico 2010. *(Cambio aprobado, D27: el Marco 2010 ya no se descarga; se usan los polígonos del Marco 2020 con la misma clave, que cubren 2,430 de 2,432 AGEB y el 100% de la población; `censo.ageb_con_datos(2010)`.)*

### 10.3 Tabla de auditoría de fugas

- [x] `reports/tablas/auditoria_fugas.csv`: variable, fecha de medición, ¿≤ t0? (sí/no), ¿disponible hoy para un inversionista?, y la prueba automática que lo garantiza (2026-12-09, `fugas.py`, `04_variables` §9).
- [x] Otra persona del equipo la revisa. *(2026-12-10: Jorge D. Lafarga revisó la tabla, sin dudas, después de abrir el test; no la cotejó contra el código, D26.)*

> **Hecho el 2026-12-09.** Además de lo pedido, la tabla trae una comprobación con datos por familia y una alarma:
>
> - **Bajas posteriores a t0.** La edición 11/2019 se publicó antes de t0. 11,097 negocios que estaban en ella ya no están en 11/2020: su salida es información posterior a t0. Devolverlos al universo deja todas las variables con una correlación de rangos ≥ 0.976 y cambia el AUC de cada una, con cualquiera de las cuatro etiquetas, en 0.005 como mucho. La fuga es despreciable y se conserva el diseño.
> - **Por qué no se usa 11/2019 directamente:** su 722515 trae clubes de nutrición que el INEGI corrigió en 2020 (§9.3): 378 de sus 720 "cafeterías de cadena" son clubes. Con ella, las variables de cadenas quedan con una correlación de rangos de 0.31 a 0.55 contra las de 11/2020, por un error de clase y no por información del futuro.
> - **Registro propio** (estrato, teléfono, correo, web, subtipo): contra el de 11/2019 cambian a lo más 5 de 2,255 cafeterías por variable.
> - **Estaciones dudosas** (sin La Merced y con las 2 sin fuente): ΔAUC ≤ 0.001.
> - **Alarma:** ninguna variable sola tiene un AUC ≥ 0.85 o ≤ 0.15 con ninguna etiqueta (el umbral del aviso de fuga de la §11). Las más fuertes están entre 0.265 y 0.679, con `y_sitio` y en las variables de densidad, como ya se sabía (D17).
> - **Censo 2020:** excepción declarada de la §1.4.1 (se levantó unos tres meses después de t0).
> - **No es fuga de X, pero se anota:** 136 cafeterías del entrenamiento (6.0%) tenían otra clase en 11/2019 (722519, 722330, 722514, …). La cohorte usa la clasificación de 11/2020 (§7.1); es una limitación de la población.

### 10.4 Selección de variables (requisito de la F3)

- [x] Quitar los pares con |r| > 0.9 y quedarse con la más interpretable. Se reporta cuáles salieron (2026-12-09, `seleccion.py`, `04_variables` §10, `reports/tablas/seleccion_correlacion.csv`).

    > **Precisión del 2026-12-09.** La regla se fijó en `seleccion.py` antes de aplicarla:
    >
    > - **r de Spearman.** No cambia con log(1 + x), así que vale igual para M1 y para los árboles, y no lo dominan los atípicos. Con el Pearson sin transformar, la competencia, el comercio y los restaurantes a 250 m pasan de 0.9, y sin las cafeterías que comparten el punto con 3 o más negocios bajan a 0.47–0.72: es un efecto de los mercados, no una redundancia.
    > - **"La más interpretable"** quiere decir la que usa una hipótesis o un baseline (`seleccion.PROTEGIDAS`); si las dos o ninguna, la que va primero en el diccionario. Las parejas se resuelven de la más correlacionada a la menos.
    > - **Resultado:** salen `cadenas_a1` (0.996 con `cadena_250`, que usa H1), `internet_500` (0.966 con `escolaridad_500`, que usa B2a) y `auto_500` (0.903 con `escolaridad_500`, en el límite). Entran 50 variables. La X guardada conserva las 53, para los baselines y el EDA.
- [x] **Ruta L1** con `LogisticRegressionCV` (`solver="saga"`, `scoring="neg_log_loss"`, `Cs=20`), validada con los folds de `GroupKFoldConBanda` (§11.1). Figura de coeficientes contra la penalización.
    - Se usa la API de la versión fijada en `uv.lock`. En scikit-learn ≥ 1.8, `penalty` está en desuso: se usa `l1_ratios=(1,)` para L1 y `(0, 1)` para que elija entre L1 y L2. En versiones anteriores, `penalty="elasticnet"` con los mismos `l1_ratios`.
- [x] Importancia por permutación en los folds de validación de un RF preliminar (**nunca** en test).

    > **Código listo el 2026-12-09** (`seleccion.ruta_l1`, `seleccion.permutacion_rf`, `seleccion.tabla_final`), probado con etiquetas de juguete. Corre en cuanto se congele la etiqueta. **Regla de la tabla final, fijada antes de correrla y aprobada como D23** (`preregistro.md` §7): una variable sale solo si la L1 la deja en cero **y** su permutación media es ≤ 0; las protegidas se quedan siempre. El RF preliminar usa el centro de la rejilla de M3 (`max_features="sqrt"`, `min_samples_leaf=10`, 500 árboles).
- [x] Tabla final: variable, entra o no, por qué, y su verificación de fuga. *(2026-12-10, `04_variables` §14: C = 0.0886; entran 37 de 54.)*
- [x] Congelar la lista de variables en `preregistro.md`. *(2026-12-10, preregistro §7, con el SHA-256 de `seleccion_variables.csv`.)*

    > **Listo para correr (2026-12-09):** los pasos 2 y 3 están en `04_variables` §14 y corren en cuanto `etiqueta.congelada()` devuelva la etiqueta. Escriben `reports/tablas/seleccion_variables.csv` y la figura `seleccion_ruta_l1.png`. `just congelar variables` (`preregistro.escribir_variables`) escribe en el preregistro §7 la lista y el SHA-256 de esa tabla. El notebook `05` solo entrena con esa lista (`preregistro.variables_congeladas()`), y falla si alguien cambia la tabla después de congelarla. Si el 04 se vuelve a correr con la lista congelada, comprueba que la tabla salga idéntica en lugar de reescribirla.

### 10.5 Pipeline

- [x] Un `ColumnTransformer` con una rama numérica (imputador, más winsorizador, `log1p` y escalador solo para M1) y una rama categórica (one-hot), dentro de `Pipeline` (2026-12-09, `pipeline.preprocesador(variables, modelo)`; 72 columnas sin vacíos con las 50 variables; `test_pipeline.py` comprueba que se ajusta dentro de cada fold de `GroupKFoldConBanda`).
- [x] La matriz X de A (entrenamiento y test), B y la malla sale de `matriz.construir(puntos, ctx)`; `test_variables.py` y `test_fugas.py` pasan. *A (entrenamiento y test): hecho el 2026-12-09; la malla, el 2026-12-09 (`malla.construir` llama a `matriz.construir`); B, el 2026-12-10 (`04b`, con `matriz.contexto_b`).*
- [x] `sellar_variables()` escribe `X_a_test.parquet` sin mostrarlo (`just sellar-variables`, 2026-12-09; 690 filas; SHA-256 en `reports/tablas/x_test_resumen.json`).

### 10.6 Malla H3 para el despliegue

- [x] `malla_h3()`: celdas de resolución 9 que **tocan AGEB urbanas** o están a 1 km o menos de algún establecimiento del DENUE 05/2025. Así se dejan fuera el suelo de conservación y las zonas vacías. Se reporta cuántas son. *(2026-12-09, `malla.celdas`: de 12,326 celdas con centro en la CDMX entran 8,828; 7,089 tocan una AGEB urbana y 1,739 entran solo por un negocio a 1 km o menos. Las que quedan fuera están sobre todo en Milpa Alta y Tlalpan.)*
- [x] Variables de cada centroide con t0 = 05/2025, el Censo 2020, las estaciones abiertas a 2025-05-31 y el perfil típico. *(`matriz.contexto_despliegue()` y `malla.construir()`, con el mismo código del entrenamiento.)*
- [x] Guardar `data/processed/malla_r9.parquet` (`04_variables` §13; resumen en `reports/tablas/malla_resumen.csv` y figura `reports/figuras/malla_r9.png`).
- [x] Sensibilidad: las mismas variables con el DENUE 11/2026. Se reporta la correlación de rangos con el mapa base. *(2026-12-10, `08` §2.1, `mapa.sensibilidad`: 0.97 donde hay soporte; la decisión cambia en 2.9% de los hexágonos.)*

> **Hecho el 2026-12-09** (`malla.py`, `04_variables` §13). Lo que hay que saber:
>
> - **Estaciones al 2025-05-31** (`movilidad.abiertas_en`): se suman las de Metrobús de 2020 a 2023 y la ruta sur de 2022 de la Línea 4. Se quitan las del tramo poniente de la Línea 1 que seguían cerradas (Juanacatlán, Tacubaya y Observatorio, del 2023-11-09 al 2025-11-16; `data/manual/cierres_temporales.csv`, con fuentes). En Tacubaya solo se quita el andén de la Línea 1. La Línea 12 está completa desde el 2024-01-30. **Limitación:** el archivo de SEMOVI llega hasta estaciones de 2023.
> - **Perfil típico:** subtipo "café", estrato 0 (0 a 5 personas) y 0 en las cuatro variables 0/1, que son la mediana y la moda del entrenamiento.
> - **Cadenas de 05/2025:** cinco nombres que no son marca contaban como cadena ("cocina sin nombre", "módulo de desayunos sin nombre", "snacks sin nombre", "antojitos mexicanos" y "el cafecito"). Se agregaron a `nombres_genericos.csv`. Eso también corrigió 11 unidades de 2015 mal marcadas, que ahora entran a `cierre_hist_500`. La marca de 11/2020 y la cohorte sellada no cambian: el archivo de la cohorte conserva su SHA-256. La X del test se volvió a escribir (`just sellar-variables`).
> - **Clubes de nutrición:** 8 fijos en la 722515 de 11/2020 y 12 en la de 05/2025. Se usa la clasificación del INEGI en las dos ediciones (`PENDIENTES.md` #36, resuelto).
> - **La malla extrapola:** en la mediana, sus celdas tienen menos competencia, menos población diurna y el Metro más lejos que las cafeterías del entrenamiento. En 38% de las celdas falta `cierre_hist_500`. La Fase 6 marca las celdas fuera del dominio (`mapa.dominio()`).
> - **Cuidado:** la historia 11/2020 → 05/2025 incluye el desenlace de cafeterías del test. No es una fuga, porque el mapa no evalúa, pero no se muestra por zona antes de congelar el modelo.

### 10.7 Cohorte B [Nv2] (antes de congelar el modelo)

- [x] Población y etiqueta según §7.5 (D27). *(2026-12-10, `04b_cohorte_b`, `backtest.construir_cohorte`: 2,616 cafeterías en 60 bloques; sobrevive 46.8% contra 11/2019 y 48.5% contra 11/2020; las dos etiquetas coinciden en 97.8%.)*
- [x] Variables con t0 = 2015 (estaciones al 2014-12-31, sin el tramo de la Línea 12 cerrado), el Censo 2010 con los polígonos del Marco 2020 de la misma clave (D27) y la historia 2010→2015 solo con el total de establecimientos. *(2026-12-10, `matriz.contexto_b`; `X_b.parquet`: 2,616 × 54; `cierre_hist_500` vacía. La comparación con A está en `b_contra_a.csv`: el mayor cambio es el internet en casa, 37% contra 78%.)*
- [x] **Variables comunes a A y B** para el backtest: todas menos `cierre_hist_500` (`backtest.variables_candidatas`); la afluencia sí entra porque hay 2014 (D25).
- [x] Completar H2 (la comparación de A contra B): no se sostiene. *(2026-12-10, parte descriptiva en `04b` §3 y `h2_quintiles.csv`: el cierre en el quintil de más oficinas sube de 48.6% en B a 56.2% en A, pero también sube en el de menos, y la pendiente entre quintiles es igual (−3.5 y −3.4 puntos). En el backtest, la importancia de `oficinas_pd_500` apenas cambia entre épocas, `06` §10.)*

### 10.8 Salidas y criterio de salida

**Salidas:**

- `X_a_train.parquet` y `X_a_test.parquet` (sellado).
- `X_b.parquet` [Nv2] y `malla_r9.parquet`.
- La tabla de fugas, la selección de variables y el diccionario completo.

**Criterio de salida:**

- Las pruebas pasan y la lista de variables está congelada.
- Se coloca el tag **`preregistro`** (y se sube). En ese momento `preregistro.md` ya contiene:
    - los criterios y el efecto mínimo detectable (F1);
    - la etiqueta (G0);
    - los bloques y las bandas (F2);
    - las variables (F3);
    - los modelos, los espacios de búsqueda y la regla de selección (§11, escritos antes de entrenar);
    - los puntos de operación;
    - el modelo de despliegue (D14).
- La entrada está en la bitácora.

---

## 11. Fase 4: modelado (`05_modelado.ipynb`)

**Objetivo.** Elegir y congelar el mejor modelo usando solo la validación cruzada espacial del entrenamiento.

> **Código listo el 2026-12-09** (`baselines.py`, `modelos.py`, `evaluacion.py`, `etiqueta.py`), con 22 pruebas en datos de juguete y un ensayo con la X real y una **etiqueta al azar** (sin información; no se guardó nada). Las reglas quedaron escritas en `preregistro.md` §8 antes de entrenar. Precisiones:
>
> - **B1** usa el mismo preprocesamiento que M1 para su variable (log(1 + x) y estandarización): no cambia su AUC y hace justa la comparación en log-loss.
> - **B2b:** la X de ubicación de las 7,669 cafeterías fijas de t0 sale de `matriz.construir(…, solo_ubicacion=True)`. El LightGBM de hiperparámetros fijos califica a cada cafetería con un modelo entrenado sin los bloques de su fold.
> - **M2:** profundidad máxima 5 y `ccp_alpha` entre 20 cuantiles de la ruta de poda.
> - **Calibración:** las probabilidades se acotan a [0.001, 0.999].
> - **Sesgos menores, declarados:** en M1, la CV interna de `LogisticRegressionCV` usa la escala del fold externo; en M2, la ruta de poda también. Solo afectan la elección de C o de `ccp_alpha`, nunca la evaluación fuera de fold.
> - **Cómputo medido en el ensayo** (X real, etiqueta al azar, 16 núcleos): las OOF de M1 tardaron 4 min; M2, 13 s; M3, 15 min (5 folds × 12 combinaciones × 5 folds internos de 500 árboles); M4a y M4b, segundos con 4 trials. Con la etiqueta al azar el early stopping corta pronto, así que el boosting tardará más con la real. Estimación: **una hora para la selección completa y de 3 a 4 horas para la CV anidada** (5 veces la selección, sin baselines), que se puede dejar corriendo de noche.

> **Notebook `05_modelado` listo el 2026-12-09** (`modelado.py`). Corre solo si están congeladas la etiqueta y la lista de variables y existe el tag `preregistro`; si no, cada sección dice que está pendiente. Hace los datos y los folds; el score de B2b con las cafeterías fijas de t0 (`modelado.cafes_t0_ubicacion`); `seleccionar()` con los ajustes del plan; H5 en la CV; la calibración; Optuna; la **CV anidada**, guardada en `data/interim/cache/` con una clave que cambia si cambian los datos, la etiqueta, las variables, los ajustes o el código; la importancia por permutación en la CV (`modelado.importancia_cv`, que da las 10 variables del dominio y del monitoreo); y guarda el modelo. `modelado.guardar_modelo` **no reemplaza un modelo congelado**: si ya hay uno, compara sus probabilidades con las del reentrenado. `modelado.estimador_fijo` da el modelo elegido sin entrenar, con sus hiperparámetros congelados: lo usan la importancia en CV, el modelo de despliegue y los remuestreos de la ficha, así que todos son el mismo modelo.
>
> **Correcciones de la revisión independiente (2026-12-09, PR #20).** Un subagente revisó la rama contra el preregistro y el plan. Se corrigió:
>
> - **H5 en el test**, que faltaba (`criterios.py`), con su regla escrita en el preregistro §11.
> - **La CV anidada repite también los pasos 2 y 3 de la selección de variables** en cada fold externo (`modelos.cv_anidada(elegir_variables=…)`, `seleccion.pasos_2_y_3`). Antes, la lista se elegía con todo el entrenamiento y N1 de la CV anidada salía algo optimista.
> - **Los estudios de Optuna y la caché** viven en una carpeta con la huella del experimento (`modelado.clave_experimento`), así que nunca se reutiliza un estudio viejo.
> - **El modelo de despliegue usa toda la cohorte A**, con la banda (`particion.cargar_banda`, con el candado del test), como pide D14.
> - **El candado del test exige la apertura registrada**, no solo el modelo congelado.
> - **En un clon limpio,** el 05 ya no se cae si falta el modelo (va como *release*): guarda el reentrenado solo si tiene el SHA-256 congelado. El SHA de la tabla de la selección no cambia con finales de línea de Windows.
> - Otros: la ruta L1 con semilla, docstrings, sin salidas que dependan de la caché, el perfil de la ficha igual al de la malla, las variables del dominio y del monitoreo solo con importancia positiva, T4 comprueba que la condición 1 sea de la etiqueta congelada, "$0" en lugar de "$-0", fecha y contacto en la ficha técnica, y el PSI se guarda según su referencia.
> - El ensayo ahora también recorre la banda y, con `--modelos`, el camino de los árboles. Dos ensayos después de corregir (todos los modelos, y solo XGBoost) pasaron 11 de 11 pasos. En el de XGBoost, N1 salió ✔ con etiquetas al azar (T0 no; lectura "no concluyente"): antes de abrir el test se calibra el bootstrap por simulación (PENDIENTES #43).
>
> **Ensayo de punta a punta (`just ensayo`, `ensayo.py`). Corre los notebooks `04` §14, `05`, `06`, `08` y `09`, con los congelamientos y los tags en orden, en una **copia aislada** del repositorio. Usa etiquetas al azar y un test falso hecho con 10 bloques del entrenamiento; el test real, su X y la cohorte completa no se copian. Una sonda comprueba, antes de correr nada, que el kernel use el Python y el código de la copia. Al final verifica que este repositorio no cambió. Con etiquetas al azar los modelos deben quedar cerca de AUC 0.5: si alguno aprendiera, habría una fuga en el código.

> **Resultado (2026-12-10, `05_modelado`, 208 minutos en 16 núcleos).** Con `y_id` y las 37 variables congeladas:
>
> - **Gana M3** (random forest, `max_features` 0.3, `min_samples_leaf` 10, sin calibrar). El menor log-loss es el de M4b (0.6669 ± 0.0082); M3 (0.6725) queda a menos de un error estándar y es más simple. M1 (0.6792) y M2 (0.6852) quedan fuera. Ningún modelo se acerca a la alarma de fuga (el mejor AUC de la CV es 0.61).
> - **Ningún baseline ordena:** B0 tiene log-loss 0.6856; los AUC de B1, B1b, B2a y B2b van de 0.466 a 0.521. La señal está en la combinación de variables.
> - **Calibración:** ningún calibrador mejora a M3 en el fold de medición; queda sin calibrar.
> - **§0 (PENDIENTES #43):** con 12 bloques, el intervalo percentil da hasta 8.2% de falsos positivos y no cumple la regla; el límite t sí (6.5%, límite inferior 0.043). **T0 y N1 se deciden con el límite t.**
> - **CV anidada:** elige M3 en 3 de 5 folds (M1 y M4b en los otros). AUC **0.577** (IC t 0.549–0.604), log-loss 0.679, **ΔVE₁₀ +90,925 pesos** (IC t 26,626–155,224): T0 y N1 se cumplen en la CV anidada.
> - **Importancia:** `dist_indep` pesa 3.5 veces la segunda variable. No es fuga (se excluye la propia cafetería por `id`, y las bajas posteriores a t0 mueven el AUC de cada variable 0.005 como mucho): la mueve compartir el punto. El 18% del entrenamiento tiene otra independiente a 5 m o menos, 68.5% de ellas en un mercado o plaza registrado, y sobrevive 55% contra 41%.
> - El cómputo real quedó dentro de lo estimado (3.5 horas). El SHA-256 del modelo (`895fc7f3…`) está en el preregistro §13.

**Entradas:** `X_a_train.parquet` con su etiqueta, los bloques y `preregistro.md` (con su tag).

**Responsable sugerido:** R2, con R3 en los baselines. **Esfuerzo:** unos 3 días-persona.

### 11.1 Validación

- [x] **`GroupKFoldConBanda(n_splits=5)`** sobre los bloques de entrenamiento.
    - En cada fold, se quitan del entrenamiento las cafeterías a menos de 1 km del fold de validación.
    - Si en algún fold eso deja menos de 60% del entrenamiento del fold, la banda interna baja a 500 m (fijado en el preregistro).
    - Los mismos folds para todos los modelos y baselines, con la `SEMILLA`.
    - Se reporta el tamaño de cada fold.
- [x] **Aviso de fuga:** si algún modelo da un AUC mayor que 0.85 en la CV, se detiene el trabajo y se busca la fuga antes de seguir. Es la lección del R² de 0.99 del paper. *(no se activó: el mayor fue 0.61)*
- [x] **CV espacial anidada (D21)**, para la segunda fuente de evidencia: *(2026-12-10, `cv_anidada_resumen.csv`)*
    - Los 5 folds de arriba son los **externos**. En cada uno se repite **toda** la selección (Optuna, calibración y la regla de un error estándar de la §11.6), con `GroupKFoldConBanda` interno sobre los otros 4 folds, con su banda.
    - El modelo elegido dentro del fold predice el fold externo. Así se obtienen predicciones fuera de fold para unas 2,500 cafeterías, que no participaron en elegir el modelo.
    - Con ellas se calculan T0, N1 y ΔVE_10 como segunda fuente de evidencia (tabla de lectura de la §8.3).
    - El modelo que se congela sigue saliendo de la selección con la CV completa (§11.6).
    - **Costo:** unas 5 veces el cómputo de la selección. Si no cabe, se reduce el número de pruebas de Optuna por fold, y se anota en el preregistro antes de correr.

### 11.2 Baselines

| Clave | Implementación | Cómo se compara en log-loss |
|---|---|---|
| B0 | p = tasa de supervivencia del fold de entrenamiento | Directo |
| B1 | Score = `pob_diurna_500` | Logística de una sola variable sobre el score, ajustada en cada fold |
| B1b [Nv2] | Score = `afluencia_metro` (`baselines.b1b`). **Descriptivo:** los criterios del preregistro comparan contra B1, B2a y B2b (D25) | Igual que B1 |
| B2a | Score AHP: cinco variables base **estandarizadas dentro de cada fold**, con pesos 41.9 / 26.3 / 16.0 / 9.7 / 6.2 y los signos de la p. 170 del paper. Las variables: POI = suma de los generadores de demanda a 1 km o menos; densidad = `pob_500`; socioeconómico = −`escolaridad_500`, en lugar del precio de la vivienda; cadenas = −`cadenas` a 1 km o menos; independientes = −`comp_indep` a 1 km o menos | Igual que B1 |
| B2b | P("aquí hay una cadena"). LightGBM con hiperparámetros fijos, entrenado en cada fold con **todas** las cafeterías fijas del DENUE de t0 que caen en los bloques de entrenamiento de ese fold (cadena contra independiente). Da predicciones fuera de fold a las cafeterías de A; para el test se entrena con todos los bloques de entrenamiento. **Solo variables de ubicación:** sin las del establecimiento y sin `dist_cadena`, `cadena_250` ni `cadenas_a*` | Igual que B1 |

### 11.3 Modelos y espacios de búsqueda

| Clave | Por qué lo incluimos | Modelo e hiperparámetros |
|---|---|---|
| M1 | Lineal, interpretable (razones de momios) y la referencia más simple | `LogisticRegressionCV`, `Cs=20`, `l1_ratios=(0, 1)` (§10.4), `solver="saga"`, `scoring="neg_log_loss"`, `max_iter=5000` |
| M2 | Reglas legibles para la exposición | `DecisionTreeClassifier`; `ccp_alpha` por CV sobre la ruta de poda; `max_depth` ≤ 5 |
| M3 | Modelo fuerte de referencia ("empiecen con RF") | `RandomForestClassifier`, `n_estimators=500`; `max_features` ∈ {sqrt, 0.3, 0.5}; `min_samples_leaf` ∈ {5, 10, 20, 50}. Se reporta el OOB, advirtiendo que es optimista en datos espaciales |
| M4a | El mejor desempeño esperado en datos tabulares | LightGBM con Optuna: `learning_rate` [0.01, 0.2] log; `num_leaves` [8, 128]; `min_child_samples` [10, 200]; `subsample` [0.5, 1] con `subsample_freq=1`; `colsample_bytree` [0.5, 1]; `reg_lambda` [1e-3, 10] log; hasta 2,000 árboles con early stopping de 50. `deterministic=True`, `force_row_wise=True`, `n_jobs` fijo |
| M4b | Contraste de implementación de boosting | XGBoost con Optuna: `eta` [0.01, 0.2] log; `max_depth` [2, 8]; `min_child_weight` [1, 20] log; `subsample` [0.5, 1]; `colsample_bytree` [0.5, 1]; `lambda` [1e-3, 10] log; mismos límites de árboles y early stopping |

Las redes neuronales quedan fuera: para datos tabulares, el propio curso recomienda boosting.

### 11.4 Optuna

- [x] `TPESampler(seed=SEMILLA)`, **100 trials** por modelo de boosting, `n_jobs=1` y `MedianPruner`.
    - Se reporta el log-loss promedio acumulado tras cada fold con `trial.report()`, para que el pruner funcione.
- [x] **Objetivo:** el log-loss promedio de los 5 folds espaciales.
- [x] **Early stopping sin contaminar la validación:** dentro de cada fold de entrenamiento se aparta el 15% de sus bloques para el early stopping.
- [x] Los estudios se guardan en `reports/optuna/<clave del experimento>/<modelo>.db`. **Si el estudio existe, se carga y no se vuelve a optimizar**, para que sea reproducible.
- [x] Se reportan la historia de la optimización y la importancia de los hiperparámetros. *(`05_modelado` §3.3)*
- [x] **Se declara un sesgo:** Optuna y la selección usan los mismos folds, así que la CV es algo optimista, sobre todo para M4 (100 trials contra 12 combinaciones de M3). El test lo corrige.

### 11.5 Calibración (para cada modelo)

- [x] Para **cada** modelo de M1 a M4, con sus predicciones fuera de fold (OOF), se comparan tres opciones: sin calibrar, Platt e isotónica. *(`modelos_calibracion.csv`)*
    - La comparación es por CV sobre las OOF: el calibrador se ajusta en 4 partes y se mide en la quinta.
    - Se elige el calibrador con menor log-loss.
- [x] Si se usa `class_weight`, se recalibra siempre. *(no se usó: no hay desbalance)*

### 11.6 Selección, modelo final y congelamiento

- [x] Tabla de todos los modelos (ya calibrados) y de los baselines, en CV: log-loss (media ± error estándar), AUC, PR-AUC ("cierra" como clase positiva), Brier y ECE. *(`modelos_cv.csv`)*
- [x] **H5 en CV:** el AUC de B1 contra el de B2a y B2b. *(B1 0.466, B2a 0.506, B2b 0.491: ninguno ordena)*
- [x] **Regla de selección:** *(gana M3, a menos de un error estándar de M4b)*
    1. Gana el menor log-loss.
    2. Si un modelo más simple queda a menos de un error estándar, gana el más simple. El orden de simplicidad es M1 < M2 < M3 < M4.
    3. Si aun así hay empate, el desempate de negocio es el VE en los puntos de operación.
- [x] **Modelo final:** se entrena con todas las cafeterías de entrenamiento (las que quedaron fuera de la banda de test), con los hiperparámetros elegidos.
    - En boosting, el número de árboles es la mediana del `best_iteration` de los 5 folds.
    - El calibrador se ajusta con todas las OOF.
- [x] **Desbalance:** con un cierre de alrededor de 49% no lo hay. Si la etiqueta final queda por debajo de 20% en alguna clase, se usa `class_weight` (y se recalibra) y se ajusta el umbral, sin SMOTE. *(Con `y_id`, 56.2% cierra en el entrenamiento: no hay desbalance)*
- [x] **Congelar:**
    1. [x] Guardar `models/modelo_final.joblib`.
    2. [x] Escribir su SHA-256 en `preregistro.md` y hacer commit. *(2026-12-10)*
    3. [x] Poner el tag **`modelo-congelado`** y subirlo. *(2026-12-10, sobre `main`, PR #26)*
    4. [x] Publicar el modelo como *release* de GitHub, con `modelo_final.joblib` y `modelo_b.joblib`. *(2026-12-10)*

### 11.7 Salidas y criterio de salida

**Salidas:** `reports/tablas/modelos_cv.csv`, los estudios de Optuna, el modelo final con su hash, la release y las figuras de calibración.

**Criterio de salida:**

- El modelo se eligió con la regla escrita.
- El test no se ha abierto: `reports/tablas/registro_test.csv` no existe. `cargar_test()`, `cargar_x_test()` y `cargar_banda()` exigen el modelo congelado **y** una apertura registrada con su SHA-256 (`just evaluar-test`).
- Las tareas de Nv2 que cambian X ya terminaron.
- La entrada está en la bitácora.

---

## 12. Fase 5: evaluación (`06_evaluacion.ipynb` y `07_zonas.ipynb`)

**Objetivo.** Medir de verdad, una sola vez, si el modelo responde la pregunta de la Fase 1, y traducirlo a pesos.

**Entradas:** el modelo congelado con su tag, `X_a_test.parquet` (con `cargar_x_test()`) y la etiqueta del test (con `cargar_test()`), los baselines ajustados, los supuestos financieros y `preregistro.md`.

> **Notebook `06_evaluacion` listo el 2026-12-09** (`criterios.py`, `evaluacion.py`, `finanzas.py`). Corre solo si existen el tag `modelo-congelado`, el SHA-256 del modelo en el preregistro y una apertura registrada (`just evaluar-test`, `particion.registrar_apertura`: la primera vez anota la fecha y el hash en `reports/tablas/registro_test.csv`; después se niega salvo con `--forzar`, y lo anota). Calcula los criterios **con las reglas exactas del preregistro** (`criterios.tabla`: T0 y N1 con el límite t del bootstrap; T2 y las metas con IC t bilaterales pareados), **H5 en el test** (regla del preregistro §11: el IC pareado de AUC del paper − AUC de B1 no queda arriba de 0), la lectura de la §1 con N1 de la CV anidada, y lo de las §12.2 a §12.11: métricas con su IC y los de la CV, confusión y reporte en t\* y en el top 10%, deciles, estado de resultados, curva de beneficio, ΔVE top 5/10/20, mapa de calor de I y G con las curvas VE_top 10 = 0 y VE_azar = 0, tornado, t\* por alcaldía, el paper contra la realidad (diferencias pareadas, lift y VE de cada baseline, AUC del score crudo con el signo del paper, Spearman y el mapa agregado de desacuerdos), robustez, permutación en test y en CV con la MDI, SHAP, dependencia parcial, razones de momios y reglas del árbol, ética, y el modelo de despliegue con **toda** la cohorte A (entrenamiento, test y banda). *(Lo que entonces quedaba fuera ya está: la cohorte completa y "251 y más" en el `06` §5, el EDN en el §11 y las zonas en el `07`. El ajuste por truncamiento no se puede calcular y se declara.)* **Limitación:** con 12 bloques, el bootstrap percentil puede dar intervalos estrechos; por eso se reportan también los de la CV y la CV anidada.

**Responsable sugerido:** R3, con R2. **Esfuerzo:** unos 2.5 días-persona, más 1 de Nv2.

### 12.1 Apertura del test

- [x] Checklist previo:
    - existen los tags `preregistro` y `modelo-congelado`;
    - el hash coincide;
    - el preregistro está completo (§10.8).
- [x] Correr `just evaluar-test` **una vez**. Queda la fecha en `registro_test.csv`, y el tag `test-abierto`. *(2026-12-10 18:13; el tag se pone sobre `main` al fusionar el PR)*
- [x] Cualquier análisis posterior que cambie el modelo se reporta como **exploratorio**.

### 12.2 Métricas técnicas

- [x] ROC-AUC, PR-AUC (clase "cierra"), log-loss, Brier, ECE y curva de confiabilidad.
- [x] Matriz de confusión y `classification_report` (precision, recall y F1 por clase, con sus promedios macro y ponderado) en t\* y en el top 10%.
- [x] Tabla de deciles: cierre, lift y ganancia acumulada.
- [x] Intervalos al 95% por **bootstrap de bloques de test** con 1,000 réplicas.
    - Con 12 bloques, los intervalos salen anchos, y se dice.
    - Además se reportan los intervalos de la CV.
- [x] Todo para el modelo final y para los baselines. Criterios T0–T3, y H5 en test.
- [x] **T0:** AUC del modelo > 0.5, con IC unilateral al 95% por bootstrap de bloques (D21): el límite t, por la calibración (05 §0, PENDIENTES #43). Se calcula también con las predicciones de la CV anidada.

### 12.3 Evaluación financiera

- [x] La matriz de confusión como estado de resultados (§8.2), en pesos, en t\*.
- [x] VE por decil, y curva de beneficio con t\* y el top 10% marcados. El máximo empírico es solo descriptivo.
- [x] ΔVE del top 5%, 10% y 20% frente a elegir al azar, con su intervalo, y el valor con la opción de no abrir. Criterios N1 y N3.
- [x] **Sensibilidad (resultado central, porque t\* ≈ 0.53 queda muy cerca de la tasa base, 0.476 provisional):**
    - **Mapa de calor de VE_top 10** sobre la malla de 7 × 7 valores de (I, G), cada uno de 0.5 a 2 veces la base, con la curva de equilibrio p̄_top 10 = t\*(I, G). Como referencia, la curva de VE_azar = 0. **Descriptivo** (D18): N2 se evalúa con `umbrales_n2()`, comparando p̄_top 10 y su IC contra 0.598 y 0.697.
    - **Tornado:** I, G, R, V5, la tasa (4% a 15% real), el horizonte (3, 5 y 7 años, con p_n = p^(n/5)), la sensibilidad de "251 y más" con 500, y el ajuste por truncamiento. *(El ajuste por truncamiento no se calcula: no conocemos la edad de cada cafetería en t0. El VE se declara cota superior, §8.2. "251 y más" está en la robustez, no en el tornado.)*
- [x] **Exploratorio:** t\* por alcaldía con las cifras del CE (`negocio_alcaldias.csv`), en lugar del de toda la ciudad. No sustituye al análisis principal.
- [x] Una oración para el cliente: "Si eliges entre los puntos del top 10%, en promedio…".

### 12.4 El paper contra la realidad

- [x] AUC, lift y VE de B2a y B2b contra los del modelo y B1, con el IC pareado de cada diferencia.
- [x] Correlación de Spearman entre el score del paper y el nuestro.
- [x] **Mapa de desacuerdos, agregado:** hexágonos de resolución 8 con al menos 10 cafeterías, donde el paper recomienda (top 20% de B2a) y el cierre observado es alto. Nunca se muestran puntos individuales.

### 12.5 Robustez (Nv1; todo exploratorio)

Se reporta en `robustez.csv`:

- [x] Etiquetas alternativas: `y_id`, `y_sitio`, y la etiqueta contra 11/2024 y contra 11/2026.
- [x] Solo cafeterías detectadas por palabras clave.
- [x] Sin la variable alcaldía; con las coordenadas crudas.
- [x] **Cohorte completa** (análisis secundario de la propuesta): todas las cafeterías fijas independientes de 11/2020, con la antigüedad como variable (`fecha_alta` censurada en 2010-07). Muestra cuánto cambia la historia al mezclar negocios viejos y nuevos. *(Programada el 2026-12-10, `06` §5.1 y `robustez.py`: 7,107 cafeterías (las 3,345 de A y 3,762 que ya existían; 34% con la alta censurada en 2010-07), con `antiguedad_meses` y `alta_censurada`. Se entrena fuera de los bloques de test y de la banda, y se mide en los bloques de test: todas, nuevas y viejas. Como recalcula la etiqueta desde el DENUE, `robustez` se niega a correr sin el test abierto, y el ensayo la reemplaza por una al azar.)*

### 12.6 Validación externa con el EDN [Nv2]

> **Programado el 2026-12-10** (`edn.py`; preliminar en el `04b` §4 y final en el `06` §11):
> - **Las referencias del INEGI:**
>     - EDN 2023: servicios privados no financieros, nacional; 32.19% de muertes en 49 meses [@inegi_edn2023]. Esa edición ya no da resultados por entidad.
>     - EDN 2021: CDMX, 23.9% de los establecimientos formales y 32.3% de los informales en 27 meses [@inegi_edn2021].
>     - Esperanza de vida al nacer de 8.0 años y 64% que sobrevive el primer año, en servicios [@inegi_evn2015].
> - **Resultado preliminar:** la B cierra 14.8% al año y el entrenamiento de A 16.8%, contra 9.1% del EDN 2023 (todas las edades) y 36% del primer año de vida. Las dos quedan en el rango esperado para negocios jóvenes, así que no hay señal de un problema del enlace.
> - **Diferencia con el plan:** se anualiza con el horizonte real de cada cohorte (54 y 57 meses), no con 5 años.

- [x] Tasa de cierre anualizada de la cohorte: 1 − (supervivencia)^(12/meses), con el horizonte real. Supone un riesgo constante.
- [x] Compararla con la tasa de muerte de negocios del sector servicios en la CDMX (EDN) y con la esperanza de vida de los negocios. *(El simulador interactivo no se usa: el boletín da la esperanza de vida al nacer y la supervivencia del primer año por sector.)*
- [x] Si la diferencia es grande, se revisa el enlace y se anota. *(Preliminar: queda en el rango; se confirma con toda A en el `06` §11.)*

### 12.7 Interpretación

- [x] Importancia por permutación en test y en CV, comparada con la MDI.
- [x] **SHAP** (TreeExplainer) del modelo base, en log-odds, **antes de calibrar**: resumen global y tres ubicaciones de ejemplo en lugares públicos. Se aclara que SHAP explica el puntaje sin calibrar.
- [x] PDP e ICE de las 5 variables principales.
- [x] Reglas del árbol podado (M2) y razones de momios de M1, en una tabla legible.
- [x] **Qué mide `dist_indep`** *(agregado el 2026-12-10, al ver que es la variable que más pesa en la CV)*: `06` §6.1, `eda.punto_compartido`, solo con el entrenamiento. Separa compartir el punto con otra independiente (a 5 m o menos) de estar en un mercado o plaza registrado en el DENUE 11/2020, con la supervivencia de cada grupo y la diferencia con IC por bootstrap de bloques (`punto_compartido.csv`). Así, las cifras que citan el reporte y las conclusiones del `05` salen de una tabla reproducible.
- [x] En cada figura, la advertencia: esto es asociación, no causalidad.

### 12.8 Zonas con K-Means [Nv2] (`07_zonas.ipynb`)

> **Hecho el 2026-12-10** (`zonas.py`, notebook `07`, con el entrenamiento de A; el test sigue sellado):
> - **K = 4,** la de mayor silueta entre 4 y 8 (regla `zonas.K_REGLA`). La silueta es baja (0.23): las zonas son un resumen útil, no grupos bien separados.
> - **Las zonas:** "Residencial de alta densidad" (1,019 cafeterías, 55% de cierre), "Corredor de oficinas" (494, 57%), "Residencial de escolaridad alta" (385, 52%) y "Periferia poco poblada, lejos del Metro" (363, 61%). Los nombres salen de reglas sobre el centroide (`zonas.nombrar`); el equipo los valida.
> - **H6 con zonas:** con mucha competencia se cierra 2 puntos menos en general y en 3 de las 4 zonas; en la residencial de alta densidad, 1.5 puntos más.

- [x] **Ajuste** sobre las cafeterías de entrenamiento, con las variables de zona estandarizadas: demanda, residentes, competencia y movilidad.
- [x] **K** con el codo, la silueta y Davies-Bouldin, más validación de negocio: que las zonas se puedan interpretar y nombrar.
- [x] Perfiles con nombre de negocio; por ejemplo, "corredor de oficinas", "barrio universitario", "residencial de alta densidad".
- [x] Tasa de cierre por zona, con intervalo.
- [x] **Asignación a la malla:** cada hexágono recibe el centroide más cercano (`predict`) en el mismo espacio estandarizado.
- [x] Usos:
    - la versión exploratoria de H6;
    - los popups del mapa;
    - la ficha.

### 12.9 Ética y sesgo

- [x] Tasa de recomendación y calibración por quintil de `escolaridad_500` y por alcaldía.
- [x] Discutir si el sistema deja fuera de manera sistemática a las zonas de nivel socioeconómico bajo, y el riesgo de acelerar la gentrificación.
- [x] Verificar la privacidad: no hay razón social ni datos de contacto en notebooks, mapa ni repositorio, y los resultados individuales solo aparecen agregados (§1.4.4).

### 12.10 Validación de negocio y decisión

- [x] Responder explícitamente la pregunta de la §2.
- [x] Tabla de criterios N1–N3 y T0–T4, con ✔ o ✘, sus valores y su lectura (incluida la de "no concluyente", §8.3).
- [x] Decidir:
    - **seguir**, y desplegar;
    - **iterar**, diciendo qué cambiar;
    - **cancelar**, diciendo por qué.

    Si la ubicación explica poco, se dice como respuesta al cliente.

### 12.11 Modelo de despliegue (D14)

- [x] Reentrenar con **toda** la cohorte A (entrenamiento y test, sin banda), con los hiperparámetros congelados y el número de árboles fijo.
- [x] Reajustar el calibrador con las OOF de toda A, calculadas con folds por bloque. *(No aplica: M3 quedó sin calibrador.)*
- [x] Guardar `models/modelo_despliegue.joblib` con su hash.

### 12.12 Salidas y criterio de salida

**Salidas:**

- `reports/tablas/test_*.csv`, `finanzas_*.csv` y `robustez.csv`.
- Las figuras de evaluación.
- `07` ejecutado [Nv2].
- El modelo de despliegue.

**Criterio de salida:** la decisión está escrita, los criterios están marcados, y la entrada está en la bitácora.

---

## 13. Fase 6: despliegue (`08_despliegue.ipynb` y `09_monitoreo.ipynb`)

**Objetivo.** Convertir el modelo en algo que un inversionista pueda usar hoy y dejar definido cómo se mantiene.

**Entradas:** `modelo_despliegue.joblib`, `malla_r9.parquet`, las zonas [Nv2], `X_a_train` como referencia de drift, las ediciones 05/2025, 05/2026 y 11/2026, y `X_b.parquet` [Nv2].

> **Notebooks `08_despliegue` y `09_monitoreo` listos el 2026-12-09** (`mapa.py`, `ficha.py`, `monitoreo.py`). El `08` califica la malla, marca el dominio de aplicabilidad, da las 3 razones de cada celda, escribe `docs/index.html` (identificadores fijos: dos corridas dan el mismo archivo), corre la ficha en tres lugares públicos y arma `model_card.md`. El `09` ya tiene **valores reales**, porque el drift no necesita la etiqueta: de las 47 variables de ubicación, las entrantes 11/2020 → 05/2025 (3,589 cafeterías) quedan estables en 43, en alerta en 3 (`dist_mb`, `alcaldia`, `n_est_800`) y piden acción en 1 (`delta_estab_500`, PSI 0.34: el crecimiento de la zona entre ediciones cambió con el COVID). El backtest [Nv2] está en el `06` §10. Precisiones de implementación en D24.

**Responsable sugerido:** R4, con R2. **Esfuerzo:** unos 2.5 días-persona, más 1.5 de Nv2.

### 13.1 Calificación de la malla

- [x] Aplicar el modelo de despliegue a `malla_r9.parquet` con el perfil típico.
- [x] Por cada hexágono:
    - p(sobrevivir a 5 años);
    - VE en pesos y si supera t\*;
    - las 3 razones principales según SHAP;
    - el tipo de zona [Nv2].
- [x] **Dominio de aplicabilidad.** Un hexágono queda "fuera de soporte" en cualquiera de estos dos casos:
    - no hay ninguna cafetería de la cohorte A a 1 km o menos;
    - alguna de las 10 variables principales cae fuera de [p1, p99] de la cohorte A.

    Los hexágonos fuera de soporte se fusionan en un solo multipolígono gris y no llevan score.

### 13.2 Mapa (`docs/index.html`)

- [x] **Una sola capa GeoJSON** de resolución 9 con p, VE, decisión, razones y zona como propiedades. Un selector de color alterna entre p y VE.
- [x] Capas adicionales:
    - el resumen en resolución 8;
    - la de fuera de soporte;
    - las estaciones.
- [x] Configuración: `folium.Map(prefer_canvas=True)` y coordenadas con 5 decimales. Objetivo: un archivo de menos de 15 MB que se pueda mover con fluidez.
- [x] **Avisos visibles:**
    - "Apoya la decisión; no sustituye un estudio de mercado".
    - "Asociación, no causa".
    - La fecha de los datos (DENUE 05/2025).
    - La atribución del mapa base (OpenStreetMap).
- [x] *(Publicado el 2026-12-10)* Publicarlo en GitHub Pages y poner el enlace en el README. En `08` se muestra una imagen PNG con el enlace, no el HTML.
- [x] Un video de respaldo de unos 2 minutos para la exposición. *(2026-12-11: lo grabó y lo guarda el equipo; no está en el repositorio.)*

### 13.3 Ficha por ubicación

- [x] **Nv1.** `evaluar_ubicacion(lat, lon)` devuelve:
    - p, con su "incertidumbre del modelo": el rango de 50 modelos reentrenados con remuestreos por bloques, **precalculados** por `just reproducir` y no en cada llamada;
    - VE, t\* y la decisión;
    - las 3 razones principales;
    - el tipo de zona [Nv2];
    - una alerta si el punto está fuera de soporte.
- [x] **[Nv2] Perfil editable.** El parámetro `perfil` cambia el estrato, la web, el teléfono y el subtipo. La ficha muestra qué parte del resultado depende de la ubicación y qué parte del dueño. *(Se ve al comparar la ficha con dos perfiles; no hay un desglose automático.)*
- [x] **[Nv2] Línea de comando:** `uv run python -m cafes.ficha --lat 19.43 --lon -99.13` (o `just ficha 19.43 -99.13 --web 1`), con `--estrato`, `--tel`, `--correo`, `--web` y `--subtipo` para el perfil editable, y `--inversion` y `--utilidad` para decidir con los números propios (t\* cambia con ellos). *(2026-12-10, `ficha.main` y `ficha.cargar_recursos`, que también usa el `08`; si existe el K-Means del `07`, la ficha y los popups dicen el tipo de zona.)*
- [x] Tres ejemplos en el notebook, en puntos públicos como una glorieta o una plaza.

### 13.4 Ficha técnica del modelo (`model_card.md` y su HTML en `docs/`)

- [x] Secciones:
    1. Uso previsto y usos **no** previstos.
    2. Datos, cohortes y etiqueta.
    3. Métricas con intervalo y calibración.
    4. Desempeño por subgrupo (§12.9).
    5. Limitaciones: truncamiento, COVID, clase 722515 mixta, supuestos financieros y SHAP sobre el puntaje sin calibrar.
    6. Dominio de aplicabilidad.
    7. Modelo evaluado frente a modelo de despliegue (D14).
    8. Versión, hashes, fecha y contacto.

### 13.5 Monitoreo y mantenimiento

- [x] **Tabla de estrategia** de la propuesta (§7.3): drift, desempeño, calibración, calidad del dato y negocio, con sus umbrales y acciones.
- [x] **Medición real del drift (Nv1)**, con la misma definición y el mismo código:
    - **Referencia:** `X_a_train`.
    - **Comparación principal:** las entrantes entre dos ediciones censales, es decir, las cafeterías independientes fijas que están en 05/2025 y no estaban en 11/2020, con sus variables calculadas en t0 = 05/2025. Es la población que el sistema calificaría hoy.
    - **Comparación secundaria:** los hexágonos con soporte. Es descriptiva, porque la malla y las cafeterías son poblaciones distintas.
    - **Cálculo:** PSI = Σ (a − e)·ln(a/e), con bins en los deciles de la referencia y ε = 1e-4. Las variables categóricas se tratan por categoría.
    - **Variables:** las 10 de mayor importancia por permutación en la CV, sin las del establecimiento.
    - **Umbrales:** 0.10 es alerta y 0.25 pide acción. Se escribe la conclusión: ¿el modelo de 2019–2024 sirve tal cual para 2025?
- [x] **Calidad del dato** entre 05/2025, 05/2026 y 11/2026:
    - conteos por alcaldía;
    - coordenadas faltantes;
    - cambios de esquema, como las mayúsculas y `CVEGEO` en 11/2026.

    Se anota que las ediciones intermedias casi no dan de baja negocios pequeños, así que no sirven para medir cierres.
- [x] **Flujo productivo:** nueva edición censal del DENUE → `just datos` → `just reproducir` → mapa en Pages. Hay que dejar escritos el responsable, la frecuencia y el costo, que es cero porque es un sitio estático.
    - **Las variables** se recalculan con cada edición. Las intermedias se marcan como "menos confiables" en la competencia.
    - **Las etiquetas** se actualizan con cada Censo Económico; el próximo es el de 2029, que permitirá armar la cohorte 2024→2029.
- [x] **Versionado:** tag de git por modelo, hashes en la ficha técnica, releases, y `just reproducir` rehace todo.

### 13.6 Backtest: "si lo hubiéramos desplegado en 2019" [Nv2]

**Es la primera prioridad del nivel 2 (D21).** Entrena con el pasado (B, 2014→2019, antes del COVID) y evalúa en las 3,345 cafeterías de A (2019→2024, con el COVID): es justo lo que le pasará al modelo desplegado, y con n = 3,345 tiene mucho poder. Si la fecha de la exposición (P3) lo permite, se hace antes que cualquier otra tarea de Nv2.

- [x] Preregistrar en `preregistro.md` qué se mide, **antes** de correrlo. *(2026-12-10, preregistro §12.)*
- [x] Entrenar con la cohorte B (2014→2019) y las variables comunes, con el mismo procedimiento de selección, y congelar el modelo. *(2026-12-10, `05b_modelo_b`: entran 26 de 53 variables (la afluencia sí entra en B); gana **M4a** (log-loss 0.6815 ± 0.0021 y AUC 0.58 en la CV espacial de B; B0 0.6918, B1 0.46 de AUC). SHA-256 `0c499c02…` en el preregistro §12 (`just congelar modelo-b`), antes de abrir el test. La evaluación en toda A está programada en el `06` §10.)*
- [x] Evaluarlo en **toda** la cohorte A (2019→2024):
    - AUC y log-loss;
    - calibración;
    - cambios de importancia (H2);
    - el VE que habría generado.
- [x] Interpretarlo como drift real asociado al COVID y al home office. Se aclara que la etiqueta de B no se auditó.

### 13.7 Salidas y criterio de salida

**Salidas:**

- `docs/index.html` publicado, `ficha.py` y los 50 modelos precalculados.
- `model_card.md`.
- `reports/tablas/psi_entrenamiento.csv` (y `psi_cohorte_a.csv` al abrir el test), `calidad_dato.csv` y `calidad_dato_alcaldias.csv`.
- El backtest [Nv2].

**Criterio de salida:**

- El mapa abre desde GitHub Pages en otra computadora y pesa menos de 15 MB.
- La ficha corre con los tres ejemplos.
- El monitoreo tiene valores reales.
- La entrada está en la bitácora.

---

## 14. Fase 7: extra causal [Nv3] (`10_dml_cadenas.ipynb`)

> **Programado el 2026-12-10:** `causal.py` y `10_dml_cadenas.ipynb`; las pruebas con datos simulados recuperan el efecto verdadero y el ingenuo no. El `06` §9 guarda la etiqueta y el bloque de toda A (`a_etiqueta.parquet`) para este notebook. Se corre después de abrir el test (y está en el ensayo).

**Objetivo.** Estimar si tener una cadena a 250 m o menos **causa** más o menos supervivencia, con supuestos explícitos.

**Entradas:** toda la cohorte A con sus variables (después de abrir el test), los bloques y el `dml()` del capítulo 9 de las notas.

**Responsable sugerido:** R2 y R3. **Esfuerzo:** unos 2 días-persona.

- [x] **Planteamiento:**
    - D = `cadena_250`;
    - Y = supervivencia;
    - X = controles **previos al tratamiento**: Censo, movilidad, demanda, alcaldía e historia de la zona.

    La competencia independiente puede ser consecuencia de la cadena, así que solo entra como sensibilidad.
- [x] **Estimación.** Se usa el `dml()` del capítulo 9, con su score tipo IV: primero una estimación inicial con residuos y luego g(X) = E[Y − θD | X].
    - *Cross-fitting* con 5 folds por bloque espacial.
    - E[Y|X] con LightGBM y E[D|X] con `LGBMClassifier.predict_proba`, porque D es binaria.
- [x] **Error estándar agrupado por bloque**, en lugar del HC0 de `iv()`: se = √(Σ_b (Σ_{i∈b} z_i·e_i)²) / |Σ_i z_i·d_i|.
- [x] **Traslape.** Se revisa la distribución de E[D|X] y se recortan los valores menores que 0.05 o mayores que 0.95. Se reporta el porcentaje recortado y que θ se refiere a la población con traslape.
- [x] **Placebo:** D = cadena a 1–2 km y ninguna a 1 km o menos, donde no esperamos efecto.
- [x] **Sensibilidad:**
    - RF en lugar de LightGBM. *(2026-12-11: θ₀ se redondea a 12 decimales antes del segundo paso. El bosque suma en paralelo, y la diferencia en el decimal 17 movía este θ hasta 0.0001 entre corridas. Pasó de −0.0921 a −0.0923; el principal no cambia);*
    - radios de 200 y 300 m;
    - la competencia independiente como control.
    - *(Agregada el 2026-12-10, en la etapa de diseño, sin ver la etiqueta)* un recorte por traslape de [0.01, 0.99]. Con X y D del entrenamiento, el recorte de [0.05, 0.95] quita 70% de las cafeterías (69% con E[D|X] < 0.05; entre ellas solo 5% tiene una cadena a 250 m), y una logística da 58%: es la estructura de la ciudad, no un defecto del clasificador. θ se refiere a las zonas comerciales donde las cadenas sí se ponen.
- [x] **Lectura.** Es un resultado "bajo selección en observables". Si las cadenas eligen dónde ponerse por una demanda que no observamos, el estimado está sesgado. Se dice qué haría falta para creerlo.

**Salidas:** `reports/tablas/dml_{principal,placebo,sensibilidad}.csv` y la figura de traslape.

**Criterio de salida:** θ con su intervalo, el placebo y la sensibilidad reportados, y la entrada en la bitácora.

---

## 15. Fase 8: entregables

**Objetivo.** Entregar el reporte, el repositorio reproducible y la exposición, y comprobar que todo funciona desde cero.

**Entradas:** todas las tablas, figuras y notebooks; `bitacora/*`; `preregistro.md`; `model_card.md`.

**Responsable sugerido:** R4, con todo el equipo. **Esfuerzo:** unos 3 días-persona.

### 15.1 Reporte (`reports/reporte.md` → `reporte.pdf`)

- [x] Estructura, con un objetivo de 25 páginas o menos más anexos. *(2026-12-10: 26 páginas, con las dos de anexos y referencias.)*
    1. Portada, índice, resumen ejecutivo de una página e introducción. *(Portada, índice e introducción: 2026-12-11)*
    2. F1 a F6.
    3. Limitaciones.
    4. Conclusiones y recomendaciones.
    5. Anexos: diccionario de datos, auditoría del enlace, preregistro, bitácora de hipótesis, ficha técnica del modelo y nota de uso de IA.
- [x] Cada figura con un párrafo de interpretación. Cada decisión técnica justificada. Las conclusiones orientadas al negocio. *(2026-12-10; en la auditoría final se agregaron las dos que faltaban)*
- [x] Todos los números entran por marcadores que se llenan con las tablas (§1.4.8). *(2026-12-09: el mecanismo está hecho y probado, `cafes.reporte.CIFRAS`; con las tablas de un ensayo se llenan todas.)*
- [x] **Citas** (§1.4.12). *(2026-12-10: `just pdf --final` pasa sin advertencias y los 107 enlaces se comprobaron. Falta que una persona del equipo coteje el registro)*:
    - cada cifra externa y cada método llevan `[@clave]`;
    - cada figura lleva su pie de fuente;
    - la sección Referencias se genera sola;
    - `just pdf` pasa sin advertencias;
    - una persona que no escribió la sección revisa el registro de `FUENTES.md` §2 contra el texto.
- [x] Revisión cruzada: cada sección la revisa alguien que no la escribió. *(2026-12-11: la IA redactó y los tres integrantes leyeron el texto completo.)*

### 15.2 README final

- [x] Se escribe a partir de `bitacora/readme.md`. Se revisa que cada entrada de la bitácora tenga su lugar en el README.
- [x] Secciones *(2026-12-10)*:
    1. Qué es y para quién.
    2. La pregunta.
    3. Resultados principales en lenguaje claro, con los números de test.
    4. El mapa (enlace).
    5. Cómo funciona, fase por fase, en lenguaje natural.
    6. Cómo reproducirlo, paso a paso y con cómo saber si cada paso salió bien.
    7. Estructura del repositorio.
    8. Datos y licencias.
    9. Limitaciones.
    10. Uso de IA.
    11. Equipo.

### 15.3 Exposición de 10 minutos

- [x] **Diapositivas:** *(2026-12-11, 17:00: se agrega la 7, de los datos: las bases, el filtro, las variables, la tabla y la partición; son 15 y el guion dura 10:25.)* *(2026-12-11, 16:45: se agrega la 8, con la tabla de los cinco modelos y por qué gana el random forest; son 14 y el guion dura 9:55.)* *(2026-12-11: rehechas; 13 con la portada, interactivas, con el mapa en vivo dentro y el guion palabra por palabra en `reports/guion.pdf`.)* Unas 12, una idea por diapositiva, con el guion de la propuesta (§10.3). *(2026-12-09: guion en `reports/exposicion.md`, 12 diapositivas con su minuto, su figura y sus cifras como marcadores, y 20 preguntas probables. 2026-12-10: terminadas, con el backtest en la 7.)* Las figuras salen de `reports/figuras/`. Se exportan a `reports/diapositivas.pdf`.
- [x] Demo del mapa y la ficha, con el video de respaldo. *(2026-12-11: el mapa va en vivo en la diapositiva 11, que desde la v1.51 es la 12; sin internet queda una imagen fija.)*
- [x] **Tres ensayos cronometrados**, anotando el tiempo de cada uno. Si alguno pasa de 9:45, se recorta. *(2026-12-11: los hizo el equipo; los tiempos no se anotaron aquí.)*
- [x] Preparar 20 preguntas probables con su respuesta *(2026-12-10: 26, en `reports/exposicion.md`)*. Por ejemplo:
    - ¿Por qué no usar Google Maps?
    - ¿Y si la etiqueta está mal?
    - ¿Qué tan bueno es ese AUC?
    - ¿Por qué no redes neuronales?
    - ¿Qué pasó con el COVID?
    - ¿Por qué t\* sale apenas arriba de la tasa base, y qué significa para el cliente?
    - ¿Por qué la ubicación explica tanto (o tan poco)?

### 15.4 Congelamiento y verificación final

- [x] **Congelar el código en D − 3.** Desde ahí solo se corrigen errores. *(La fecha se supo el 2026-12-10 a las 21:58: se congela el 2026-12-11 a las 12:00. Lo que decide el modelo está congelado desde el tag `modelo-congelado`.)*
- [x] **Prueba de reproducibilidad.** Un integrante que no escribió el código toma una carpeta nueva y corre `git clone` y `just reproducir`. Después, `just comparar` debe terminar con «BIEN». *(Antes decía que `git status` no debía mostrar cambios; los modelos suman en paralelo y el último decimal se mueve, así que se comparan los números.)* *(2026-12-11: la IA lo comprobó en un clon limpio sin `.env`, en la misma máquina: 4 h 20 min y 104 de 105 tablas iguales; la otra era una fila de la sensibilidad del §14 que no era determinista, ya corregida. Ese mismo día el equipo siguió los pasos 1 a 5 del README en otra computadora: instalar, bajar los datos y correr las pruebas. Rehacer todo desde cero, el paso 6, solo se ha hecho en la máquina de desarrollo.)*
    - Las métricas deben coincidir con las del reporte, con una tolerancia de ±0.005 en el AUC.
    - Se anota cuánto tardó.
- [x] Revisar la checklist de la §16 completa. *(2026-12-10, auditoría final; v1.48)*
- [x] Tag `v1.0-entrega`, y subirlo. *(Marca el commit de `main` con la fusión del PR de la entrega.)*
- [ ] Entregar el link del repositorio, el PDF del reporte y las diapositivas. *(Alfredo, el 2026-12-11 antes de las 16:00; es posterior a esta versión.)*

**Salidas:** `reporte.pdf`, `README.md` final, `diapositivas.pdf`, el video de respaldo y el tag `v1.0-entrega`.

**Criterio de salida:** se entregó; la entrada final está en la bitácora y el tablero queda todo en ✅ (o ⏸ con su motivo).

---

## 16. Checklist final contra los requisitos del profesor

| Requisito | Evidencia | ✔ |
|---|---|---|
| F1: definición del problema (contexto y necesidad) | `01_negocio`, reporte §F1 | ✅ Reporte, Introducción y §1.1 |
| F1: objetivos (impacto esperado) | ΔVE en pesos y cota del impacto en el mercado (§8) | ✅ Reporte §1.2 y §1.3 |
| F1: criterios de éxito de negocio | N1–N3 y T0–T4 en `preregistro.md` §1, con su poder en §2 | ✅ Reporte §1.4; congelados con el tag `preregistro` |
| F2: fuentes (origen y cómo se obtuvieron) | `data/README.md`, `manifest.csv`, `00_datos` | ✅ Reporte §2.1 |
| F2: EDA (visualizaciones, estadística descriptiva, hallazgos) | `03_eda_calidad`, H1–H6 | ✅ `03_eda_calidad` §7; reporte §2.6, con medianas por clase y tipos de zona |
| F2: calidad (faltantes, ruido, inconsistencias) | Reporte de calidad y auditoría del enlace | ✅ Reporte §2.4 y §2.5 |
| F3: limpieza (nulos, valores atípicos) | §10.1 y `Pipeline` | ✅ Reporte de atípicos y `Pipeline` con imputación y recorte dentro de cada fold (`04_variables` §11 y §12); reporte §3.4 |
| F3: ingeniería de variables (nuevas variables, normalización, encoding) | §10.2 y `04_variables` | ✅ Las 53 variables del núcleo; log(1 + x), estandarización y one-hot en el `Pipeline`; reporte §3.2 y §3.4 |
| F3: selección justificada de variables | §10.4 | ✅ 37 de 54 (`04_variables` §14); reporte §3.5 |
| F4: selección justificada de algoritmos | §11.2–11.3, con la columna "por qué" | ✅ `05_modelado`; reporte §4.1 y §4.4 |
| F4: partición train/test | Bloques, bandas y test sellado | ✅ Test sellado (D22, `preregistro.md` §5 y §6); reporte §3.1 y §4.2 |
| F4: ajuste de hiperparámetros | Optuna con CV espacial | ✅ 100 pruebas por modelo de boosting (`05_modelado` §3.3); reporte §4.3 |
| F5: métricas detalladas (matriz de confusión, F1, etc.) | §12.2 | ✅ `06_evaluacion` §2; reporte §5.2 (matriz de confusión en pesos) y §5.3 (precision, recall, F1, PR-AUC y lift) |
| F5: ¿el modelo responde la pregunta de la F1? | §12.10 | ✅ Reporte §5.10 |
| F6: integración a producción | Mapa, ficha, ficha técnica y flujo productivo | ✅ Mapa público, ficha y ficha técnica; reporte §6.1 a §6.3 (cómo se integra, paso por paso) |
| F6: mantenimiento y monitoreo | PSI real, tabla de monitoreo y backtest | ✅ `09_monitoreo`; reporte §6.4 y §5.6 |
| Reporte de las 6 fases con interpretación de gráficas | `reporte.pdf` | ✅ 35 páginas, con portada, índice e introducción; cada figura con su lectura. Leído por el equipo |
| Código 100% reproducible en `.ipynb` en GitHub | `just reproducir` y la prueba de reproducibilidad (§15.4) | ✅ Los 13 notebooks desde cero en un clon limpio de la máquina de desarrollo, y los pasos 1 a 5 (entorno, datos y pruebas) en otra computadora (2026-12-11) |
| Código documentado | Docstrings, reglas `D` de ruff (también en las pruebas), notebooks con introducción y conclusiones | ✅ Todos los notebooks con introducción y conclusiones |
| Exposición de 10 minutos para audiencia ejecutiva | Ensayos cronometrados | 🟡 15 diapositivas, guion de 10:25, reparto, 27 respuestas y tres ensayos del equipo (sin las diapositivas 7 y 9, que se agregaron después). **El guion pasa del límite de 10 minutos por unos 25 segundos,** por decisión del equipo |
| Prácticas del curso: baseline, sin fugas, CV, test una vez, calibración, dinero, interpretación, ética, bitácora | §1.4, §11, §12 | ✅ Todas; el test se abrió una sola vez |
| Fuentes citadas: datos, cifras externas, métodos, software, normas y uso de IA | `FUENTES.md`, `referencias.bib`, sección Referencias del reporte | ✅ Referencias en APA 7 en el reporte; registro en `FUENTES.md` |

### 16.1 Lo que vimos en el curso y dónde lo usa el proyecto

Para el reporte y la exposición. Las rutas son de `notas_curso/`, la copia local de las notas del profesor.

| Tema del curso | Dónde está en las notas | Dónde lo usa el proyecto | Estado |
|---|---|---|---|
| "¿Cuánto dinero genera o ahorra el modelo?" y el valor para el negocio | `capitulos/01_ecosistema.md` | Fase 1: VE en pesos, t\*, ΔVE e impacto en el mercado (`01_negocio`) | ✅ |
| Privacidad: anonimización frente a seudonimización y minimización | `capitulos/01_ecosistema.md` | La razón social solo vive en memoria; `id_cifrado` con sal (seudonimización) en la auditoría (D20) | ✅ |
| CRISP-DM: fases iterativas, la preparación es el 60–80% del trabajo | `capitulos/03_crisp_dm.md` | La estructura del plan, del repositorio y del reporte | ✅ |
| Calidad de los datos (el caso Online Retail) | notebook `introduccion` | `03_eda_calidad` §1 a §6 | ✅ |
| Distancia haversine y mapas (el caso Ecobici) | notebook `eda_ecobici` | `geo.haversine_m`, `BallTree` en todas las variables por radio | ✅ |
| Fugas: una variable que no existiría al predecir (`solicitó_baja`) | `capitulos/02_intro_ml.md` | La regla de t0 (§1.4), la prueba de `test_variables.py`, la corrección de los 6,816 negocios posteriores a t0 y la auditoría de fugas (§10.3): la tabla por variable, las bajas de 2020 medidas y la alarma de AUC de cada variable sola | ✅ |
| Nunca elegir con el test; el test se usa una vez | notebook `intro_regresion` | Test sellado con candados (`particion.cargar_test`, D22) | ✅ |
| K-Means | `capitulos/02_intro_ml.md`, notebook `mall_customers_kmeans` | Los 60 bloques espaciales de la partición; las zonas K-Means [Nv2] | ✅ |
| Paradoja de Simpson | notebook `eda_palmer_penguins` | H6 en el EDA | ✅ |
| Bitácora de hipótesis, incluidas las que fallan | `tareas/` (tarea 01) | `bitacora/hipotesis.md`, H1 a H6 | ✅ |
| Umbral por matriz de costos; matriz de confusión como estado de resultados; curva de beneficio | `capitulos/02_intro_ml.md`, `capitulos/04_evaluacion_modelos.md` | t\* = (I − R)/(G + V5 − R) en la Fase 1; matriz en pesos y curva de beneficio en la Fase 5 | ✅ |
| ROC/AUC, PR-AUC, deciles, ganancia y lift | `capitulos/04_evaluacion_modelos.md` | T0 (AUC), el top 10% (N1) y la tabla de deciles (Fase 5) | ✅ |
| Baselines | `capitulos/04_evaluacion_modelos.md` | B0, B1, B1b [Nv2], B2a y B2b (Fase 4) | ✅ |
| Regularización L1/L2 y λ por CV; estandarizar | `capitulos/02_intro_ml.md`, notebook `intro_regresion` | Logística con `LogisticRegressionCV` dentro del `Pipeline` (Fase 4) y la ruta L1 de la selección de variables (`seleccion.ruta_l1`) | ✅ |
| Log-loss y calibración | `capitulos/02_intro_ml.md`, notebook `intro_clasificacion` | T1 (log-loss) y T3 (ECE); la regla de selección por log-loss y la calibración Platt o isotónica (Fase 4) | ✅ |
| Árboles, bosques y boosting; early stopping; Optuna con CV dentro del objetivo | `capitulos/05_arboles.qmd` a `07_boosting.qmd` | Modelos M1 a M4 con CV espacial, poda `ccp_alpha`, early stopping y Optuna (TPE) con la CV dentro del objetivo (Fase 4) | ✅ |
| Importancia por permutación frente a MDI | `capitulos/05_arboles.qmd`, notebook `arboles_cancer_seno` | Paso 3 de la selección de variables y la interpretación (Fase 5: permutación en test y en CV, con la MDI al lado) | ✅ |
| MLOps: monitoreo y deriva | `capitulos/03_crisp_dm.md` | PSI y tabla de monitoreo (Fase 6), versionado con tags y *release*, ensayo de punta a punta | ✅ PSI real con las entrantes 2020→2025 (`09_monitoreo`) |
| Double ML | `capitulos/09_elasticidades.qmd` | Efecto de una cadena cercana [Nv3] (Fase 7) | ✅ |
| Bootstrap | `capitulos/06_bosques.qmd` | Intervalos por bootstrap de bloques espaciales en el test y su calibración (05 §0: el percentil daba hasta 8.2% de falsos positivos; se usa el intervalo t) | ✅ Calibrado |
| Validación cruzada y no elegir con el test | `capitulos/02_intro_ml.md`, notebook `intro_regresion` | CV espacial por bloques con banda, CV anidada como segunda evidencia y test sellado con candados | ✅ |

---

## 17. Calendario, dependencias, esfuerzo y roles

### 17.1 Dependencias

```
F0 ──► G0 ──► F2 (sellar el test, variables DENUE v1, EDA) ──► F3 ──► F4 ──► F5 ──► F6 ──► F8
 │              ▲                                                         │
 └──► F1 ───────┘ (F1 corre en paralelo con G0;                           └──► F7 [Nv3]
                   sus criterios entran al preregistro)
Nv2 que cambian X o el modelo (cohorte B, afluencia): dentro de F3, antes de congelar el modelo en F4.
Nv2 que no los cambian (EDN, K-Means, ficha editable, backtest): en F5 y F6.
```

### 17.2 Esfuerzo y calendario

D es el día de la exposición (P3): **2026-12-11, 16:00**. El proyecto se hizo del 2026-12-07 al 2026-12-11; las fechas reales de cada fase están en el tablero. La tabla es la estimación original.

| Fase | Días-persona | Día objetivo (desde el inicio) | Fecha objetivo |
|---|---|---|---|
| F0 | 1.5 | 1 | — |
| G0 | 3.5 | 2–4 | |
| F1 | 1.5 | 2–4, en paralelo | |
| F2 | 2.5 | 5–6 | |
| F3 | 2.5 (+1 Nv2) | 7–8 | |
| F4 | 3 | 9–10 | |
| F5 | 2.5 (+1 Nv2) | 11 | |
| F6 | 2.5 (+1.5 Nv2) | 12–13 | |
| F7 | 2 (Nv3) | 13–14, en paralelo | |
| F8 | 3 | D − 3 a D − 1 | |
| **Total** | **22.5 de Nv1; 26 con Nv2; 28 con Nv3** | **Ruta crítica: unos 14 días hábiles** | |

La ruta crítica es F0 → G0 → F2 → F3 → F4 → F5 → F6 → F8. Con cuatro personas en paralelo, el resto cabe dentro de ese tiempo.

### 17.3 Roles

Si el equipo tiene menos de cuatro personas, se fusiona R1 con R2 y R3 con R4. La asignación de nombres es P2.

| Rol | Responsable de |
|---|---|
| R1: datos y enlace | F0 (datos), G0, F2 (calidad, sellado, EDA), y en F3 el Censo y la movilidad; cohorte B [Nv2] |
| R2: variables y modelos | F0 (entorno), variables del DENUE (F2), F3 (competencia, demanda, selección, pipeline, malla), F4, la parte técnica de F5, y F7 junto con R3 |
| R3: negocio y evaluación | F1, baselines (F4), finanzas, sensibilidad, el paper contra la realidad, EDN [Nv2], ética, K-Means de zonas [Nv2] y F7 junto con R2 |
| R4: producto y comunicación | F6 (mapa, ficha, ficha técnica, monitoreo), reporte, README, diapositivas y ensayos |
| Todos | Auditoría del Gate 0, revisión de PR, bitácora |

---

## 18. Riesgos detectados en la verificación y en la revisión

Se suman a los de la propuesta (§12).

| Riesgo | Mitigación |
|---|---|
| Los nombres genéricos inflan la lista de cadenas | `nombres_genericos.csv` y agrupación por razón social (§7.2) |
| El 42% de los enlaces por `id` cambia de nombre: puede ser otro negocio en el mismo local | Estrato E2 de la auditoría y la regla de "posible reemplazo" (§7.3–7.4) |
| La edición 2010 no tiene `id` ni `fecha_alta`, y usa SCIAN 2007 | La cohorte B se define con la `fecha_alta` de 2015; su historia de la zona usa solo el total de establecimientos |
| La URL de la edición vigente cambia con cada publicación | Checksum en el manifest y URL fechada de respaldo |
| Las ediciones intermedias casi no dan de baja negocios pequeños | El despliegue usa la edición censal más reciente (05/2025); 11/2026 solo para monitoreo y sensibilidad (D8) |
| Truncamiento: no vemos a las que abrieron y cerraron antes de 2019 | Se declara la población real (§7.1) y el VE es una cota superior o se ajusta (§8.2) |
| El excedente de los micronegocios incluye el trabajo del dueño | Imputación con H020A (§8.2) |
| **t\* (≈ 0.53) muy cerca de la tasa base (0.476 provisional):** la conclusión "¿conviene abrir?" depende de los supuestos | Sensibilidad como resultado central (§12.3); la conclusión se reporta en rangos |
| Poco poder estadístico en test (unas 63 cafeterías en el top 10%) | Efecto mínimo detectable y lectura de "no concluyente" fijados de antemano; evidencia de la CV como respaldo (§8.3) |
| Solo 12 bloques de test, así que los intervalos son anchos | Se reportan también los intervalos de la CV, y se dice explícitamente |
| La banda de exclusión puede dejar poco entrenamiento en el centro | Regla de respaldo de 500 m (§9.1 y §11.1) |
| Un mapa de unos 14 mil hexágonos puede ser pesado | Solo zonas urbanas, una sola capa, canvas y 5 decimales (§13.2) |
| Derechos del paper (IEEE) | Se cita con su DOI y no se sube el PDF |
| Términos de uso de Google | Auditoría manual, sin automatizar |
| Puede que el CE 2024 no esté con el detalle necesario | Base CE 2019 actualizada con el INPC |
| Las estaciones no traen fecha de apertura | Tabla manual con su fuente y una prueba automática de fuga |
| El archivo de estaciones de SEMOVI llega hasta 2023 | Se declara como limitación del mapa; una estación abierta en 2024 o 2025 no se cuenta |
| La malla incluye zonas sin cafeterías, que el modelo no vio | Comparación con el entrenamiento (`04_variables` §13.3) y dominio de aplicabilidad en la Fase 6 |
| La edición de t0 (11/2020) ya no trae los negocios que salieron del directorio en 2020: información posterior a t0 | Medida en la §10.3: devolverlos cambia el AUC de cada variable en 0.005 como mucho |
| El INEGI corrige clases entre ediciones (clubes de nutrición en la 722515 de 11/2019) | Se usa la clasificación corregida de 11/2020; la cohorte también (§7.1, §9.3) |
| Datos personales | `con_pii=False`, `id` cifrado en la auditoría, solo agregados de resolución 8 con al menos 10 casos |
| Cifras sin fuente o citas mal hechas | Regla 12 de la §1.4, registro en `FUENTES.md`, pandoc con `--fail-if-warnings` y revisión cruzada |

---

## 19. Registro de cambios (incluidas las diferencias con la propuesta)

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-12-08 | v1.0: versión inicial del plan | Se adopta la propuesta v2; los datos se verificaron (§4) y se incorporan las respuestas del equipo (D1–D6) |
| 2026-12-08 | v1.1: correcciones de una revisión completa del plan (43 hallazgos, todos atendidos) | Revisión independiente pedida por el equipo |
| 2026-12-11 | v1.52: **Nueva diapositiva 7, a petición de Alfredo:** de qué bases salen los datos, cómo se filtran, cómo se calculan las variables, la tabla de cafeterías y su partición por zonas (barra a escala, `diapositivas._particion`). La del random forest pasa a ser la 9. **Diferencia con el plan (§15.3, 10 minutos sin pasarse):** Alfredo eligió no recortar nada, sabiendo que el guion queda en 10:25, unos 25 segundos por encima del límite. El cronómetro se pone rojo a los 10:00. Reparto: Alfredo 6–11, Jorge 12–15 | Presentación |
| 2026-12-11 | v1.51: **Nueva diapositiva 8, a petición de Alfredo:** la tabla de los cinco modelos (log-loss y AUC de la CV espacial) y por qué gana el random forest. Ninguna otra diapositiva cambia su texto, por decisión de Alfredo; la nueva se explica en 25 s. **Diferencia con lo planeado:** el guion pasa de 9:30 a 9:55 y el margen contra el límite de 10 minutos baja de 30 a 5 segundos. Reparto: Alfredo 6–10, Jorge 11–14. Pregunta 27 en el guion | Presentación |
| 2026-12-11 | v1.50: **Cierre de las Fases 0 y 8 y versión de entrega** (tag `v1.0-entrega`). No cambia ningún análisis, código ni resultado. El equipo informó que leyó los textos, ensayó tres veces, grabó el video y siguió los pasos 1 a 5 del README en otra computadora. **Diferencia con el plan (§15.4):** la prueba en otra computadora llega hasta las pruebas automáticas (paso 5); rehacer los 13 notebooks (paso 6, unas 4 horas y media) solo se hizo en un clon limpio de la máquina de desarrollo | Entrega del 2026-12-11 a las 16:00 |
| 2026-12-11 | v1.49: **Entregables en su formato final, a petición de Alfredo.** No cambia ningún análisis ni resultado. **Reporte:** portada con el logo del ITAM, índice con páginas, introducción con el contexto, texto justificado y continuo, figuras y tablas numeradas y mencionadas en el texto, cierre de cada fase para el negocio, glosario y anexos (35 páginas). Las claves internas (D21, Nv2) salen del texto y los criterios se nombran con palabras. **Presentación:** 13 diapositivas con la misma identidad, en una página interactiva (`docs/presentacion.html`) con gráficas propias y el mapa en vivo, y en PDF. **Nuevos:** guion palabra por palabra (`guion.pdf`, 9:30) y el proyecto en palabras simples (`explicacion.pdf`, 9 páginas). **Reparto:** Valentina 1–5, Alfredo 6–9 y Jorge 10–13. **Corrección:** «casi siempre en mercados y plazas» pasa a «dos de cada tres» (68.5%) |
| 2026-12-10 | v1.48: **Auditoría final antes de la entrega.** No cambia la etiqueta, las variables, el modelo, los criterios ni los resultados del test. **Reproducibilidad:** `just datos` baja las 18 fuentes por omisión (antes 13, y `just verificar` fallaba en un clon limpio); una descarga que no da el SHA-256 del manifest es error; `just modelos` baja los modelos congelados; `just notebooks` incluye `05b`; el `04` se puede volver a correr (`archivos.escribir_o_verificar` acepta diferencias de redondeo en las importancias, de 6 × 10⁻¹⁷, y exige idéntico lo que entra); la clave de los estudios de Optuna depende solo del código que decide el modelo (`modelado.codigo_decisivo`), que es idéntico al del tag `modelo-congelado`; `just comparar` dice si una corrida nueva da los mismos resultados. Del `04` al `10` se volvieron a correr el 2026-12-11: ningún resultado cambió (la mayor diferencia relativa es de 10⁻¹²). Después se rehízo todo desde un clon limpio: salió igual salvo una fila de la sensibilidad del Double ML, que no era determinista y se corrigió (θ con RF: de −0.0921 a −0.0923, §14). **Reporte:** matriz de confusión en pesos, precision, recall, F1, PR-AUC y lift; limpieza y transformación; hiperparámetros; medianas por clase; tipos de zona; el contexto y la necesidad (§1.1); cómo se integra en producción y cómo se vigila la degradación (§6.3 y §6.4). **Notebooks:** lecturas y conclusiones del `02`, lectura de la selección en el `04` y textos viejos. **Ficha técnica:** intervalos t, como el reporte. **Mapa y ficha:** el cuadro cabe en la pantalla; `just ficha` tarda 10 segundos desde la segunda vez y no guarda razón social. **Documentos:** README con los pasos para cualquier computadora, casillas de este plan, `data/README.md`, `FUENTES.md` y `PENDIENTES.md`. Nota fechada en el preregistro |
| 2026-12-10 | v1.47: **Mapa y ficha legibles:** las razones salen en lenguaje claro ("a favor" o "en contra") y, en el mapa, solo las del lugar: el subtipo y el tamaño son iguales en todos los hexágonos y no ayudan a comparar. Las probabilidades, las decisiones y los valores esperados son los mismos. Fecha de entrega: 2026-12-11, 16:00 |
| 2026-12-10 | v1.46: **Fase 3 cerrada:** Jorge D. Lafarga revisó la tabla de fugas, sin dudas, después de abrir el test; se declara en el reporte §3.1, como pedía D26. Integrantes en la portada, el README y las diapositivas (P2); no se asignaron los roles R1–R4. Exposición repartida |
| 2026-12-10 | v1.45: **Test abierto una sola vez** (18:13) y Fases 5, 6 y 7 cerradas. **Lo que difiere del plan:** (1) `06` §8.1, estabilidad de T0 y N1, agregada después de ver el resultado y marcada como exploratoria: T0 se cumple con 64 de 100 semillas y N1 con las 100; (2) no se calcula el ajuste por truncamiento; (3) el mapa trae leyenda, un aviso sobre mercados y plazas, y fondo limpio si se abre como archivo, porque OpenStreetMap lo bloquea; (4) las diapositivas se generan desde HTML con las cifras de las tablas (`diapositivas.py`); (5) `en_plaza_o_mercado` no se evaluó antes de congelar (#20) y se declara; (6) el test se abrió sin la revisión de fugas de otra persona (#32) |
| 2026-12-10 | v1.44: **Fase 4 cerrada.** El `05` corrió completo (208 min): gana M3 (random forest) a menos de un error estándar de M4b; CV anidada con AUC 0.577 y ΔVE₁₀ +90,925 pesos (T0 y N1 con el límite t); SHA-256 en el preregistro §13 (PR #26). `dist_indep` es la variable que más pesa y no es fuga: la mueve compartir el punto en mercados y plazas; se agrega el `06` §6.1 (`eda.punto_compartido`) para que esas cifras salgan de una tabla. Reporte: F4 y limitaciones. Ensayo completo antes de abrir el test: 16 de 16 pasos |
| 2026-12-10 | v1.43: **Robustez programada** en el `06`: la cohorte completa (§5.1, `robustez.py`, con candado: solo con el test abierto, y en el ensayo con etiqueta al azar) y "251 y más" con 500 (`variables.personal_500`). **Ficha:** `--inversion` y `--utilidad`, y la ficha técnica en HTML (`docs/ficha_tecnica.html`). **Reporte:** la sensibilidad de t\* (§1.2). Pruebas nuevas: `test_ensayo`, `test_robustez` | F5 y F6 |
| 2026-12-10 | v1.42: **Tag `preregistro`** en `main` (PR #25 fusionado); notebook 05 lanzado a las 13:41, desacoplado de la sesión de Claude Code. **Ensayo completo** con los pasos nuevos: 16 de 16, AUC al azar de 0.49 a 0.51. **Double ML:** etapa de diseño sin la etiqueta (el recorte de [0.05, 0.95] quita 70%) y sensibilidad [0.01, 0.99]. **Reporte:** §2.3 a §3.4 redactadas; `reporte.N_FILAS` para contar filas. Fase 3 lista salvo la revisión de fugas (#32) | F3, F4 y F7 |
| 2026-12-10 | v1.41: **SCIAN verificado** con las tablas comparativas del INEGI: la 722515 no cambia en 2013, 2018 ni 2023; en 2007 está repartida entre la 722110 y la 722219; las familias de demanda no cruzan fronteras. Tres referencias nuevas | F0 |
| 2026-12-10 | v1.40: **EDA guiado por hipótesis** (`03` §7, `eda.py`), solo con el entrenamiento y la etiqueta congelada: ninguna diferencia de H1, H2, H3, H4 o H6 excluye el 0 con el bootstrap por bloques; H1 en forma de U. **Fase 2 cerrada.** El ensayo devuelve a pendiente lo congelado en su copia (`preregistro.reiniciar`) | F2 |
| 2026-12-10 | v1.39: **Modelo B congelado** (`05b_modelo_b`): 26 de 53 variables, gana M4a (AUC 0.58 en la CV de B); SHA-256 en el preregistro §12 antes de abrir el test. `preregistro.estado()` muestra el hash del modelo B | Nv2 |
| 2026-12-10 | v1.38: **Validación externa con el EDN [Nv2]** (`edn.py`, `04b` §4 preliminar y `06` §11 final): cohortes anualizadas con su horizonte real (14.8% B, 16.8% entrenamiento de A) contra el EDN 2023 (9.1%), el EDN 2021 de la CDMX y la esperanza de vida de los negocios; en el rango esperado. Nueva referencia `inegi_edn2023` | F5 |
| 2026-12-10 | v1.37: **Zonas K-Means [Nv2]** (`zonas.py`, `07_zonas`): K = 4 por silueta; cierre por zona con IC; zonas en la malla, en los popups y en la ficha. **Double ML [Nv3] programado** (`causal.py`, `10_dml_cadenas`): `dml()` del capítulo 9 con folds y error estándar por bloque, traslape, placebo y sensibilidad. **Ficha por línea de comando** (`just ficha LAT LON`). **Backtest:** evaluación en toda A programada en el `06` §10 (`backtest.evaluar_en_a`, `cambio_importancia`); el modelo B se entrena en el `05b`. El ensayo corre 04b, 05b, 07 y 10 | F5, F6 y F7 |
| 2026-12-10 | v1.36: **Selección de variables con la etiqueta congelada** (`04_variables` §14, 54 candidatas con la afluencia): **entran 37**; la afluencia no entra (la L1 la deja en cero y su permutación no mejora el log-loss). Lista y SHA-256 congelados en el preregistro §7. X del test reconstruida sin abrir etiquetas (690 × 54). **Cohorte B** armada (`04b_cohorte_b`, `backtest.py`): 2,616 cafeterías, 46.8% sobrevive; H2 descriptiva sin diferencia de pendiente. Línea del SHA-256 del modelo B en el preregistro §12 | Fase 3 y Nv2 |
| 2026-12-10 | v1.35: **Cohorte B [Nv2]** (D27, aprobada): 2,616 entrantes; etiqueta `y_id` contra 11/2019; Censo 2010 con polígonos del Marco 2020 de la misma clave; cierre de 2014 de la Línea 12. **Backtest preregistrado** en el preregistro §12 antes de entrenar. `cohortes.embudo_cohorte_b`, `matriz.contexto_b`, `censo.leer_ageb(2010)` | Fase 3 y Nv2 |
| 2026-12-10 | v1.34: **Afluencia del Metro [Nv2]** (D25, `afluencia.py`, `just afluencia`): 2014 y 2019 del STC validados contra sus totales, 2024 del portal; 163 de 163 estaciones emparejadas; la variable `afluencia_metro` (54 variables) y el baseline descriptivo B1b. D26: tag `preregistro` sin la revisión de #32. §16.1 al día con lo programado y lo que se agregó (bootstrap, CV) | Fase 3 y Nv2 |
| 2026-12-10 | v1.33: **Se hacen los tres niveles** (P3). Nuevo orden: afluencia del Metro y cohorte B antes de congelar variables y modelo (§1.1); la selección con la etiqueta congelada se repite con la afluencia | Fases 3 a 7 |
| 2026-12-10 | v1.32: **D24 aprobada** por el equipo, antes de abrir el test. **Sal de la auditoría publicada** (D20) en `data/manual/auditoria_sal.txt`; `auditoria.sal()` la usa si no hay `.env`. El tag `preregistro` se pone sin la revisión de la tabla de fugas por un compañero (#32), por decisión de Alfredo; queda declarada como pendiente | Gate 0 y Fase 3 |
| 2026-12-10 | v1.31: **Gate 0 aprobado.** Con las 240 respuestas (sin desacuerdos: manda la revisión 1), la condición 1 se cumple con `y_id`: precision y recall de cerró 0.945 y 0.953, de sobrevivió 0.944 y 0.935; ningún límite inferior debajo de 0.85 (D17). Por la regla preregistrada (mayor F1 de cerró; en empate, la más simple) la etiqueta es `y_id`, congelada en el preregistro. Regla de posible reemplazo: "cierre" por empate, aunque en la mitad que mide acertó 1 de 9. Plan B (`y_sitio`) coincide en 96.0% con lo visto en el sitio. T4: mínimo sí, meta (≥ 0.95) no | Gate 0 |
| 2026-12-10 | v1.30: **Revisión 2 de la auditoría importada y congelada** (40 de 40, persona externa). Se corrige el importador, que reescribía los años como `2020.0` al volver a guardar | Gate 0 |
| 2026-12-10 | v1.29: **Revisión 1 de la auditoría importada y congelada** (200 de 200, tres integrantes). Se declaran sus salvedades en la §7.4: los años de imagen son los de las ediciones (2020 y 2025) y no los de captura; no hay notas; 66 respuestas se actualizaron el 2026-12-10. El Gate 0 espera la decisión sobre la revisión 2 | Gate 0 |
| 2026-12-09 | v1.28: **Esqueleto del reporte final y guion de la exposición** (PR #22). `cafes.reporte`: cada número es un marcador que se llena con las tablas; en borrador lo que falta sale resaltado y `just pdf --final` falla. `cafes.pdf`: la conversión común a la propuesta y al reporte (el HTML de la propuesta sale idéntico). `reports/reporte.md` con las 6 fases (F1 a F3 redactadas) y `reports/exposicion.md` con 12 diapositivas y 20 preguntas. Se quita una fila vieja y repetida de `monitoreo.py` en la tabla de módulos | Fase 8 |
| 2026-12-09 | v1.27: **Calibración del bootstrap por bloques (PENDIENTES #43, notebook 05 §0).** Antes de correrla se fijó y subió la regla. Con 400 tests falsos de 12 bloques del entrenamiento y scores sin señal, el percentil 5 decía "hay señal" hasta 8.2% de las veces (no cumple) y el límite t, hasta 6.5% (cumple: el mayor límite inferior de su IC fue 0.043). T0 y N1 se deciden con el límite t, y por coherencia los IC que deciden la meta de N3, la de T1, T2 y H5 son t (`criterios.intervalo_t`). Los percentiles se siguen reportando | Fases 5 y 6 |
| 2026-12-09 | v1.26: **Revisión independiente del PR #20** (subagente) y sus correcciones: H5 en el test; la CV anidada repite la selección de variables; Optuna y la caché con la huella del experimento; el modelo de despliegue con la banda; el candado exige la apertura registrada; el 05 en un clon limpio; el ensayo con banda y con `--modelos`. Preregistro §1, §7, §8 y §11 precisados antes de ver la etiqueta. D24 con (10) y (11) | Fases 3 a 6 |
| 2026-12-09 | v1.25: **Fases 4 a 6 listas para correr al congelar la etiqueta.** Pasos 2 y 3 de la selección en `04` §14; notebooks `05_modelado`, `06_evaluacion`, `08_despliegue` y `09_monitoreo`; módulos `preregistro.py`, `modelado.py`, `criterios.py`, `mapa.py`, `ficha.py`, `monitoreo.py` y `ensayo.py`; recetas `just congelar`, `just evaluar-test` (con `registro_test.csv`) y `just ensayo`. **Ensayo de punta a punta** con etiquetas al azar en una copia aislada. El PSI de las entrantes 11/2020 → 05/2025 ya tiene valores reales (`delta_estab_500` pide acción). D24 (precisiones de implementación, por aprobar) | Fases 3 a 6 |
| 2026-12-09 | v1.24: **malla H3 del despliegue** (§10.6, `malla.py`, `matriz.contexto_despliegue()`, `04_variables` §13): 8,828 celdas con la información al 2025-05-31. **Estaciones en cualquier fecha** (`movilidad.abiertas_en`) con los cierres temporales del tramo poniente de la Línea 1 (`cierres_temporales.csv`, con fuentes). **Cinco nombres genéricos** que contaban como cadena en 05/2025 (y dos de ellos en 2015) pasan a `nombres_genericos.csv`; la cohorte sellada no cambia y la X del test se reescribió. `aperturas_estaciones.csv` queda como borrador reemplazado. Se corrigió la tabla de fuentes, que no incluía `estaciones_sin_anio.csv` | Fase 3 |
| 2026-12-09 | v1.23: **D23 aprobada** (la regla de la tabla final de la selección: sale una variable solo si la L1 y la permutación coinciden). La revisión 2 de la auditoría la hará una persona fuera del equipo, sin cambiar el protocolo (§7.4). En la práctica no se entrenó con la etiqueta provisional que permitía la D22: el código se probó solo con etiquetas al azar, y nada corre con la real hasta que el Gate 0 la escriba en el preregistro | Decisión del equipo |
| 2026-12-09 | v1.22: **código de la Fase 4** (`baselines.py`, `modelos.py`, `evaluacion.py`, `etiqueta.py`) y de los **pasos 2 y 3 de la selección**, con sus reglas escritas en `preregistro.md` §7 y §8 antes de entrenar. Probado con datos de juguete y con la X real y una etiqueta al azar. La etiqueta congelada se lee de `preregistro.md` §3 | Fase 4 |
| 2026-12-09 | v1.21: **variables casi repetidas** (§10.4, paso 1: Spearman, salen 3 y entran 50), **atípicos** (§10.1, `atipicos.csv`) y **`Pipeline`** (§10.5, `pipeline.py`), con el mapa de calor de correlaciones. Precisiones: el r es el de Spearman, "la más interpretable" es la que usa una hipótesis o un baseline, y el indicador de faltante va en su propia rama | Fase 3 |
| 2026-12-09 | v1.20: **auditoría de fugas** (§10.3, `fugas.py`, `04_variables` §9, `auditoria_fugas.csv`): ninguna variable enciende la alarma; las bajas de 2020, el registro propio y las estaciones dudosas cambian el AUC en milésimas. `matriz.construir` arma la X completa con el mismo código para el entrenamiento y el test; `sellar_variables()` escribe la X del test sin mostrarla (`just sellar-variables`) y `cargar_x_test()` la guarda con el mismo candado. Hallazgo de calidad: clubes de nutrición en la 722515 de 11/2019 (§9.3). Se quitaron dos filas viejas y duplicadas de la tabla de módulos | Fase 3 |
| 2026-12-09 | v1.19: **Fase 3 empezada.** Variables del Censo (`censo.py`) y de movilidad (`movilidad.py`) en `04_variables`: 53 variables del núcleo. Estaciones abiertas en t0 con el `AÑO` oficial de SEMOVI y `data/manual/estaciones_sin_anio.csv`, con fuentes verificadas. §16 al día y §16.1 nueva (temas del curso y dónde se usan). `geo.a_metros` en lugar de `particion.a_metros` | Fase 3 |
| 2026-12-09 | v1.18: variables del DENUE, primera versión (`variables.py`, notebook `04_variables`) y diccionario de datos. **Regla nueva de §10.2:** nada posterior a la fecha t0; la edición 11/2020 trae 6,816 negocios que entraron en 2020, y se quitan antes de marcar cadenas. Las familias de demanda usan prefijos amplios del SCIAN y absorben los cambios del SCIAN 2023 de 05/2025. `just notebooks`: 02, 01, 00, sellar, 04 y 03 | Fase 2 |
| 2026-12-09 | v1.17: Fase 2, fuentes y calidad (§9.2 y §9.3): `calidad.py`, notebooks `00_datos` y `03_eda_calidad` (secciones 1 a 6; el EDA espera la etiqueta congelada). Hallazgos: el punto del Pacífico de 11/2020, los puntos compartidos, los duplicados en mercados y el **SCIAN 2023 parcial en 05/2025**, aunque el diccionario diga 2018. `just notebooks` corre 02, 01, 00, sellar y 03 | Fase 2 |
| 2026-12-09 | v1.16: **D22 y test sellado** antes de terminar la auditoría: la regla del test se exige con las cuatro etiquetas candidatas. Test de 690 cafeterías (20.6%, semilla 2028), banda de 1 km y entrenamiento de 2,261. La Fase 2 empieza con el Gate 0 abierto. Receta `just sellar` (también en `just reproducir`) | Aprobación de D22 |
| 2026-12-09 | v1.15: `particion.py` programado y probado (8 pruebas, con distancias comprobadas par por par), sin correrlo con datos: la elección del test espera la etiqueta congelada. `preregistro.md` §13 tiene la línea del SHA-256 que lee `cargar_test()`. `GroupKFold` usa `shuffle=True` con la `SEMILLA` | Preparación de la Fase 2 |
| 2026-12-09 | v1.14: **la decisión del Gate 0 queda programada antes de ver respuestas** (`auditoria.decidir_gate0`): kappa, desacuerdos y resoluciones, regla de posible reemplazo (en empate, "cierre"), métricas, etiqueta principal y condición 1. Ensayada con respuestas inventadas sobre la muestra real: corre en unos 20 s. Hallazgo de calidad: 866 de las 3,345 cafeterías de la cohorte A (25.9%) comparten el punto exacto con 3 o más negocios del DENUE (puntos aproximados, muchos en mercados o plazas); se revisa en la Fase 2 | Preparación del Gate 0 |
| 2026-12-09 | v1.13 (cont.): la hoja de auditoría agrega la dirección del DENUE 11/2020 y la marca de mercado o plaza (`denue.direcciones()`); 55 de los 200 puntos comparten coordenadas exactas con 3 o más negocios, señal de un punto aproximado. Se corrige el notebook `02`, que con la sal llamaba a `auditoria.escribir_o_verificar` (movida a `archivos` en la Fase 1), y `just nb` deja de guardar marcas de hora | Revisión de la hoja antes de auditar |
| 2026-12-09 | v1.13: auditoría lista para hacerse. `hoja_auditoria.py` y las recetas `auditoria-excel` y `auditoria-importar`: un Excel por revisión, porque en la hoja anterior la segunda revisión de un caso quedaba junto a la primera y no habría sido independiente. Se corrige la tabla de columnas de la §7.4, que todavía ponía estrato y etiquetas en el archivo de respuestas (contra la auditoría ciega) | Preparación de la auditoría |
| 2026-12-08 | v1.12: **Fase 1 cerrada.** INPC de la API del INEGI (serie 910392; módulo `inpc.py`, receta `just inpc`), comprobado contra los boletines 7/25 y 004/19; el notebook `01` queda en pesos de 2024 (deflactor 1.3504). Nuevo módulo `archivos.py` (`escribir_o_verificar`, que ahora usan la auditoría y el INPC) y `config.variable_entorno()` | Cierre de la Fase 1 |
| 2026-12-08 | v1.11: revisión de coherencia de todo el repositorio. La propuesta pasa a v2.3 (criterios y `just reproducir`), como pide la regla del encabezado del plan. Se cambian las menciones a `just todo` por `just reproducir`, se corrige `CAFES_NIVEL` (1, 2 o 3), y se aclara dónde se anotan las decisiones de la IA (§1.4.5). Se actualizan las tablas de módulos y pruebas, el checklist de la §16 y los avances que citaban ramas y PR cerrados. La sal se describe igual en todos los archivos (D20) | Pedido del equipo: que todo sea coherente con el plan |
| 2026-12-08 | v1.10: criterios. D18 cambia: N2 se mide con los escenarios desfavorables de la tasa y el horizonte (la versión con la malla era imposible de cumplir) y la malla queda descriptiva. D19 confirmada. D21 (antes P6): T0, N1 unilateral, CV espacial anidada (§11.1) y tabla de lectura; el backtest B → A es la primera prioridad de Nv2. Simulación de poder en `finanzas.simular_poder` y en el notebook `01` §7.1 | Revisión de D18 y D19, y decisión de P6 por el equipo |
| 2026-12-08 | v1.9: reproducibilidad. `just notebooks` y `just reproducir`; el notebook `02` ya no regenera la auditoría sin la sal; tablas deterministas en los notebooks; docstrings en todo el código y en las pruebas. Verificado en un clon limpio, sin `.env`: mismas tablas y misma cohorte (mismo SHA-256). D20 (la sal se publica al cerrar el Gate 0) y P6 (poder de N1). El PR #4 llevó a `main` el Gate 0 y la Fase 1 antes de sus cierres | El equipo pidió código documentado y 100% replicable (requisito del profesor) |
| 2026-12-08 | v1.8: Fase 1 en curso. `finanzas.py` lee el CE 2019 y reproduce π, I y t\*; notebook `01`; preregistro §1, §2, §9 y §10; D18 (malla logarítmica) y D19 (CE 2019 como base). La supervivencia base de la §4.3, la §8.2, la §12.3 y la §18 pasa a 0.476 (Gate 0, provisional). Las fechas que decían 2026-12-09 se corrigen a 2026-12-08: se había usado la fecha UTC | Avance de la Fase 1, pedido por el equipo |
| 2026-12-08 | v1.7: el equipo delega a la IA tres decisiones: las cadenas dudosas (no son cadena), P4 (D17: estimación puntual, con IC y sensibilidad) y la configuración del repo (solo squash, borrado de ramas, Pages). Se agrega `PENDIENTES.md`. La cohorte A queda en 3,345 | Decisión del equipo |
| 2026-12-08 | v1.6: Gate 0 en curso. Se agregan el enlace, las etiquetas, la muestra de auditoría y el notebook `02`. Cuatro desviaciones, decididas antes de auditar (§7): genéricos por vocabulario, auditoría ciega con dos archivos, equivalencias de `estado_real` e `id_cifrado` de 16 caracteres | Resultados del enlace con los datos reales |
| 2026-12-08 | v1.5: D16 cambia (la IA hace los commits y los PR; una persona fusiona). Se registra el PR #1 y se corrige `LICENSE` para que GitHub la reconozca como MIT | Decisión del equipo |
| 2026-12-08 | v1.4: Fase 0, primera parte. Se agregan el entorno, `descarga.py`, `denue.py` (con sus pruebas), `data/README.md`, el manifest, las tablas manuales, las plantillas y la licencia MIT (D15). Se agrega D16 (commits). Hallazgos de calidad nuevos en `data/README.md` | Avance de la Fase 0 |
| 2026-12-08 | v1.3: el equipo fija la tasa base en 10% real (P5 → D4) y crea el repositorio público (P1 → D6). Cambian la §4.3 (G ≈ $690 mil, t\* ≈ 0.53), la §8.2, la §5.4, la §12.3 y los riesgos. La Fase 0 empieza | Decisión del equipo |
| 2026-12-08 | v1.2: fuentes y citas. Se agregan `FUENTES.md`, `referencias.bib` y `estilos/apa.csl`, la regla 12 de la §1.4 y la decisión pendiente P5. Se corrige la fecha de la Línea 7 del Metrobús (2018, no 2021) | El equipo pidió citar correctamente toda cifra externa; la verificación encontró dos errores y una tasa sin fuente |

**Diferencias con la propuesta v2.** La columna "En la propuesta" indica si la propuesta se actualizó o si el cambio vive solo en el plan.

| # | Tema | Propuesta v2 | Plan | En la propuesta |
|---|---|---|---|---|
| 1 | Edición de t0 de A | "DENUE 2020, falta confirmar el mes" | 11/2020, confirmado por sus metadatos | Actualizada |
| 2 | Ediciones 2010 y 2015 | "07/2010" y "01/2015" | "2010" y "2015" (archivo del 25/02/2015), como las nombra el INEGI | Actualizada |
| 3 | Ediciones adicionales | — | 11/2024, 05/2026 y 11/2026 para robustez y monitoreo | Actualizada |
| 4 | Edición del despliegue | Sin especificar | 05/2025, la censal más reciente (D8) | Actualizada |
| 5 | Entrantes de B | `fecha_alta` posterior a 2010-07, o no estar en 2010 | Solo `fecha_alta` posterior a JULIO 2010, porque 2010 no tiene `id` | Actualizada |
| 6 | Entrantes de A | `fecha_alta` posterior a 2015 | 2016-01 a 2019-11; las de 2020 se reportan aparte | Actualizada |
| 7 | Enlace por CLEE | Por `id` y por CLEE | Solo por `id`; la CLEE no existe en 11/2020 | Actualizada |
| 8 | Tasa de descuento | 12% anual (8% a 20%) | 10% real (4% a 15%), en pesos constantes y con fuentes (D4) | Actualizada |
| 9 | Resolución H3 | 8 | 9 para calificar y para el mapa, 8 para el resumen | Actualizada |
| 10 | Decisiones pendientes (§13 de la propuesta) | Abiertas | Resueltas en D1–D7; nuevas pendientes P1–P6 (quedan abiertas P2 y P3) | Actualizada |
| 11 | Orden de los notebooks | 02 EDA, 03 enlace | 02 enlace, 03 EDA (D13) | Actualizada |
| 12 | Alcaldía | Codificación por objetivo | One-hot (D12) | Solo plan |
| 13 | Auditoría | 100 "sobrevivió" y 100 "cerró" | Cuatro estratos (60/40/20/80) más 40 dobles | Solo plan |
| 14 | `y_sitio` | Radio r\* | Radio de unos 70 m (p90), solo unidades fijas | Solo plan |
| 15 | Población residente | % de 15 a 29 años | `p18a24_500`: el Censo por AGEB no publica el grupo de 15 a 29 | Solo plan |
| 16 | Densidad | Variable aparte | `pob_500` ya es la densidad | Solo plan |
| 17 | Criterio N2 | ΔVE > 0 en la malla (I, G) | VE_top 10 > 0 con la tasa desfavorable (mínimo) y con el horizonte corto (meta) (D18). ΔVE no depende de I, así que el criterio original no medía nada; la versión intermedia (VE_top 10 > 0 en 80% de la malla) era imposible de cumplir | Actualizada (v2.3) |
| 18 | Criterio T2 | AUC > B1 y B2 | AUC > B1, B2a y B2b, con IC pareados | Actualizada (v2.3) |
| 19 | Fórmulas financieras | Sin valor residual | Agrega V5 y p_n = p^(n/5) en la sensibilidad del horizonte | Solo plan |
| 20 | Trabajo no pagado | No se trataba | Se imputa con H020A | Solo plan |
| 21 | Modelo de despliegue | Implícito | Reentrenado con toda A (D14) | Solo plan |
| 22 | Condiciones de los niveles | Nv2 si quedan 10 días o más; Nv3 si se termina antes de D − 4 | Se conservan los tres niveles (D2) | Solo plan |
| 23 | Monitoreo | PSI entre el entrenamiento y cada edición nueva | PSI real contra las entrantes de 2020 a 2025; las ediciones intermedias solo para calidad del dato | Solo plan |
| 24 | DML | PLR con LightGBM | `dml()` del capítulo 9 con error estándar agrupado, propensión con clasificador, traslape y controles previos al tratamiento | Solo plan |
| 25 | Etiquetas de nivel | "Nivel 2" y "Nivel 3" | Nv1, Nv2 y Nv3, para no confundirlas con los criterios N1–N3 | Solo plan |
| 26 | Ejemplo de estación posterior a t0 | "La Línea 7 del Metrobús abrió en 2021" (falso) | La Línea 7 empezó a operar el 28/02/2018; para la cohorte A el ejemplo es la ampliación de la Línea 5 (2021-05-03) | Actualizada |
| 27 | Norma de la CLEE | "Norma Técnica del Registro Estadístico Nacional de Empresas" | "Norma Técnica para la incorporación y actualización de información en el Registro Estadístico de Negocios de México" (DOF 27/08/2019) | Actualizada |
| 28 | Citas | Lista de URL al final | APA 7 dentro del texto, generada desde `referencias.bib` | Actualizada (v2.2) |
| 29 | Criterios de éxito | N1–N3 y T1–T4 | Se agrega T0 (el modelo ordena mejor que el azar, con todo el test); N1 es unilateral; la CV espacial anidada es la segunda fuente de evidencia; N2 cambia (fila 17). Ver D18 y D21 | Actualizada (v2.3) |

---

## 20. Glosario

| Término | Qué significa aquí |
|---|---|
| **AGEB** | Área geoestadística básica: la unidad territorial del INEGI con la que se publica el Censo por zona (unas cuantas manzanas) |
| **APA 7** | El estilo de citas de la American Psychological Association, 7.ª edición, que usamos en el reporte y la propuesta |
| **AHP** | Analytic Hierarchy Process. Un método para fijar pesos a mano comparando criterios por pares; es el que usa el paper |
| **Banda de exclusión** | El margen (1 km, o 500 m de respaldo) que separa el entrenamiento de la validación o del test |
| **Bloque espacial** | Una zona de la ciudad que va completa a entrenamiento o completa a test, para no hacer trampa con vecinos |
| **Calibración** | Que cuando el modelo dice 70%, de verdad sobrevivan unas 7 de cada 10 |
| **CLEE** | Clave Estadística Empresarial: la clave del INEGI para cada establecimiento; aparece en el DENUE desde 11/2024 |
| **Cohorte** | El grupo de cafeterías nuevas que seguimos. A: 2019→2024. B: 2014→2019 |
| **D** | El día de la exposición |
| **DENUE** | El directorio del INEGI con todos los negocios del país: nombre, ubicación, actividad y tamaño |
| **Dominio de aplicabilidad** | Las zonas donde el modelo tiene datos para opinar; fuera de ellas no damos score |
| **Double ML (DML)** | Un método para estimar causa y efecto usando modelos de machine learning para controlar las demás variables |
| **ECE** | Error de calibración esperado: la diferencia promedio entre la probabilidad que da el modelo y lo que pasa de verdad |
| **EDN** | Estudio sobre la Demografía de los Negocios (INEGI): cuántos negocios nacen y mueren |
| **Edición** | Cada versión publicada del DENUE. Las que incorporan un Censo Económico son las más completas |
| **Enlace** | Reconocer al mismo negocio en dos ediciones distintas |
| **Entrante** | Una cafetería que está en una edición y no estaba en la censal anterior |
| **Etiqueta** | La respuesta que el modelo aprende: si la cafetería siguió abierta (1) o cerró (0) |
| **FA** | Factor de anualidad: convierte una utilidad anual en su valor presente de n años |
| **Fuga (leakage)** | Usar sin querer información que no existiría al decidir. Hace que el modelo parezca mejor de lo que es |
| **G** | El valor presente de 5 años de utilidad si la cafetería sobrevive |
| **H3** | Una malla de hexágonos que cubre la ciudad; la resolución 9 tiene hexágonos de unos 350–400 m de ancho |
| **I** | La inversión inicial para abrir |
| **Independiente** | Una cafetería que no pertenece a una cadena (§7.2) |
| **Kappa de Cohen** | Mide qué tanto coinciden dos revisores más allá de lo que coincidirían por azar |
| **LFPDPPP** | Ley Federal de Protección de Datos Personales en Posesión de los Particulares |
| **MDI y permutación** | Dos formas de medir la importancia de una variable: la MDI sale de cómo se construyen los árboles; la permutación mide cuánto empeora el modelo si se revuelve esa variable |
| **OOB** | *Out-of-bag*: el error de un Random Forest medido con los datos que cada árbol no vio |
| **OOF** | *Out-of-fold*: las predicciones de la CV para datos que el modelo de ese fold no vio |
| **p, p̄** | La probabilidad de sobrevivir 5 años en un punto; p̄ es su promedio en un grupo |
| **PDP e ICE** | Gráficas que muestran cómo cambia la predicción al mover una variable: en promedio (PDP) y caso por caso (ICE) |
| **Posible reemplazo** | Un negocio que conserva el `id` pero con otro nombre y otra razón social: quizá es otro negocio en el mismo local |
| **Preregistro** | Escribir los criterios de éxito **antes** de ver los resultados, con una fecha verificable en git |
| **PSI** | Índice de estabilidad de la población: mide qué tanto cambiaron los datos entre dos fechas |
| **π** | La utilidad económica anual de una cafetería, ya descontado el trabajo no pagado del dueño |
| **R** | Lo que recupera quien cierra |
| **r\*** | La distancia máxima para considerar que un negocio sigue "en el mismo lugar"; se mide con los datos (120 m para la cohorte A) |
| **s\*** | La similitud mínima de nombre para considerar que es el mismo negocio (85 sobre 100) |
| **SCIAN** | Sistema de Clasificación Industrial de América del Norte. La clase 722515 es "cafeterías, fuentes de sodas, neverías, refresquerías y similares" |
| **Semifijo** | Un puesto que no es un local establecido |
| **t0** | El momento de la decisión. Todo lo que el modelo usa debe existir en ese momento |
| **t\*** | La probabilidad mínima de sobrevivir a partir de la cual conviene abrir |
| **Test sellado** | Datos guardados que solo se usan una vez, al final, para medir con honestidad |
| **V5** | Lo que conserva al año 5 quien sobrevive (equipo y local); la base es 0 |
| **VE y ΔVE** | El valor esperado de abrir en un punto, en pesos; ΔVE es cuánto gana el inversionista por elegir con el modelo en lugar de al azar |
