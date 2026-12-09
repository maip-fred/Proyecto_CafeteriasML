# Propuesta de proyecto final (v2)

## ¿Dónde sobrevive una cafetería nueva en la CDMX?

Recomendación de ubicación entrenada con la supervivencia real de las cafeterías que abrieron (DENUE, INEGI), evaluada en pesos · Minería de Datos · ITAM 2026 · Prof. Saúl Caballero · Versión 2.3, 8 de diciembre de 2026: datos verificados, fuentes citadas (APA 7) y criterios de éxito ajustados antes de ver el conjunto de prueba · Sustituye al borrador del 7 de diciembre · El plan operativo detallado está en `PLAN.md` y las reglas de citas en `FUENTES.md`

> **La idea en una frase.** Construir un sistema que le diga a quien va a abrir una cafetería independiente en la CDMX dónde tiene más probabilidad de seguir abierta cinco años después. Lo entrenamos con lo que de verdad les pasó a las cafeterías que abrieron entre dos Censos Económicos, lo evaluamos en pesos y lo comparamos contra el método de un paper publicado y contra la intuición de un inversionista.

> **Lo que cambió respecto al borrador.**
>
> 1. Entrenamos con cafeterías **que acaban de abrir**, no con todas las existentes, porque la decisión es abrir una nueva.
> 2. La etiqueta sale de un protocolo de enlace auditado, con precision y recall medidos.
> 3. Hay una regla estricta de "todo se mide en t0" y la validación es por bloques espaciales con banda de exclusión.
> 4. La evaluación financiera se plantea como elección entre sitios, con supuestos tomados de los Censos Económicos.
> 5. Los criterios de éxito tienen números y se fijan antes de abrir el conjunto de prueba.
> 6. El alcance queda cerrado en tres niveles, con puntos de decisión.
>
> La lista completa está en la sección 14.

> **Actualización 2.1: los datos ya están verificados.** Descargamos del INEGI las ediciones del DENUE de la CDMX que usamos. El INEGI publica 26, de 2010 a 11/2026 [@inegi_descarga_masiva]. Las cifras de abajo son elaboración propia con esas ediciones y con los Censos Económicos 2019 [@inegi_denue_2015; @inegi_denue_2020_11; @inegi_denue_2025_05; @inegi_ce2019].
>
> - La cohorte A tiene unas 3,100 cafeterías independientes nuevas.
> - Su cierre aparente es de cerca de 49%.
> - El `id` de cada negocio se conserva entre ediciones.
> - Con las cifras del CE 2019, el umbral para abrir sale cerca de 0.53, apenas arriba de la supervivencia base (≈ 0.51).
>
> El detalle está en `PLAN.md`, secciones 3 y 4.

<!-- TOC -->

## 1. Fase 1: Entendimiento del negocio

### 1.1 Cliente, decisión y pregunta

- **Cliente:** una persona o un grupo pequeño que va a invertir en abrir **una** cafetería independiente en la CDMX. No es una cadena.
- **Decisión:** entre las ubicaciones posibles, ¿dónde abrir? Y, para una ubicación concreta, ¿conviene abrir ahí?
- **Pregunta que el proyecto debe responder:** *si abro una cafetería independiente en este punto de la CDMX, ¿qué probabilidad tengo de seguir abierto cinco años después, cuánto vale eso en pesos y por qué?*
- **Por qué importa:** abrir y cerrar significa perder la inversión, y elegir mal entre dos zonas cuesta dinero aunque ninguna sea un desastre. Hoy la decisión se toma con intuición ("donde hay oficinas", "donde pasa mucha gente") o con métodos como el del paper, que miden otra cosa.

### 1.2 Impacto esperado (objetivo del proyecto)

El modelo vale lo que mejora la elección del inversionista frente a elegir sin modelo:

`ΔVE por inversionista = (p̄ del top 10% recomendado − p̄ sin modelo) × (G − R)`

- **p̄:** tasa de supervivencia a cinco años.
- **G:** valor presente de las utilidades de cinco años si la cafetería sobrevive.
- **R:** lo que se recupera si cierra.

El detalle está en la sección 6.2. El impacto en el mercado tiene como cota superior `aperturas por año en la CDMX × ΔVE`.

**Meta:**

- Que el top 10% de ubicaciones recomendadas tenga al menos **20% menos cierres**, en términos relativos, que la tasa base.
- Que el ΔVE sea positivo, con un intervalo de confianza que excluya el cero.

> **Ejemplo con números hipotéticos**, solo para ilustrar la fórmula; los valores reales salen del SAIC en esta fase. Supongamos I = $600 mil, G = $1.8 millones y R = 0, con supervivencia base de 55% y supervivencia del top 10% de 66%. Entonces el umbral es t\* = I/G = 0.33 y ΔVE = 0.11 × $1.8 M ≈ **$198 mil por inversionista**. En este ejemplo los cierres bajan de 45% a 34%, es decir, 24% menos en términos relativos.
>
> **Con las cifras preliminares reales**, calculadas por nosotros con los Censos Económicos 2019 [@inegi_ce2019] (`PLAN.md` §4.3), el umbral sale cerca de **0.53**, apenas por encima de la supervivencia base (≈ 0.51). En promedio, abrir en un punto cualquiera no conviene, y el valor del modelo está en encontrar los puntos que sí. Por eso el análisis de sensibilidad es un resultado central.

### 1.3 Criterios de éxito (se fijan antes de abrir el conjunto de prueba)

Los criterios se registran en `preregistro.md` con un commit fechado **antes** de evaluar en test [@nosek2018prereg]. Los intervalos de confianza son al 95%, por bootstrap sobre bloques espaciales, y unilaterales en T0 y N1, porque la hipótesis es que el modelo es mejor que el azar.

| # | Tipo | Criterio mínimo | Meta |
|---|---|---|---|
| T0 | Minería | El modelo ordena mejor que el azar: AUC > 0.5, con IC que excluye 0.5, usando todo el conjunto de prueba | — |
| N1 | Negocio | ΔVE del top 10% contra elegir sin modelo > 0, con IC que excluye el 0, en el escenario base | Al menos 20% menos cierres relativos en el top 10% |
| N2 | Negocio | Abrir en el top 10% conviene (VE > 0) aun con una tasa de 15% real | Y también con un horizonte de 3 años |
| N3 | Negocio | VE del top 10% del modelo mayor que el de la regla del inversionista (B1) y el de las dos réplicas del paper (B2a y B2b) | IC de la diferencia con B1 que excluye el 0 |
| T1 | Minería | Log-loss menor que el de la tasa base (B0) | IC de la diferencia que excluye el 0 |
| T2 | Minería | AUC mayor que el de B1, B2a y B2b, con IC pareado de cada diferencia que excluye el 0 | — |
| T3 | Minería | Calibración: ECE ≤ 0.05 | ECE ≤ 0.03 |
| T4 | Minería | Precision y recall del enlace en la auditoría ≥ 90% | ≥ 95% |

Con unas 670 cafeterías de prueba, el top 10% son solo unas 67, y N1 tiene poco poder estadístico. Por eso se agregó T0, que usa todo el conjunto de prueba. Además, una validación cruzada espacial anidada en el entrenamiento da una segunda evidencia, con una tabla de lectura fijada de antemano (`PLAN.md` D21).

