# ¿Dónde sobrevive una cafetería nueva en la CDMX?

## Reporte final del proyecto, con la metodología CRISP-DM

Minería de Datos · ITAM 2026 · Prof. Saúl Caballero · Equipo: _(pendiente, PENDIENTES #3)_ · Repositorio: <https://github.com/maip-fred/Proyecto_CafeteriasML> · Todos los números de este documento se llenan desde `reports/tablas/` (`just pdf`); los resaltados como ⟦así⟧ todavía no existen porque dependen de la etiqueta congelada o del test, que sigue sellado.

<!-- TOC -->

## Resumen ejecutivo

> **Pendiente:** se escribe al final, en una página, cuando estén los resultados del test. Debe responder, para un inversionista:
>
> 1. **¿Sirve el modelo?** La lectura preregistrada (T0, N1 y la CV anidada): {{ criterio.t0 }} en T0 y {{ criterio.n1 }} en N1, con un AUC de {{ test.auc }}.
> 2. **¿Cuánto vale?** El ΔVE del top 10% contra elegir sin modelo: {{ test.dve10 }} por inversionista, con un límite inferior de {{ test.dve10_limite_t }}.
> 3. **¿Le gana a la intuición y al paper?** N3, T2 y H5: {{ criterio.n3 }}, {{ criterio.t2 }} y {{ criterio.h5 }}.
> 4. **¿Qué recomendamos?** Cómo usar el mapa y la ficha, y con qué límites.

## 1. Fase 1: Entendimiento del negocio

### 1.1 Cliente, decisión y pregunta

- **Cliente:** una persona o un grupo pequeño que va a invertir en abrir **una** cafetería independiente en la CDMX, de 0 a 10 personas. No es una cadena (D1).
- **Decisión:** entre las ubicaciones posibles, ¿dónde abrir? Y, para una ubicación concreta, ¿conviene abrir ahí?
- **Pregunta:** *si abro una cafetería independiente en este punto de la CDMX, ¿qué probabilidad tengo de seguir abierto cinco años después, cuánto vale eso en pesos y por qué?*

### 1.2 Cuánto vale elegir bien

Con los Censos Económicos 2019 [@inegi_ce2019], pasados a pesos de 2024 con el INPC [@inegi_inpc], una cafetería de hasta 10 personas gana unos {{ negocio.pi }} al año y abrirla cuesta unos {{ negocio.inversion }} (elaboración propia; `01_negocio`, `supuestos_financieros.csv`). Con una tasa real de {{ negocio.r }} y cinco años, el valor presente de su utilidad es de {{ negocio.g }}.

- **El umbral para abrir** es t\* = (I − R)/(G + V5 − R) = **{{ negocio.t_estrella }}**: solo conviene abrir donde la probabilidad de seguir abierta cinco años supera ese valor.
- **Con la etiqueta provisional, la supervivencia promedio queda por debajo de t\*.** Abrir en un punto al azar no conviene en promedio; el valor está en encontrar los puntos que sí. Se confirma con la etiqueta congelada.
- **El valor del modelo** es lo que mejora la elección: ΔVE = (p̄ del top 10% − p̄ sin modelo) × (G + V5 − R). Si el modelo sube 10 puntos la supervivencia del top 10%, cada inversionista gana en promedio {{ negocio.dve_meta }}; con unas {{ negocio.aperturas }} aperturas al año, el impacto en la ciudad tiene como cota superior {{ negocio.impacto_meta }} al año.

![El umbral de decisión t\* y su sensibilidad a los supuestos. Fuente: elaboración propia con datos de INEGI, Censos Económicos 2019.](figuras/negocio_tornado.png)

> **Pendiente:** el párrafo de interpretación de la figura (qué supuesto mueve más a t\* y qué significa para el cliente).

### 1.3 Criterios de éxito, fijados antes de abrir el test

Los criterios están en `preregistro.md`, en un commit fechado antes de abrir el test [@nosek2018prereg]. Se miden con bootstrap por bloques espaciales del test [@efron1994bootstrap].

| # | Criterio mínimo | Meta |
|---|---|---|
| T0 | El modelo ordena mejor que el azar: AUC > 0.5 con un IC unilateral al 95% que excluye 0.5 | — |
| N1 | ΔVE del top 10% > 0, con un IC unilateral al 95% que excluye el 0 | Cierre del top 10% ≤ 0.8 × el cierre del test |
| N2 | Abrir en el top 10% conviene aun con una tasa de 15% real | También con un horizonte de 3 años |
| N3 | VE del top 10% del modelo mayor que el de la regla del inversionista (B1) y el de las dos réplicas del paper (B2a, B2b) | IC de la diferencia con B1 que excluye el 0 |
| T1 | Log-loss menor que el de la tasa base (B0) | IC de la diferencia que excluye el 0 |
| T2 | AUC mayor que el de B1, B2a y B2b, con cada IC pareado que excluye el 0 | — |
| T3 | ECE ≤ 0.05 | ECE ≤ 0.03 |
| T4 | Precision y recall de la etiqueta ≥ 0.90 en la auditoría | ≥ 0.95 |

**Poder.** Con el test planeado de {{ negocio.mde_n }} cafeterías (el real tiene {{ particion.test }}), el top 10% son pocas y N1 solo detecta con 80% de poder una mejora de {{ negocio.mde_n1 }} (una de 10 puntos se detectaría con poder de {{ negocio.poder_meta }}). Por eso T0 usa todo el test y la CV espacial anidada es una segunda fuente de evidencia, con una tabla de lectura fijada de antemano (D21).

**Calibración de los intervalos (elaboración propia, `05_modelado` §0).** Con solo 12 bloques de test, el bootstrap percentil puede ser optimista. Antes de abrir el test simulamos tests falsos con scores sin ninguna relación con la etiqueta: el percentil 5 decía "hay señal" hasta {{ calibracion.percentil_max }} de las veces, en lugar de 5%. Por una regla escrita antes de correr la simulación, T0 y N1 se deciden con el límite t, que sí está calibrado, y los demás intervalos que deciden un criterio también son t.

### 1.4 El paper de referencia y por qué no responde nuestra pregunta

@nguyen2025 recomiendan ubicaciones de cafeterías en Ho Chi Minh City. Su "éxito" es parecerse a donde se instalan las cadenas, reportan un R² de 0.9906 en test sin validación espacial, fijan los pesos a mano y evalúan sus recomendaciones con su propio score. Nosotros usamos una etiqueta real (si la cafetería nueva sigue abierta cinco años después), validamos por bloques espaciales y evaluamos en pesos. Replicamos su criterio de éxito en dos baselines, B2a (su score AHP) y B2b (un modelo de "aquí hay una cadena"), para medir qué tan bien predicen la supervivencia real (hipótesis H5).

## 2. Fase 2: Entendimiento de los datos

### 2.1 Fuentes

| Fuente | Para qué | Cita |
|---|---|---|
| DENUE del INEGI, ediciones 2015, 11/2020, 11/2024, 05/2025 y 11/2026 | La cohorte, la etiqueta, la competencia y la demanda | [@inegi_denue_2015; @inegi_denue_2020_11; @inegi_denue_2024_11; @inegi_denue_2025_05; @inegi_denue_2026_11] |
| Censo de Población y Vivienda 2020 por AGEB | Población residente, escolaridad y vivienda | [@inegi_cpv2020_ageb] |
| Censos Económicos 2019 | Utilidad, inversión y valor residual | [@inegi_ce2019] |
| Estaciones del Metro y del Metrobús | Movilidad | [@semovi_metro; @semovi_metrobus] |
| INPC | Pasar todo a pesos de 2024 | [@inegi_inpc] |

Todas son públicas y se descargan con `just datos`; los términos de uso están en `FUENTES.md` [@inegi_terminos].

### 2.2 La cohorte A: cafeterías independientes nuevas

La unidad de análisis es una cafetería independiente que **acaba de abrir**, porque la decisión del cliente es abrir una nueva. La cohorte A son las que aparecen en el DENUE 11/2020 y no estaban en el de 2015, con fecha de alta de 2016 a 2019. El momento de la decisión, t0, es el 31 de diciembre de 2019: todo lo que usa el modelo existe en ese momento.

| Paso | Filtro | Quedan |
|---|---|---|
| 1 | Clase 722515 en el DENUE 11/2020 | {{ cohorte.clase }} |
| 2 | Unidad fija (sin semifijos) | {{ cohorte.fijas }} |
| 3 | Coordenadas dentro de la CDMX | {{ cohorte.en_cdmx }} |
| 4 | No es cadena | {{ cohorte.sin_cadenas }} |
| 5 | Entrante: no estaba en el DENUE 2015 | {{ cohorte.entrantes }} |
| 6 | Fecha de alta entre 2016-01 y 2019-11 | **{{ cohorte.n }}** |

Fuente: elaboración propia con datos de INEGI, DENUE 2015 y 11/2020 (`02_enlace_etiqueta`, `gate0_embudo.csv`).

### 2.3 La etiqueta: ¿sigue abierta cinco años después?

Cada cafetería de 11/2020 se busca en el DENUE 05/2025 [@inegi_denue_2025_05]. Ningún algoritmo vio Street View: se comparan dos directorios del INEGI.

1. **Por su clave (`id`)**, a {{ etiqueta.r_estrella }} o menos de donde estaba. El radio r\* es el percentil 95 del desplazamiento de los pares que coinciden en nombre o razón social.
2. **Rescate por nombre:** si la clave desapareció, un negocio nuevo cercano con nombre muy parecido [@rapidfuzz2026] o la misma razón social.
3. **Posibles reemplazos:** la clave sigue, pero con otro nombre y otra razón social. La auditoría decide si cuentan como supervivencia o como cierre.

| Etiqueta candidata | Qué mide | Cierre |
|---|---|---|
| `y_id` | Solo la clave | {{ etiqueta.cierre_y_id }} |
| `y_enlace_rs` | Clave y rescate; posible reemplazo = sobrevive | {{ etiqueta.cierre_rs }} |
| `y_enlace_rc` | Clave y rescate; posible reemplazo = cierra | {{ etiqueta.cierre_rc }} |
| `y_sitio` | Hay alguna cafetería a 70 m o menos (plan B) | {{ etiqueta.cierre_sitio }} |

**Robustez:** medida contra las ediciones 11/2024 y 11/2026 en lugar de 05/2025, `y_enlace_rs` coincide en {{ robustez.rs_2024 }} y {{ robustez.rs_2026 }} de los casos.

![Desplazamiento y similitud de nombre de los pares enlazados por clave. Fuente: elaboración propia con datos de INEGI, DENUE 11/2020 y 05/2025.](figuras/gate0_desplazamiento_similitud.png)

> **Pendiente:** la interpretación de la figura.

### 2.4 Auditoría manual y Gate 0

Como la etiqueta sale de un directorio, puede heredar sus errores (negocios cerrados que siguen listados, claves que cambian). Por eso se auditaron a mano, en Street View y a ciegas, 200 cafeterías estratificadas, más 40 con una segunda revisión independiente [@cohen1960kappa]. Los estratos sobremuestrean los casos donde el algoritmo más se puede equivocar:

| Estrato | Qué es | En la cohorte |
|---|---|---|
| E1 | Enlazó por clave con nombre parecido o la misma razón social | {{ estrato.e1 }} |
| E2a | Posible reemplazo | {{ estrato.e2a }} |
| E2b | Enlazó por clave con nombre poco parecido | {{ estrato.e2b }} |
| E3 | Rescatada por nombre | {{ estrato.e3 }} |
| E4 | Sin enlace: cierre aparente | {{ estrato.e4 }} |

**Gate 0, condición 1** (precision y recall de las cuatro cifras ≥ 0.90): {{ gate0.condicion1 }}.

> **Pendiente de la auditoría:** precision y recall ponderados con su IC y sus cotas, el kappa entre revisiones, la regla de los posibles reemplazos, la etiqueta que se congela y la interpretación.

### 2.5 Calidad de los datos

> **Pendiente:** el resumen de `03_eda_calidad` (duplicados, puntos aproximados, vacíos, fuera de la CDMX, fechas de alta por edición), con la figura `calidad_fecha_alta.png` y su interpretación.

### 2.6 Análisis exploratorio guiado por hipótesis

> **Pendiente (PENDIENTES #26, usa la etiqueta congelada):** las hipótesis H1 a H6 de `bitacora/hipotesis.md`, cada una con su figura, su prueba y lo que encontramos.

## 3. Fase 3: Preparación de los datos

### 3.1 Todo se mide en t0

Cada variable se calcula con lo que existía el 31 de diciembre de 2019: el DENUE 11/2020 sin las altas posteriores, las estaciones abiertas a esa fecha y el Censo 2020. Una auditoría de fugas revisó cada variable: de dónde sale, si existe en t0, si está disponible hoy para el despliegue y si cambia al quitar los negocios posteriores a t0 (`auditoria_fugas.csv`).

### 3.2 Variables

> **Pendiente:** la tabla de las familias (competencia, cadenas, demanda, residentes, movilidad, historia, geografía y del establecimiento), con el diccionario completo como anexo (`diccionario.csv`), y la figura `variables_correlaciones.png` con su interpretación.

### 3.3 Partición espacial

Las cafeterías cercanas comparten entorno, así que una partición al azar daría un error optimista [@roberts2017cv]. La ciudad se divide en bloques; el test son bloques completos, sellados desde el principio (D22), con una banda de exclusión de {{ particion.banda_m }} alrededor:

- **Entrenamiento:** {{ particion.train }} cafeterías.
- **Test:** {{ particion.test }} cafeterías ({{ particion.fraccion_test }} de la cohorte), sellado hasta congelar el modelo.
- **Banda:** {{ particion.banda }} cafeterías que no entran ni al entrenamiento ni al test; solo se usan en el modelo de despliegue.

### 3.4 Selección de variables

> **Pendiente:** paso 1 (correlación, hecho), pasos 2 y 3 (L1 y permutación, al congelar la etiqueta), y la lista final de {{ modelo.n_variables }} variables.

### 3.5 Pipeline reproducible

La imputación, la winsorización y la estandarización aprenden solo del entrenamiento, dentro de un `Pipeline` de scikit-learn [@pedregosa2011sklearn], y en la CV cada fold aprende las suyas.

## 4. Fase 4: Modelado

> **Pendiente (al congelar la etiqueta):** los baselines B0 a B2b, los modelos M1 a M4b, la CV espacial, Optuna [@akiba2019optuna], la calibración, el modelo elegido ({{ modelo.elegido }}, calibrado con {{ modelo.calibrador }}) y la CV anidada (AUC {{ cv.auc }}, límite t {{ cv.auc_limite_t }}; ΔVE_10 {{ cv.dve10 }}, límite t {{ cv.dve10_limite_t }}).

## 5. Fase 5: Evaluación

> **Pendiente (al abrir el test):**
>
> - **Métricas técnicas:** AUC {{ test.auc }} (IC percentil {{ test.auc_inf }} a {{ test.auc_sup }}; límite t {{ test.auc_limite_t }}), log-loss {{ test.log_loss }}, ECE {{ test.ece }}, confusión, deciles y lift.
> - **Evaluación financiera:** supervivencia del test {{ test.supervivencia }} contra {{ test.p_top10 }} en el top 10%; ΔVE_10 {{ test.dve10 }}; estado de resultados, curva de beneficio y tornado.
> - **Criterios:** T0 {{ criterio.t0 }}, N1 {{ criterio.n1 }}, N2 {{ criterio.n2 }}, N3 {{ criterio.n3 }}, T1 {{ criterio.t1 }}, T2 {{ criterio.t2 }}, H5 {{ criterio.h5 }}, T3 {{ criterio.t3 }}, T4 {{ criterio.t4 }}.
> - **El paper contra la realidad**, la interpretación (SHAP [@lundberg2017shap], permutación, dependencia parcial), la ética y la validación de negocio: ¿responde la pregunta de la Fase 1?

## 6. Fase 6: Despliegue

> **Pendiente (al abrir el test):** el mapa de la CDMX en hexágonos con la probabilidad y el VE, la ficha de una ubicación, el dominio de aplicabilidad [@meyer2021aoa], el monitoreo con PSI [@yurdakul2018psi] y el plan de reentrenamiento con cada edición del DENUE. La ficha técnica del modelo está en `model_card.md` [@mitchell2019modelcards].

## 7. Limitaciones

> **Pendiente:** la validez de la etiqueta (auditoría), los 12 bloques del test, el poder de N1, los supuestos financieros del CE 2019, la cohorte de 2016 a 2019 y el COVID.

## 8. Conclusiones y recomendaciones

> **Pendiente:** orientadas al negocio, con la respuesta a la pregunta de la Fase 1.

## Anexos

- Diccionario de datos: `reports/tablas/diccionario.csv`.
- Auditoría del enlace: `data/manual/auditoria_*.csv`, con la sal publicada al cerrar el Gate 0.
- Preregistro: `preregistro.md`.
- Bitácora de hipótesis: `bitacora/hipotesis.md`.
- Ficha técnica del modelo: `model_card.md`.
- Uso de IA: `bitacora/uso_ia.md` [@anthropic2026claude].

## Referencias

::: {#refs}
:::