Si N1 o T2 no se cumplen, el proyecto **no fracasa**. El hallazgo pasa a ser "la ubicación explica poco de la supervivencia; lo que importa es X", y se reporta así (sección 6.7).

### 1.4 Situación, supuestos y restricciones

- Todos los datos son públicos (INEGI y Gobierno de la CDMX), no tienen costo y se pueden usar citando la fuente [@inegi_terminos; @semovi_metro].
- La inversión y la utilidad no vienen en el DENUE. Se estiman con los Censos Económicos [@inegi_ce2019; @inegi_saic_ce2024] y se someten a un análisis de sensibilidad.
- Restricción de tiempo: la entrega y la exposición son el día del examen final. La fecha está por confirmar; el calendario vive en `PLAN.md` §17.

## 2. El paper de referencia y por qué no responde nuestra pregunta

@nguyen2025 recomiendan ubicaciones para cafeterías en Ho Chi Minh City. Combinan K-Means, XGBoost, pesos AHP y *dual annealing* sobre una malla de 1,724 puntos, con 560 cafeterías de cadena y 5,905 independientes. Leímos el texto completo: todo lo que aparece en esta tabla está verificado contra el PDF, y los números de página de la tabla son los de ese artículo en las actas.

| Aspecto | Qué hace el paper | Por qué es un problema | Qué hacemos nosotros |
|---|---|---|---|
| Etiqueta | Define "éxito" como parecerse a los 560 sitios de cadenas, que trata como "muestras positivas validadas" (p. 168). Los propios autores admiten que esto introduce sesgo (p. 171). | Aprende **dónde se instalan las cadenas**, no dónde sobrevive un negocio. Los 5,905 independientes solo se usan para contar competencia. | Usamos una etiqueta real: ¿la cafetería nueva sigue abierta cinco años después? |
| Desempeño | Reporta R² = 0.9906 en test (Tabla II, p. 171). El 89.1% de la importancia está en variables derivadas de los clusters; solo la pertenencia al cluster 2 pesa 39.1%. | La variable objetivo no está definida formalmente y se construye con las mismas variables que la explican. Un R² de 0.99 en un problema de ubicación comercial es una señal de alarma, no de éxito. | Baselines honestos, intervalos de confianza y desconfianza ante resultados casi perfectos. |
| Validación | Usa GridSearchCV con 3 folds y CV con 5 folds (pp. 170–171), sin agrupación espacial declarada. Los puntos de la malla están a unos 1.1 km y las variables se miden en un radio de 1 km (p. 168). | Los puntos vecinos comparten casi la misma información, así que el error de validación sale optimista: hay fuga espacial. | CV por bloques espaciales, con una banda de exclusión de 1 km entre train y test. |
| Distancias | Usa distancia euclidiana sobre grados de latitud y longitud (ec. 1, p. 169). | A 10.8° N el error es pequeño (unos 2%), pero es mala práctica. En la CDMX, a 19.4° N, la distorsión este–oeste sería de unos 6% (cálculo propio: 1 − cos de la latitud). | Distancia haversine con `BallTree`, como en el notebook de EcoBici del curso [@caballero2026]. |
| Pesos a mano | Fija a mano la matriz AHP (POI 41.6%, densidad 26.2%; Tabla I y Fig. 1, p. 169), los pesos por cluster (p. 170) y el score final `F = 0.3·ML + 0.25·A + 0.2·S + 0.15·D + 0.1·P` (ec. 8, p. 170). | Son decisiones subjetivas que nunca se validan contra un resultado real. | Los pesos salen de los datos; los del paper solo se usan como baseline. |
| Evaluación de las recomendaciones | Compara su top 10 contra un muestreo aleatorio **usando su propio score** y reporta +140% (Tabla III, p. 171). | Es circular: el score se evalúa a sí mismo. | Evaluamos contra la supervivencia real, fuera de muestra y fuera de tiempo. |
| Demografía | Mide la densidad por distrito: 24 distritos en toda la ciudad (p. 168). | Todos los puntos de un distrito comparten el mismo valor. | Usamos el Censo 2020 por AGEB: 2,433 AGEB urbanas en la CDMX [cálculo propio con datos de @inegi_cpv2020_ageb]. |
| Dinero | No hace ninguna evaluación financiera. | No responde "¿cuánto vale el modelo?". | La matriz de confusión como estado de resultados, el valor esperado y la sensibilidad. |

**Cómo replicamos el paper sin replicar su optimizador.** Replicar completos el AHP y el dual annealing cuesta mucho y no aporta a nuestra pregunta. Replicamos lo que importa, que es su **criterio de éxito**, en dos versiones:

- **B2a, el score AHP del paper.** Es la suma ponderada de las cinco variables base estandarizadas, con los pesos de su Tabla I.
    - Al recalcular el vector propio obtuvimos POI 41.9%, densidad 26.3%, precio 16.0%, cadenas 9.7% e independientes 6.2%. El paper reporta 41.6% y 26.2% para las dos primeras; la diferencia viene del método de cálculo.
    - Los signos siguen el texto: el precio entra inverso y la competencia como penalización (p. 170).
    - El precio de la vivienda se sustituye por un indicador socioeconómico del Censo por AGEB, y lo declaramos.
- **B2b, la etiqueta del paper.** Es un modelo que predice "aquí hay una cadena" con las mismas familias de variables, sin los conteos de cadenas. Su probabilidad sirve como score de "parecerse a donde se ponen las cadenas".

Después medimos qué tan bien predicen B2a y B2b la **supervivencia real** de las independientes nuevas (AUC, lift y VE) frente a nuestro modelo. Salga lo que salga es un hallazgo: si las cadenas sí eligen bien, también es noticia.

## 3. Fase 2: Entendimiento de los datos

### 3.1 Ediciones del DENUE que usamos

El DENUE se actualiza por completo con cada Censo Económico; entre censos se actualiza, sobre todo, el segmento de los establecimientos grandes [@inegi_que_es_denue; @inegi_denue_2020_11; @inegi_comunicado_denue_2025_05]. Por eso solo usamos ediciones con calidad de censo.

| Edición | Actualizada con | Levantamiento | Uso en el proyecto |
|---|---|---|---|
| DENUE 2010 (primera edición) [@inegi_denue_2010] | Censos Económicos 2009 | 2009 | Historia de la zona para la cohorte B (nivel 2). Verificado: no trae `id` ni `fecha_alta` y usa SCIAN 2007 |
| DENUE 2015 (archivo del 25/02/2015) [@inegi_denue_2015] | Censos Económicos 2014 | 2014 | t0 de la cohorte B; referencia para detectar los entrantes de la cohorte A |
| DENUE 11/2020 (según sus metadatos, actualizada con los resultados definitivos de los CE 2019) [@inegi_denue_2020_11] | Censos Económicos 2019 | 2019 | t0 de la cohorte A; etiqueta de la cohorte B |
| DENUE 05/2025 [@inegi_denue_2025_05] | Censos Económicos 2024 (incorporados desde la edición 11/2024) | 2024 | Etiqueta de la cohorte A; variables del mapa (despliegue) |
| DENUE 11/2024, 05/2026 y 11/2026 (la vigente) [@inegi_denue_2024_11; @inegi_denue_2026_05; @inegi_denue_2026_11] | La 11/2024 ya incorpora los CE 2024; las de 2026 son intermedias | — | Robustez de la etiqueta y monitoreo. Las intermedias casi no dan de baja negocios pequeños, así que no se usan para las variables del mapa |

En total, el INEGI publica 26 ediciones del DENUE para la CDMX, de 2010 a 11/2026 [@inegi_descarga_masiva]. El inventario verificado está en `PLAN.md` §4. **Salvo que se diga otra cosa, toda cifra que en esta propuesta se marca como verificada o preliminar es elaboración propia con estas ediciones.**

Las ventanas reales de seguimiento son las de levantamiento: **2014→2019, antes del COVID**, y **2019→2024, que incluye el COVID**.

### 3.2 Unidad de análisis y cohortes

La unidad de análisis es **una cafetería independiente que acaba de abrir**, observada en t0. Una cafetería con 15 años sobrevive por razones que no aplican a una recién abierta, porque los negocios nuevos cierran mucho más. Entrenar con todas las existentes respondería otra pregunta.

- **Cohorte A (núcleo).** Cafeterías independientes de la clase 722515 que están en el DENUE 11/2020 y **no estaban** en el DENUE 2015.
    - Se identifican porque su `id` no aparece en la edición 2015, en ninguna clase. Se confirman con una `fecha_alta` entre 2016-01 y 2019-11.
    - Las que tienen `fecha_alta` de 2020 entraron después del censo y se reportan aparte.
    - En la verificación preliminar, los dos criterios coinciden en más del 99%.
    - Seguimiento: 2019→2024.
- **Cohorte B (nivel 2, backtest).** El mismo criterio un censo antes: están en 2015 con una `fecha_alta` posterior a julio de 2010. La edición 2010 no trae `id`, así que no se puede usar el enlace. Seguimiento: 2014→2019.
- **Cohorte completa (solo análisis secundario).** Todas las cafeterías de 2020, con la antigüedad como variable. Sirve para mostrar cuánto cambia la historia cuando se mezclan negocios viejos y nuevos.

**Exclusiones de la población objetivo:**

- Las cadenas, que sí cuentan como competencia.
- Las unidades semifijas (puestos).

La clase 722515 se llama "cafeterías, fuentes de sodas, neverías, refresquerías y similares" [@inegi_scian2023]. En el núcleo usamos la clase completa con una variable de subtipo tomada del nombre. Como prueba de robustez, reentrenamos solo con las cafeterías detectadas por palabras clave (café, coffee, cafetería, espresso…).

**Definición de cadena, con datos y no a ojo.** Es una marca con nombre normalizado y al menos cinco establecimientos en la CDMX, más una lista revisada a mano: Starbucks, Cielito Querido, Punta del Cielo, The Italian Coffee Company, Finca Santa Veracruz, etc.

### 3.3 Etiqueta y protocolo de enlace

`y = 1` si la cafetería de t0 sigue operando en el mismo lugar en la edición siguiente; `y = 0` si desapareció.

1. **Normalización** del nombre y la razón social: minúsculas, sin acentos ni puntuación, sin "S.A. de C.V.", etc.
2. **Enlace por clave** con el campo `id`. El DENUE 11/2020 no trae la CLEE, la clave única que el INEGI asigna a cada establecimiento [@nt_renem2019], que aparece desde la edición 11/2024; ahí sirve como verificación cruzada.
    - Verificado: el `id` se conserva en más del 98% de los casos entre ediciones intermedias.
    - Solo entre 1% y 2% de los negocios que desaparecen reaparecen con otro `id`.
    - Pero en el 42% de los enlaces por `id` cambia el nombre, así que la auditoría tiene un estrato para esos casos (`PLAN.md` §7.4).
3. **Enlace por nombre y distancia** para los que no enlazan por clave.
    - Se buscan candidatos en **todo** el DENUE siguiente, en todas las clases SCIAN, para no contar como cierre una reclasificación.
    - El candidato debe estar a menos de r\* metros y tener una similitud de nombre o razón social de al menos s\*.
    - El radio r\* **no se fija a ojo**: es el percentil 95 de los desplazamientos de coordenadas entre los pares que sí enlazaron por clave.
4. **Auditoría manual.**
    - Una muestra aleatoria estratificada de 200 casos: 100 "sobrevivió" y 100 "cerró".
    - Cada caso se verifica con Street View histórico y buscando el negocio.
    - Reportamos **precision y recall del enlace** con intervalos de confianza. Es una matriz de confusión del capítulo 4 aplicada a la etiqueta misma [@caballero2026, cap. 4].
5. **Casos especiales.**
    - Una mudanza de más de r\* cuenta como cierre en esa ubicación, lo cual es correcto para una pregunta de ubicación.
    - Un cambio de nombre con la misma razón social en el mismo punto cuenta como supervivencia.

**Etiqueta alternativa por sitio**, que sirve como plan B y como análisis complementario: `y_sitio = 1` si en la edición siguiente hay alguna cafetería operando a menos de r\* del punto, sea o no la misma. No depende de la clave y responde directamente la pregunta de ubicación.

### 3.4 Fuentes complementarias

| Fuente | Variables | Nivel | Año (cohorte A / B) | Alcance |
|---|---|---|---|---|
| DENUE, resto de las clases | Generadores de demanda (oficinas, escuelas, hospitales, gimnasios, comercio, restaurantes) y personal ocupado | Establecimiento | 2020 / 2015 | Núcleo |
| Censo de Población 2020 / 2010, por AGEB urbana [@inegi_cpv2020_ageb; @inegi_cpv2010_ageb] | Población, % de 15 a 29 años, escolaridad promedio, viviendas con internet y con automóvil | AGEB | 2020 / 2010 | Núcleo |
| Estaciones de Metro y Metrobús, datos abiertos de la CDMX [@semovi_metro; @semovi_metrobus] | Distancia a la estación más cercana **abierta en t0** | Punto | 2019 / 2014 | Núcleo |
| Afluencia diaria del Metro [@semovi_afluencia_metro] | Afluencia de la estación más cercana | Estación | 2019 / 2014 | Nivel 2 |
| Censos Económicos 2019 y 2024 [@inegi_ce2019; @inegi_saic_ce2024] | Activos fijos, ingresos, gastos y remuneraciones de la clase 722515 en la CDMX, por tamaño | Clase × entidad o municipio | 2019 | Núcleo (supuestos financieros) |
| Estudio sobre la Demografía de los Negocios (EDN 2020, 2021 y 2023) y simulador de esperanza de vida de los negocios [@inegi_edn2020; @inegi_edn2021; @inegi_edn2023_cuestionario; @inegi_simulador_evn] | Tasas de nacimiento y muerte de negocios | Entidad × sector | 2019–2023 | Nivel 2 (validación externa) |
| INPC [@inegi_inpc] | Deflactor para expresar todo en pesos de 2024 | — | — | Núcleo |

Los viajes de EcoBici quedan **fuera del núcleo**: aportan poco frente a la afluencia del Metro y solo cubren una parte de la ciudad.

### 3.5 EDA guiado por hipótesis

El EDA parte de hipótesis escritas de antemano, como en la Tarea 01 del curso [@caballero2026]. Cada una se registra en la bitácora con su resultado, incluidas las que fallen.

- **H1.** Una cadena cercana se asocia con **más** supervivencia de las independientes (efecto "ancla" de la demanda) o con **menos** (canibalización).
- **H2.** Las zonas de oficinas tuvieron más cierres en 2019→2024 que en 2014→2019, por el home office y el COVID.
- **H3.** Las cafeterías con teléfono, correo o página web registrados sobreviven más. Es un proxy de profesionalización.
- **H4.** La tasa de cierre histórica de la zona predice los cierres futuros.
- **H5.** El score del paper no predice la supervivencia mejor que la regla simple del inversionista.
- **H6 (paradoja de Simpson [@simpson1951]).** La relación entre la densidad de competencia y la supervivencia cambia de signo al condicionar por tipo de zona.

Visualizaciones clave:

- Mapa de cierres por hexágono.
- Tasa de cierre por alcaldía y por tipo de zona.
- Supervivencia por cohorte.
- Distribución de los desplazamientos en el enlace.
- Correlaciones entre variables.

### 3.6 Calidad de los datos (reporte obligatorio)

- Duplicados, coordenadas faltantes o fuera de la CDMX y campos vacíos.
- **`fecha_alta` está censurada a la izquierda.** El diccionario de datos la define como la fecha en que el negocio se integró al DENUE [@inegi_denue_2020_11], así que todo lo que ya existía cuando se creó el directorio aparece como 2010-07 y no es una antigüedad real. Solo la usamos para identificar entrantes.
- **Versiones del SCIAN.** Según la edición son 2013, 2018 o 2023. Hay que verificar con las tablas de comparación del INEGI [@inegi_scian2023_2018] que el contenido de la clase 722515 no cambió.
- El personal ocupado viene en rangos (0–5, 6–10, …), no como un número exacto.
- Consistencia del esquema de columnas entre ediciones.
- **Diccionario de datos** de todas las variables, que es un entregable del capítulo 3 [@caballero2026, cap. 3].

### 3.7 Gate 0: prueba de viabilidad (días 1 y 2)

Antes de comprometer el resto del trabajo, descargamos las ediciones, construimos la cohorte A y medimos. **Seguimos adelante si se cumplen estas tres condiciones:**

1. Precision y recall del enlace en la muestra auditada de al menos 90%.
2. Al menos 1,000 cafeterías independientes entrantes en la cohorte A; lo deseable es 1,500 o más.
3. Una tasa de cierre de la cohorte A entre 20% y 80%.

**Si falla la condición 1**, usamos la etiqueta por sitio (sección 3.3). **Si falla la 2**, usamos la cohorte completa con la antigüedad como variable, calificamos con antigüedad = 0 y lo declaramos como limitación. **Si falla la 3**, ajustamos la definición; por ejemplo, solo cafeterías detectadas por palabras clave.

## 4. Fase 3: Preparación de los datos

### 4.1 Regla de oro: todo se mide en t0

Cada variable debe existir en la fecha en que el inversionista toma la decisión. Estas son fugas que evitamos explícitamente:

- Contar cafeterías de 2025 alrededor de una cafetería de 2020.
- Contar a la propia cafetería como parte de su competencia.
- Usar el Censo 2020 para la cohorte B, que debe usar el Censo 2010.
- Usar estaciones que abrieron después de t0. Por ejemplo, la ampliación de la Línea 5 del Metrobús hasta Preparatoria 1 abrió el 3 de mayo de 2021 [@eluniversal2021l5]: usarla con t0 = 2019 sería fuga. La Línea 7 empezó a operar el 28 de febrero de 2018 [@chilango2018l7], así que sería fuga para la cohorte B (t0 = 2014).
- Ajustar escaladores, imputadores o codificaciones con datos de prueba. Todo va dentro de un `Pipeline`.

Cada variable aparece en una **tabla de auditoría de fugas** con tres columnas: fecha de medición, si es anterior o igual a t0, y si estaría disponible hoy para un inversionista.

### 4.2 Catálogo de variables

| Familia | Variables | Fuente | Nota |
|---|---|---|---|
| Competencia | Cafeterías independientes en **anillos** de 0–250, 250–500 y 500–1000 m, sin contar la propia; distancia a la más cercana | DENUE t0 | Anillos en lugar de radios anidados, para evitar colinealidad (como radio, perímetro y área en el notebook de cáncer de mama del curso [@caballero2026]) |
| Cadenas | Cadenas por anillo; distancia a la cadena más cercana; indicador de cadena a 250 m o menos | DENUE t0 | La definición de cadena está en la sección 3.2 |
| Demanda | Oficinas y servicios profesionales, escuelas y universidades, hospitales, gimnasios, comercio y restaurantes por anillo; **población diurna**, que es la suma del punto medio del rango de personal ocupado a 500 m o menos | DENUE t0 | Proxy de la gente que trabaja en la zona |
| Población residente | Población, densidad, % de 15 a 29 años, escolaridad promedio, % de viviendas con internet y con auto | Censo por AGEB | Promedio ponderado en un radio de 500 m |
| Movilidad | Distancia al Metro y al Metrobús abiertos en t0; afluencia de la estación más cercana | Datos abiertos de la CDMX | La afluencia es de nivel 2 |
| Historia de la zona | Cambio en el número de establecimientos a 500 m entre la edición anterior y t0; tasa de cierre histórica de cafeterías a 500 m en la ventana anterior | DENUE anterior | Se conoce en t0, así que es legítima |
| Del establecimiento | Rango de personal; si tiene teléfono, correo o web; subtipo por nombre; si su razón social tiene varias unidades | DENUE t0 | Son **accionables**: en el mapa se fijan al perfil típico de un entrante y en la ficha el usuario las puede cambiar |
| Geografía | Alcaldía, con codificación por objetivo dentro de cada fold | — | Las coordenadas crudas solo entran en un experimento de sensibilidad |

Las distancias son haversine, con `BallTree(metric="haversine")` sobre coordenadas en radianes.

### 4.3 Selección justificada de las variables finales

1. Eliminar los pares con correlación |r| > 0.9 y quedarse con la variable más interpretable.
2. Recorrer la ruta de la logística con L1 (`LogisticRegressionCV`, `penalty="l1"`, `solver="saga"`, `scoring="neg_log_loss"`) con CV espacial, para ver qué variables sobreviven al aumentar la penalización.
3. Calcular la importancia por permutación en los folds de validación, nunca en test.
4. Armar la tabla final: cada variable que entra, por qué entra y su verificación de fuga.

### 4.4 Pipeline reproducible

Todo va dentro de un `Pipeline`/`ColumnTransformer` de scikit-learn [@pedregosa2011sklearn]: la imputación, el escalado (solo para los modelos lineales) y la codificación. La semilla es fija. El mismo código genera las variables de las cohortes A y B y las de los hexágonos del mapa.

## 5. Fase 4: Modelado

### 5.1 Baselines (hay que ganarles a todos)

| Clave | Baseline | Qué representa |
|---|---|---|
| B0 | Tasa de supervivencia promedio | No saber nada |
| B1 | Regla del inversionista: ordenar por población diurna a 500 m (variante: por afluencia de la estación más cercana) | La intuición del cliente: "abre donde hay gente" |
| B2a | Score AHP del paper | El método publicado |
| B2b | Probabilidad de "aquí hay una cadena" | La etiqueta del paper |

### 5.2 Modelos

| Clave | Modelo | Para qué | Capítulo de las notas |
|---|---|---|---|
| M1 | Logística con L1/L2 (`LogisticRegressionCV`) [@james2023isl] | Odds ratios interpretables y selección de variables | 2 |
| M2 | Árbol podado (`ccp_alpha` por CV) | Reglas de negocio legibles para la exposición | 5 |
| M3 | Random Forest [@breiman2001] (error OOB y CV espacial) | Modelo fuerte de referencia ("empiecen con RF") | 6 |
| M4 | XGBoost [@chen2016xgboost] y LightGBM [@ke2017lightgbm] con Optuna y early stopping | El mejor desempeño esperado en datos tabulares | 7 |
| — | Calibración isotónica o de Platt con predicciones fuera de fold [@zadrozny2002; @niculescu2005] | Probabilidades confiables para calcular el valor esperado | 4 |
| — | K-Means de zonas (codo, silueta [@rousseeuw1987], Davies-Bouldin [@davies1979], perfiles con nombre de negocio) | Segmentación para la narrativa y la ficha | Notebook de clustering |

Las redes neuronales (capítulo 8) quedan fuera: para datos tabulares, el propio curso recomienda boosting [@caballero2026, cap. 8]. Los números de capítulo de la tabla son los de las notas del curso.

### 5.3 Diseño de la validación

- **Bloques espaciales** [@roberts2017cv]. K-Means sobre las coordenadas de las cafeterías, con K entre 40 y 60. Así los bloques miden unos 3 × 3 km, más que el radio máximo de 1 km de las variables.
- **Test.** El 20% de los bloques, elegidos al azar con semilla fija y **sellados**: la lista queda registrada en el preregistro. Se usan **una sola vez**, al final.
- **Banda de exclusión.** Se quitan del entrenamiento las cafeterías a menos de 1 km de un bloque de test.
- **Ajuste y selección.** `GroupKFold` de 5 folds por bloque, dentro del 80% de entrenamiento.
- **Backtest (nivel 2).** Un modelo entrenado con la cohorte B (2014→2019) se evalúa con la cohorte A (2019→2024) sin reentrenar. Se pre-registra igual que el test.
- **Clase minoritaria por debajo del 20%.** En ese caso usamos partición estratificada, `class_weight` y ajuste del umbral. No usamos SMOTE ingenuo sobre datos espaciales.

### 5.4 Hiperparámetros

Usamos Optuna [@akiba2019optuna] con el muestreador TPE [@bergstra2011tpe] y 100 trials por modelo. La función objetivo es el log-loss promedio de la CV espacial, con early stopping dentro de cada fold, y reportamos la importancia de los hiperparámetros. Para M1 y M2 basta la búsqueda por CV que se vio en el curso.

### 5.5 Criterio para elegir el modelo final

Gana el menor log-loss en la CV espacial. Si dos modelos quedan a menos de un error estándar, elegimos el más simple (regla de un error estándar). Como desempate de negocio reportamos el VE en el punto de operación.

## 6. Fase 5: Evaluación

### 6.1 Métricas técnicas

- ROC-AUC y PR-AUC para la clase "cierra".
- Log-loss, Brier, ECE [@naeini2015; @guo2017calibration] y curva de confiabilidad.
- Matriz de confusión en el umbral óptimo.
- Tabla de deciles con tasa de cierre, lift y ganancia acumulada.

Todo lleva intervalos al 95% por bootstrap [@efron1994bootstrap] sobre bloques espaciales, con 1,000 réplicas.

### 6.2 Evaluación financiera

**La matriz de confusión como estado de resultados.** La decisión es abrir si p ≥ t.

| | Sobrevive (y = 1) | Cierra (y = 0) |
|---|---|---|
| **Abrir** | TP: G − I | FP: −I + R |
| **No abrir** | FN: 0 (el costo de oportunidad G − I se reporta aparte, no se suma) | TN: 0 (la pérdida evitada I − R se reporta aparte) |

- **I:** inversión inicial. Son los activos fijos por unidad de la clase 722515 en la CDMX según el SAIC, más la adecuación del local y el capital de trabajo como supuesto con rango.
- **G:** valor presente de cinco años de utilidad si la cafetería sobrevive. La utilidad anual se aproxima por unidad y por tamaño a partir de los ingresos, gastos y remuneraciones del SAIC, con las definiciones exactas de su glosario. Se descuenta el valor del trabajo no pagado del dueño y de su familia.
    - La tasa de descuento base es de **10% real** anual, unos 14% nominales con la inflación esperada a 12 meses de 3.89% [@banxico_encuesta_2026_11].
    - Es la suma de una tasa real libre de riesgo de 2.9% a 3.7% y de la prima de riesgo de capital para México, de 6.69% [@damodaran2026ctryprem]. Al 8 de diciembre de 2026, los Cetes a 364 días estaban en 6.88% nominal y los Udibonos a 3 años en 3.66% real [@banxico_tasas].
    - Con 8% real, la base de la versión 2.1, el umbral bajaría de 0.53 a 0.50; se reporta como sensibilidad.
    - No lleva prima por riesgo de cierre, porque ese riesgo ya está en p.
    - El rango va de 4% a 15% real. Es real porque todo se expresa en pesos constantes.
- **R:** valor de rescate más las utilidades obtenidas antes de cerrar. La base es 0, que es lo conservador, con un rango de 0% a 30% de I.
- Todo se expresa en pesos de 2024, deflactado con el INPC [@inegi_inpc].

**Valor esperado de abrir en un punto x:** `VE(x) = p(x)·(G − R) − (I − R)`.

**Umbral óptimo:** abrir si `p > t* = (I − R)/(G − R)`; con R = 0 queda `t* = I/G`. Es la fórmula C/LTV del capítulo 4 [@caballero2026, cap. 4], que aquí sí aplica porque "no abrir" vale 0. No sumamos el falso negativo como pérdida, para no contarlo dos veces; es la errata que detectamos en las notas.

**Valor del modelo:** el inversionista va a abrir en algún lado, así que el problema es de **ranking**: `ΔVE = (p̄_top − p̄_sin modelo)·(G − R)`. Lo reportamos para el top 5%, el 10% y el 20%, con la curva de beneficio y el punto óptimo marcado.

**Sensibilidad:**

- Un mapa de calor de ΔVE sobre una malla de valores de I y G, de 0.5 a 2 veces el escenario base, con t\* marcado.
- Una gráfica de tornado para I, G, R, la tasa de descuento y el horizonte.

### 6.3 El paper contra la realidad

- AUC, lift y VE de B2a y B2b al predecir la supervivencia, comparados con nuestro modelo y con B1.
- La correlación entre el score del paper y el nuestro.
- Un mapa de desacuerdos: dónde el paper recomienda abrir y la realidad dice que no.

### 6.4 Validación externa de la etiqueta (nivel 2)

Comparamos la tasa de cierre anualizada de nuestras cohortes con dos referencias del INEGI:

- La tasa de muerte de negocios del sector servicios en la CDMX que reporta el EDN para 2019–2023 [@inegi_edn2020; @inegi_edn2021].
- El simulador de esperanza de vida de los negocios [@inegi_simulador_evn].

Si nuestra etiqueta queda muy lejos de esas cifras, revisamos el enlace antes de seguir.

### 6.5 Interpretación

- Importancia por permutación en test, comparada con la MDI [@breiman2001].
- SHAP [@lundberg2017shap; @lundberg2020tree]: el resumen global y la explicación por ubicación.
- Dependencia parcial de las cinco variables principales.
- Las reglas del árbol podado.
- Los perfiles de las zonas del K-Means.

Toda lectura es de asociación, no de causalidad. El efecto causal solo se intenta en la sección 8.

### 6.6 Ética y sesgo

- La razón social de una persona física y sus datos de contacto son datos personales: la ley los define como "cualquier información concerniente a una persona identificada o identificable" [@lfpdppp2025, art. 2, fr. V].
    - El teléfono, el correo y la web solo se usan como indicadores 0/1.
    - No publicamos la razón social ni ningún dato por establecimiento; el repositorio y el mapa solo muestran agregados por hexágono.
- Revisamos si las recomendaciones dejan fuera sistemáticamente a las zonas de nivel socioeconómico bajo, y discutimos el riesgo de acelerar la gentrificación.
- El sistema apoya la decisión; no sustituye un estudio de mercado.

### 6.7 Validación de negocio y decisión

- Respondemos explícitamente la pregunta de la sección 1.1, marcando qué criterios N1–N3 y T1–T4 se cumplieron.
- Tomamos una de las decisiones del capítulo 3 [@caballero2026, cap. 3]: **seguir** (desplegar), **iterar** (qué cambiar) o **cancelar** (y por qué).
- Si la ubicación explica poco, esa también es una respuesta valiosa para el cliente.

## 7. Fase 6: Despliegue

### 7.1 Producto

1. **Mapa estático en HTML**, hecho con folium y publicado en GitHub Pages. Usa hexágonos H3 de resolución 9, de unos 350–400 m de ancho [cálculo propio con la arista media de @h3_restable], con una capa de resumen en resolución 8, y variables calculadas con el DENUE 05/2025. Muestra para cada uno la probabilidad calibrada, el VE en pesos, el tipo de zona y las tres razones principales según SHAP.
2. **Ficha por ubicación.** Es una función `evaluar_ubicacion(lat, lon, perfil)` que devuelve la probabilidad con su intervalo, el VE, el umbral, las razones, el tipo de zona y una alerta de soporte. El perfil del negocio (tamaño, web, subtipo) se puede cambiar, así que la ficha muestra qué depende de la ubicación y qué depende del dueño.
3. **Ficha técnica del modelo** (*model card* [@mitchell2019modelcards]): datos, cohortes, métricas, limitaciones y cuándo **no** usarlo.

### 7.2 Dominio de aplicabilidad

Random Forest y boosting no extrapolan [@caballero2026, cap. 6], así que seguimos la idea de un área de aplicabilidad [@meyer2021aoa]. Un hexágono se marca **"fuera de soporte"** en cualquiera de estos dos casos:

- No hay ninguna cafetería de entrenamiento a 1 km o menos.
- Alguna variable principal cae fuera del rango [p1, p99] del entrenamiento.

Esos hexágonos se muestran en gris y sin score.

### 7.3 Monitoreo y reentrenamiento

| Qué se monitorea | Cómo | Umbral | Acción |
|---|---|---|---|
| Drift de las variables | PSI [@yurdakul2018psi] de las 10 variables principales entre la cohorte de entrenamiento y cada nueva edición del DENUE | 0.10 alerta · 0.25 acción | Revisar o reentrenar |
| Desempeño | AUC y log-loss cuando llegan las etiquetas, con cada censo. Las ediciones intermedias dan señales tempranas, pero los cierres de negocios pequeños solo se actualizan completos con el censo | Caída de AUC mayor a 0.05 frente al backtest | Reentrenar |
| Calibración | ECE y curva de confiabilidad | ECE > 0.05 | Recalibrar |
| Calidad del dato | Conteos por alcaldía, % sin coordenadas, cambios de esquema o de SCIAN | Variación mayor a 20% | Auditar el pipeline |
| Negocio | Tasa de cierre real en las zonas recomendadas contra las no recomendadas | ΔVE ≤ 0 | Revisar los supuestos y el modelo |

- **Versionado:** cada modelo lleva una etiqueta de git y su ficha técnica actualizada, y el pipeline completo corre con un solo comando (`just reproducir`).
- **Costo de infraestructura:** cero, porque es un sitio estático.
- **Frecuencia:** las variables se actualizan cada semestre y las etiquetas cada cinco años.

### 7.4 Backtest: "si lo hubiéramos desplegado en 2019" (nivel 2)

Entrenamos el modelo con la cohorte B (antes del COVID), lo congelamos y lo evaluamos en la cohorte A (con COVID). Medimos:

- Cuánto se degradó.
- Cómo cambió la calibración.
- Qué variables cambiaron de importancia (H2).
- Qué VE habría generado.

Es drift real y medido: la mejor evidencia posible para la Fase 6.

## 8. Extra causal (nivel 3): ¿una cadena cercana ayuda o perjudica?

El modelo predictivo no responde esta pregunta, porque las cadenas eligen dónde ponerse. La abordamos con Double ML [@chernozhukov2018dml], usando el modelo parcialmente lineal del capítulo 9 [@caballero2026, cap. 9]:

- **Tratamiento D:** que haya una cadena a 250 m o menos en t0.
- **Resultado Y:** la supervivencia de la independiente nueva.
- **Controles X:** el resto de las variables.
- **Estimación:** *cross-fitting* de 5 folds por bloques espaciales, con LightGBM para las funciones auxiliares.

Lo presentamos como un resultado "bajo selección en observables": si las cadenas eligen por una demanda que no observamos, el estimado está sesgado. Como prueba placebo usamos las cadenas del anillo de 1 a 2 km, donde no esperamos efecto.

## 9. Alcance

| Nivel | Contenido | Condición |
|---|---|---|
| **Núcleo (obligatorio)** | Las seis fases con la cohorte A; enlace auditado; baselines B0, B1, B2a y B2b; modelos M1 a M4 con calibración; CV espacial y test sellado; evaluación financiera completa con sensibilidad; el paper contra la realidad; mapa estático con dominio de aplicabilidad; ficha técnica; reporte, repositorio y exposición | Siempre |
| **Nivel 2** (en este orden) | 1. Backtest con la cohorte B. 2. Validación externa con el EDN. 3. K-Means de zonas con perfiles. 4. Ficha por ubicación con perfil editable. 5. Afluencia del Metro | Gate 0 aprobado. El equipo decidió conservar el nivel 2 sea cual sea la fecha (`PLAN.md` D2) |
| **Nivel 3** | Double ML del efecto de las cadenas | Núcleo y nivel 2 terminados. Se conserva (`PLAN.md` D2) |
| **Fuera de alcance** | Replicar completos el AHP y el dual annealing; redes neuronales; API en tiempo real; *scraping* de Google Maps, que sus términos prohíben [@google_terminos_maps], o de rentas comerciales; viajes de EcoBici; afirmaciones causales a partir del modelo predictivo | — |

## 10. Entregables y trazabilidad con los requisitos del profesor

El proyecto sigue las seis fases de CRISP-DM [@chapman2000crispdm], como pide el curso [@caballero2026, cap. 3].

| Requisito (proyecto final) | Dónde se cumple (sección de esta propuesta / notebook) | Cómo lo excedemos |
|---|---|---|
| F1 Definición del problema | §1.1, notebook 01 | Cliente, decisión y pregunta explícitos |
| F1 Objetivos: impacto esperado | §1.2 | ΔVE en pesos y cota del impacto en el mercado |
| F1 Criterios de éxito de negocio | §1.3 | Criterios numéricos pre-registrados antes del test |
| F2 Fuentes (origen y cómo se obtuvieron) | §3.1–3.4, `data/README.md`, notebook 00 | Script de descarga con la URL, la fecha y el checksum de cada archivo |
| F2 EDA | §3.5, notebook 03 | Guiado por las hipótesis H1–H6, incluida la paradoja de Simpson |
| F2 Calidad de los datos | §3.6, notebooks 02 y 03 | Auditoría del enlace con precision y recall; diccionario de datos |
| F3 Limpieza (nulos, outliers) | §3.6 y §4.4, notebook 04 | Dentro del pipeline, sin fugas |
| F3 Ingeniería de variables (normalización, encoding) | §4.2, notebook 04 | Anillos, población diurna e historia de la zona |
| F3 Selección justificada de las variables | §4.3, notebook 04 | Ruta L1, permutación y tabla de auditoría de fugas |
| F4 Selección justificada de los algoritmos | §5.1–5.2, notebook 05 | Cuatro baselines, incluido el método publicado |
| F4 Partición train/test | §5.3 | Bloques espaciales, banda de exclusión, test sellado y backtest |
| F4 Ajuste de hiperparámetros | §5.4 | Optuna con CV espacial y regla de un error estándar |
| F5 Métricas detalladas | §6.1, notebook 06 | Intervalos de confianza por bootstrap espacial y calibración |
| F5 ¿El modelo responde la pregunta de la F1? | §6.7 | Criterios marcados y decisión de seguir, iterar o cancelar |
| F6 Integración a producción | §7.1–7.2, notebook 08 | Mapa publicado, ficha y dominio de aplicabilidad |
| F6 Mantenimiento y monitoreo | §7.3–7.4 | Umbrales concretos y backtest con drift real |
| Reporte de las seis fases | `reports/reporte.pdf` | Resumen ejecutivo, limitaciones y anexos |
| Código reproducible (.ipynb en GitHub) | Repositorio (§10.2) | `uv.lock`, semillas fijas y `just reproducir`, que corre todo de principio a fin |
| Exposición de 10 minutos | §10.3 | Guion cronometrado y video de respaldo |

### 10.1 Estructura del reporte (objetivo: 25 páginas o menos, más anexos)

- Resumen ejecutivo de una página.
- Fases F1 a F6.
- Limitaciones.
- Conclusiones y recomendaciones.
- Anexos: diccionario de datos, auditoría del enlace, preregistro, bitácora de hipótesis, ficha técnica del modelo y nota de uso de IA.

Cada gráfica lleva un párrafo de interpretación y su fuente ("Fuente: elaboración propia con datos de INEGI, …"), como piden los términos de uso del INEGI [@inegi_terminos].

### 10.2 Estructura del repositorio

El repositorio es público: <https://github.com/maip-fred/Proyecto_CafeteriasML>.

```
cafeterias-cdmx/
├── README.md              # qué es y cómo reproducirlo (just reproducir)
├── pyproject.toml, uv.lock, justfile
├── data/README.md         # fuentes, URL, fechas y checksums (data/raw no se sube)
├── src/cafes/             # descarga, enlace, variables, modelos, finanzas, mapa
├── PLAN.md                # roadmap fase por fase, con tablero de estado
├── FUENTES.md             # reglas de citas y registro de cifras externas
├── referencias.bib        # referencias (APA 7 con pandoc y estilos/apa.csl)
├── notebooks/
│   ├── 00_datos.ipynb
│   ├── 01_negocio.ipynb
│   ├── 02_enlace_etiqueta.ipynb
│   ├── 03_eda_calidad.ipynb
│   ├── 04_variables.ipynb
│   ├── 05_modelado.ipynb
│   ├── 06_evaluacion.ipynb
│   ├── 07_zonas.ipynb               # nivel 2
│   ├── 08_despliegue.ipynb
│   ├── 09_backtest_monitoreo.ipynb  # backtest: nivel 2
│   └── 10_dml_cadenas.ipynb         # nivel 3
├── preregistro.md         # criterios, test sellado y hash del modelo; con tags de git antes de evaluar
├── bitacora/              # readme.md (narración por fase), hipotesis.md (incluidas las fallidas, y quién las propuso), uso_ia.md
├── model_card.md
├── reports/               # reporte.pdf y figuras
└── docs/                  # mapa HTML para GitHub Pages
```

Usamos Python 3.13 con `uv`, igual que el curso.

### 10.3 Guion de la exposición (10 minutos)

| Minuto | Contenido |
|---|---|
| 0:00–1:00 | El gancho: "X de cada 10 cafeterías que abrieron entre 2015 y 2019 ya no existían en 2024. Cada cierre cuesta unos $I." |
| 1:00–2:30 | La pregunta, y por qué el método publicado aprende dónde se ponen las cadenas y no dónde sobreviven las cafeterías |
| 2:30–4:30 | La etiqueta real, el mapa de cierres y un hallazgo fuerte del EDA |
| 4:30–6:30 | Nuestro modelo contra el paper y contra la intuición del inversionista: lift y curva de beneficio en pesos |
| 6:30–8:00 | Demo de la ficha y del mapa, con video de respaldo |
| 8:00–9:15 | "Si lo hubiéramos desplegado en 2019": el backtest con COVID y el plan de monitoreo |
| 9:15–10:00 | Recomendación y siguiente paso |

Hacemos al menos tres ensayos cronometrados, y ninguna diapositiva lleva más de una idea.

## 11. Plan de trabajo

D es el día de la exposición. **Actualización 2.1:** el equipo decidió conservar los tres niveles. El calendario, las dependencias y el esfuerzo detallados están en `PLAN.md` §17 y sustituyen a esta tabla.

| Días | Bloque | Salida | Punto de decisión |
|---|---|---|---|
| 1–2 | Gate 0: descarga, enlace, cohorte A y auditoría | Tasa de enlace, número de entrantes y tasa de cierre | Seguir, plan B o ajustar (§3.7) |
| 3–5 | F1 completa (supuestos del SAIC y preregistro), F2 (EDA, calidad y diccionario) y F3 (variables de la cohorte A) | Preregistro con commit y datos listos | Si quedan 10 días o más, entra el nivel 2 |
| 6–8 | F4: baselines, modelos y selección por CV espacial | Modelo final elegido sin tocar el test | — |
| 9–10 | F5 (test sellado, finanzas, sensibilidad y el paper contra la realidad) y F6 (mapa y ficha técnica) | Resultados finales | Si el núcleo se cierra antes de D − 4, entra el nivel 3 |
| D − 3 | Congelar el código | Repositorio etiquetado | — |
| D − 2 a D − 1 | Reporte final, diapositivas, video de respaldo y ensayos | Entregables | — |

**Roles sugeridos** para cuatro personas; con menos, se fusionan R1 con R2 y R3 con R4.

| Rol | Responsable de |
|---|---|
| R1 Datos y enlace | Descarga, enlace, auditoría, calidad y diccionario (F2 y F3) |
| R2 Variables y modelos | Variables, pipeline, CV espacial, Optuna y calibración (F3 y F4) |
| R3 Negocio y evaluación | Supuestos del SAIC, preregistro, finanzas, sensibilidad, el paper contra la realidad y EDN (F1 y F5) |
| R4 Producto y comunicación | Mapa, ficha, ficha técnica, reporte, diapositivas y ensayos (F6 y entregables) |

## 12. Riesgos y mitigación

| Riesgo | Mitigación |
|---|---|
| La clave no se conserva entre ediciones | Enlace en tres pasos con auditoría; plan B con la etiqueta por sitio |
| Desaparecer no siempre es cerrar (mudanza, cambio de nombre, reclasificación) | Buscar en todo el DENUE siguiente, por razón social y con radio empírico; auditoría manual |
| La clase 722515 mezcla cafeterías con neverías y fuentes de sodas | Variable de subtipo y prueba de robustez solo con cafeterías |
| Pocos entrantes o clases desbalanceadas | Umbral del Gate 0; plan con la cohorte completa y antigüedad = 0 |
| Los costos no vienen en los datos | SAIC más análisis de sensibilidad |
| Fuga espacial o temporal | Regla de t0, tabla de auditoría, bloques y banda de exclusión |
| El DENUE 2010 no está disponible o cambia de esquema | Backtest sin variables de historia de la zona, o quedarse en el núcleo |
| El modelo extrapola a zonas sin cafeterías | Dominio de aplicabilidad en el mapa |
| El COVID rompe la relación aprendida | Es un hallazgo del backtest, no un fracaso, y se reporta |
| La ubicación explica poco de la supervivencia | Se reporta como respuesta para el cliente (§6.7) |
| Datos personales | Solo agregados por hexágono; sin razón social ni datos de contacto |
| La demo en vivo falla | Mapa HTML local y video de respaldo |
| Alcance y tiempo | Gates, niveles y código congelado en D − 3 |

## 13. Decisiones del equipo

Resueltas el 8 de diciembre:

1. **Niveles:** se conservan los tres, sea cual sea la fecha del examen (`PLAN.md` D2).
2. **Cliente:** inversionista-operador independiente de 0 a 10 personas, que es el 96.7% de las unidades de la clase en la CDMX (D1).
3. **Horizonte y tasa:** 5 años, la ventana de la etiqueta, y 10% real, con fuentes de Banxico y Damodaran (D3 y D4).
4. **Resolución del mapa:** H3 de resolución 9, con resumen en resolución 8 (D5).
5. **Repositorio:** público, en <https://github.com/maip-fred/Proyecto_CafeteriasML> (D6).

Siguen pendientes (`PLAN.md` §3.2):

- quién ocupa cada rol;
- la fecha de la exposición;
- si el Gate 0 exige el límite inferior del intervalo de confianza.

## 14. Cambios respecto al borrador v1

1. **Población objetivo:** pasa de "todas las cafeterías de 2020" a **las cafeterías independientes que acaban de abrir**.
2. **Etiqueta:** protocolo de enlace en tres pasos, radio empírico, búsqueda en todo el DENUE y auditoría con precision y recall; además, una etiqueta alternativa por sitio.
3. **Calidad:** `fecha_alta` censurada, versiones del SCIAN, unidades semifijas y una definición de cadena basada en datos.
4. **Fugas:** regla de t0 con tabla de auditoría, solo estaciones abiertas en t0 y Censo 2010 para la cohorte B.
5. **Validación:** bloques más grandes que el radio de las variables, banda de exclusión y test sellado.
6. **Variables:** anillos en lugar de radios anidados, población diurna, historia de la zona y profesionalización.
7. **Selección explícita de variables**, que faltaba en la v1.
8. **Baselines:** se agrega la regla del inversionista y se definen las dos réplicas del paper.
9. **Finanzas:** el problema se plantea como ranking entre sitios, con VE, un umbral correcto sin doble conteo, supuestos del SAIC y sensibilidad.
10. **Criterios de éxito** con números y pre-registrados.
11. **Validación externa** con el EDN del INEGI.
12. **Despliegue:** mapa estático con dominio de aplicabilidad, ficha por ubicación, ficha técnica del modelo y umbrales de monitoreo.
13. **Ética:** datos personales y gentrificación.
14. **Alcance** cerrado en tres niveles, con gates, plan por días y roles.
15. **Correcciones sobre el paper:**
    - Ya no decimos que sus folds son "aleatorios": decimos que no declaran agrupación espacial.
    - Precisamos que el error por usar grados es pequeño en Ho Chi Minh.
    - Agregamos dos críticas verificadas: la evaluación circular de sus recomendaciones y la densidad medida por distrito.
16. **Versión 2.1, tras verificar los datos (8 de diciembre):**
    - la edición 11/2020 queda confirmada como t0;
    - la cohorte B se define por `fecha_alta`;
    - el enlace es solo por `id`, porque la CLEE no existe en 11/2020;
    - se agregan las ediciones 11/2024, 05/2026 y 11/2026 para robustez y monitoreo;
    - el mapa usa el DENUE 05/2025 con H3 de resolución 9;
    - la tasa es de 8% real;
    - se resuelven las decisiones pendientes y se reordenan los notebooks.

    Estas y otras diferencias de detalle están en `PLAN.md` §19.
17. **Versión 2.2, fuentes (8 de diciembre):**
    - Toda cifra, dato o método externo lleva cita APA 7, generada con pandoc desde `referencias.bib`.
    - Se corrigió la fecha de la Línea 7 del Metrobús, que abrió en 2018 y no en 2021, y el nombre de la norma que define la CLEE.
    - La tasa de descuento queda anclada en cifras de Banxico y Damodaran, y el equipo la fija en 10% real (antes, 8%).
    - El repositorio es público.
18. **Versión 2.3, criterios de éxito (8 de diciembre), antes de ver el conjunto de prueba:**
    - Se agrega T0: el modelo ordena mejor que el azar, usando todo el conjunto de prueba. N1 pasa a ser unilateral.
    - N2 se mide con escenarios desfavorables (tasa de 15% real; horizonte de 3 años). La versión con la malla de (I, G) no se podía cumplir ni con un modelo perfecto.
    - N3 y T2 comparan contra las dos réplicas del paper (B2a y B2b).
    - Una validación cruzada espacial anidada es la segunda fuente de evidencia.
    - `just reproducir` rehace todo desde un clon limpio.
    - El primer resultado del enlace da una supervivencia base provisional de 0.476, debajo del umbral de 0.53 (`PLAN.md` §7).

Esta propuesta se redactó con apoyo de un modelo de lenguaje [@anthropic2026claude]. Qué propuso la IA y qué decidió el equipo se documenta en `bitacora/uso_ia.md`.

## Referencias

::: {#refs}
:::
