<section class="portada">
<img class="logo" src="recursos/logo_itam.svg" alt="ITAM">
<p class="institucion">Instituto Tecnológico Autónomo de México</p>
<p class="materia">Minería de Datos</p>
<h1>¿Dónde sobrevive una cafetería nueva en la Ciudad de México?</h1>
<p class="subtitulo">Reporte final del proyecto, con la metodología CRISP-DM</p>
<dl>
<dt>Equipo</dt>
<dd>Alfredo S. Ibáñez Vargas</dd>
<dd>Jorge D. Lafarga Axotla</dd>
<dd>Valentina Covarrubias</dd>
<dt>Profesor</dt>
<dd>Saúl Caballero Ramírez</dd>
</dl>
<p class="fecha">Ciudad de México, 11 de diciembre de 2026</p>
<p class="enlaces">Código: <a href="https://github.com/maip-fred/Proyecto_CafeteriasML">github.com/maip-fred/Proyecto_CafeteriasML</a><br>Mapa interactivo: <a href="https://maip-fred.github.io/Proyecto_CafeteriasML/">maip-fred.github.io/Proyecto_CafeteriasML</a></p>
</section>

<!-- TOC -->

## Resumen ejecutivo

De las {{ cohorte.n }} cafeterías independientes que abrieron en la Ciudad de México entre 2016 y 2019, {{ etiqueta.cierre_y_id }} ya no estaba en el directorio del INEGI cinco años después. Abrir una pequeña cuesta unos {{ negocio.inversion }} y, con los números del sector, solo conviene hacerlo donde la probabilidad de seguir abierta a los cinco años pasa de {{ negocio.t_estrella }}. El promedio de la ciudad queda por debajo de ese umbral, así que quien elige el lugar al azar pierde dinero en promedio. Este proyecto responde si los datos públicos permiten elegir mejor.

Para averiguarlo construimos un modelo que estima la probabilidad de sobrevivir según la ubicación y la traduce a pesos. El modelo aprendió de cierres reales, que comprobamos a mano en una muestra de 200 cafeterías, y lo evaluamos una sola vez con {{ particion.test }} cafeterías de zonas que nunca había visto. Las reglas para juzgarlo quedaron escritas antes de conocer el resultado.

::: cifras
[[{{ test.p_top10 }}]{.n} sobrevive en el 10% de lugares mejor calificados; en general, {{ test.supervivencia }}]{.c}
[[{{ test.dve10 }}]{.n} más por cafetería que elegir al azar, en valor esperado]{.c}
[[{{ test.auc }}]{.n} de AUC en la prueba final, donde 0.5 es el azar]{.c}
[[{{ backtest.auc }}]{.n} de AUC en otra época, con un modelo que solo aprendió de cafeterías de 2010 a 2014]{.c}
:::

**El modelo sirve como filtro, no como garantía.** Con la regla fijada de antemano el resultado es concluyente, pero por muy poco: el límite que decide es {{ test.auc_limite_t4 }} y tenía que pasar de 0.5. Nuestra confianza viene del conjunto de la evidencia. La ventaja en pesos se cumple en los 100 sorteos con que repetimos el cálculo, y un segundo modelo, entrenado solo con cafeterías de 2010 a 2014, también ordenó mejor que el azar a las que abrieron después y vivieron la pandemia. Aun así, abrir en los mejores lugares puede terminar en pérdida: el modelo mejora la apuesta, no la asegura.

**Frente a las alternativas**, el modelo gana más en pesos que la intuición de "donde hay más gente" y que el método publicado que tomamos como referencia, aunque con un margen de error amplio. Para ordenar toda la ciudad, en cambio, no supera con claridad a la regla de la gente.

**Recomendamos** usar el [mapa](https://maip-fred.github.io/Proyecto_CafeteriasML/) para descartar zonas, evaluar cada local de la lista corta con la ficha y con los números propios del inversionista, y completar la decisión con lo que el modelo no ve, como la renta, el producto y una visita al lugar. Sus tres límites principales son que muestra asociaciones y no causas, que aprendió de un periodo que incluye la pandemia y que sus probabilidades sirven para comparar lugares, no como valores exactos.

## Introducción

### El contexto

En la Ciudad de México hay {{ cohorte.clase }} establecimientos registrados como cafeterías y negocios similares [@inegi_denue_2020_11], y cada año entran al directorio unas {{ negocio.aperturas }} independientes nuevas. Muchas no duran. Según el INEGI, {{ edn.primer_anio }} de los negocios de servicios cierra antes de cumplir su primer año [@inegi_evn2015], y de las cafeterías que seguimos en este proyecto, más de la mitad había salido del directorio cinco años después.

Detrás de cada cierre puede haber una inversión personal de varios cientos de miles de pesos. De todo lo que decide quien abre, la ubicación es lo más difícil de corregir: el menú, los precios o el horario se cambian en una semana, pero mudarse equivale casi a volver a empezar. Por eso la pregunta de dónde abrir merece una respuesta mejor que una corazonada.

### El problema

El INEGI publica el Directorio Estadístico Nacional de Unidades Económicas (DENUE), que dice qué negocios hay en cada punto de la ciudad. Lo que no dice es en qué lugares han durado. Quien busca local puede ver cuántas cafeterías tiene cerca, pero no sabe si eso es buena o mala señal, ni si el riesgo vale el dinero que pondrá. Este reporte intenta cerrar ese hueco con una pregunta concreta: *si abro una cafetería independiente en este punto de la ciudad, ¿qué probabilidad tengo de seguir abierto cinco años después, cuánto vale eso en pesos y por qué?*

### Lo que ya se había hecho

Partimos de un trabajo publicado que recomienda ubicaciones de cafeterías en Ho Chi Minh City [@nguyen2025]. Su idea es útil, pero responde otra pregunta. Para ese método, un buen lugar es el que se parece a donde ya hay cadenas, y el éxito se mide con el mismo puntaje que el método construye. Reporta un ajuste casi perfecto (R² de 0.9906), pero nunca comprueba si las cafeterías sobrevivieron ni lo evalúa en zonas distintas a las que usó.

Nosotros cambiamos las tres cosas. Definimos el éxito como **seguir abierta cinco años después**, evaluamos en **zonas que el modelo nunca vio** y medimos el resultado en **pesos**. Además, replicamos su método con datos de la Ciudad de México para compararlo con el nuestro en igualdad de condiciones.

### Cómo está organizado este reporte

Seguimos la metodología CRISP-DM [@chapman2000crispdm], que ordena un proyecto de datos en seis fases. Cada sección es una fase y parte de lo que dejó la anterior:

1. **Comprensión del negocio:** quién decide, cuánto se juega y cuándo conviene abrir.
2. **Comprensión de los datos:** de dónde salen, cómo sabemos qué cafetería cerró y qué muestran por sí solos.
3. **Preparación de los datos:** cómo se convirtió cada ubicación en variables sin hacer trampa.
4. **Modelado:** qué algoritmos comparamos y cómo elegimos uno.
5. **Evaluación:** si el modelo funciona, cuánto vale y si responde la pregunta de la primera fase.
6. **Despliegue:** el mapa y la ficha ya publicados, y el plan para mantenerlos.

Las secciones 7 y 8 reúnen las limitaciones y las recomendaciones, y el anexo tiene un glosario. Una regla atraviesa todo el trabajo: **primero se escribió cómo se iba a juzgar cada resultado y después se miró**. Las reglas están en un documento fechado, el preregistro [@nosek2018prereg], y lo que no se cumplió se reporta igual que lo que sí.

## 1. Comprensión del negocio

Antes de tocar un dato hay que saber qué decisión se quiere mejorar. Esta fase define al cliente, calcula cuánto dinero está en juego y fija con qué vara se medirá el éxito.

### 1.1 Definición del problema

**El cliente** es una persona, o un grupo pequeño, que va a invertir en abrir **una** cafetería independiente en la Ciudad de México, de hasta 10 personas. No es una cadena: una cadena reparte el riesgo entre muchos locales, mientras que nuestro cliente se juega casi todo en uno. Ese tamaño es también el más común del giro.

**La decisión** tiene dos partes. Primero, entre las ubicaciones posibles, cuáles vale la pena visitar. Después, para un local concreto, si conviene abrir ahí o es mejor no abrir. No abrir es una opción real y vale cero: no se gana nada, pero tampoco se arriesga la inversión.

**La necesidad** es comparar lugares con algo más que intuición. Hoy el cliente dispone de reglas de dedo ("donde hay más gente", "donde ya hay cadenas") que, hasta donde sabemos, nadie ha comprobado contra cierres reales. Nosotros las convertimos en rivales del modelo: si el modelo no las supera, no aporta nada.

### 1.2 Objetivos e impacto esperado

El objetivo es entregar una herramienta que ordene las ubicaciones de la ciudad por su probabilidad de sobrevivir y que exprese esa probabilidad en pesos. Nos pusimos como meta subir 10 puntos la supervivencia entre los lugares recomendados. Si se logra, cada inversionista ganaría en promedio {{ negocio.dve_meta }} más que eligiendo al azar. Con unas {{ negocio.aperturas }} aperturas al año, el impacto para toda la ciudad tendría como techo {{ negocio.impacto_meta }} anuales. Es un techo porque supone que todos usan la herramienta y encuentran local en los lugares recomendados.

### 1.3 El modelo financiero: cuándo conviene abrir

Para traducir una probabilidad a pesos se necesita saber cuánto cuesta abrir y cuánto se gana si el negocio dura. Los dos datos salen de los Censos Económicos 2019 para las cafeterías de hasta 10 personas en la ciudad [@inegi_ce2019], actualizados a pesos de 2024 con la inflación oficial [@inegi_inpc]:

- **Inversión:** unos {{ negocio.inversion }}, que suman el equipo y dos meses de gastos.
- **Utilidad:** unos {{ negocio.pi }} al año. A esa utilidad ya se le restó el trabajo del dueño y de su familia que no cobra sueldo, porque ese tiempo también cuesta. Sin ese ajuste, el negocio parecería mejor de lo que es.
- **Valor de durar cinco años:** {{ negocio.g }}, que es lo que valen hoy esas cinco utilidades con una tasa real de {{ negocio.r }} anual.

Si la cafetería sobrevive, el inversionista recibe el valor de los cinco años menos la inversión. Si cierra, suponemos que pierde la inversión completa. El **valor esperado** de abrir es el promedio de esos dos desenlaces, ponderado por la probabilidad de sobrevivir, y crece en línea recta con ella, como muestra la Figura {fig:ve}.

![Figura {fig:ve}. Valor esperado de abrir según la probabilidad de seguir abierta a los cinco años.](figuras/negocio_ve_umbral.png){.baja}

La recta cruza el cero en **{{ negocio.t_estrella }}**. Ese es el umbral de apertura, que llamaremos t\*: por debajo de él, abrir pierde dinero en promedio; por encima, gana. Como la supervivencia promedio en la ciudad es menor, la conclusión de negocio aparece antes de entrenar cualquier modelo: **abrir en un lugar al azar no conviene, y el valor está en encontrar los lugares que sí**. También explica por qué basta una ventaja modesta para que el modelo sea útil. El promedio está tan cerca del umbral que unos cuantos puntos cambian la decisión.

El umbral depende de supuestos, así que medimos cuánto se mueve con cada uno (Figura {fig:tornado}).

![Figura {fig:tornado}. Cuánto cambia el umbral de apertura al mover un supuesto a la vez.](figuras/negocio_tornado.png){.baja}

Lo que más pesa es la relación entre lo que cuesta abrir y lo que se gana. Con la mitad de la inversión, el umbral baja a {{ negocio.t_i_bajo }}; con el doble, sube a {{ negocio.t_i_alto }}, lo que significa que no convendría abrir en ningún lado, porque ninguna probabilidad pasa de 1. La utilidad tiene el efecto contrario y del mismo tamaño. La tasa de descuento importa mucho menos: mueve el umbral entre {{ negocio.t_r_bajo }} y {{ negocio.t_r_alto }}.

::: negocio
**Para el inversionista.** El mapa da la probabilidad de cada lugar, pero el umbral es de cada quien. Antes de buscar local conviene estimar los números propios, porque pesan más en la decisión que cualquier variable de la ubicación. Por eso la ficha (sección 6.2) acepta la inversión y la utilidad de cada usuario y recalcula la respuesta.
:::

### 1.4 Criterios de éxito

Con el problema en pesos, el éxito se puede definir sin ambigüedad. La Tabla {tab:criterios} resume los criterios que fijamos en el preregistro antes de conocer los resultados. Los dos primeros son los principales, y de ellos depende la lectura del proyecto.

| Criterio | Qué debe cumplir el modelo | Meta más exigente |
|---|---|---|
| **Ordena (T0)** | Ordenar mejor que el azar: un AUC mayor que 0.5, descontando el margen de error | — |
| **Vale dinero (N1)** | Que el 10% de lugares mejor calificados gane más que elegir al azar, descontando el margen de error | Reducir al menos 20% los cierres en ese grupo |
| Resiste una tasa alta (N2) | Que abrir en ese 10% convenga aun con una tasa real de 15% | Que convenga también con un horizonte de 3 años |
| Supera a las alternativas en pesos (N3) | Más valor esperado que la intuición y que el método publicado | Que la ventaja sobre la intuición supere el margen de error |
| Mejora la probabilidad base (T1) | Menor error de probabilidad (log-loss) que suponer lo mismo para todos | Que la mejora supere el margen de error |
| Supera a las alternativas al ordenar (T2) | Mayor AUC que las tres alternativas, descontando el margen de error | — |
| Probabilidades confiables (T3) | Un error de calibración (ECE) de 0.05 o menos | 0.03 o menos |
| Etiqueta confiable (T4) | Precision y recall de al menos 0.90 al comprobar los cierres a mano | 0.95 |

: Tabla {tab:criterios}. Criterios de éxito fijados antes de evaluar. Entre paréntesis, la clave de cada uno en el preregistro.

El **AUC** aparece a lo largo de todo el reporte, así que vale la pena aclararlo aquí. Si tomamos al azar una cafetería que sobrevivió y otra que cerró, el AUC es la probabilidad de que el modelo le haya dado mejor calificación a la que sobrevivió. Un valor de 0.5 equivale a lanzar una moneda, y 1 es acertar siempre.

El margen de error también merece una aclaración. Las cafeterías de una misma zona se parecen entre sí, así que no cuentan como observaciones independientes. Por eso los intervalos se calculan remuestreando bloques completos de la ciudad y no cafeterías sueltas [@efron1994bootstrap]. Como la prueba final tiene solo 12 bloques, antes de usarla simulamos pruebas falsas, sin ninguna señal, para ver si el método se equivocaba más de lo debido. La versión más común encontraba señal donde no la había hasta en {{ calibracion.percentil_max }} de los casos, en lugar del 5% esperado, así que adoptamos una más estricta, el límite t. La regla para hacer ese cambio también estaba escrita de antemano.

Por último, calculamos qué tan grande debe ser una mejora para poder detectarla. El 10% mejor calificado de la prueba final son pocas cafeterías, y con una muestra así solo se detecta con confianza una mejora de unos {{ negocio.mde_n1 }}. Por eso no dependemos de una sola medición: el criterio T0 usa toda la prueba, y la validación cruzada de la fase 4 aporta una segunda fuente de evidencia.

::: negocio
**Lo que deja esta fase.** Conviene abrir solo donde la probabilidad de sobrevivir supera {{ negocio.t_estrella }}. El modelo tiene éxito si ordena las ubicaciones mejor que el azar y si sus mejores lugares valen más dinero. Para entrenarlo hace falta saber qué cafeterías cerraron, y de eso trata la siguiente fase.
:::

## 2. Comprensión de los datos

No encontramos una base pública que diga qué cafeterías de la ciudad cerraron. Esta fase explica cómo construimos ese dato a partir de directorios, cómo comprobamos que es confiable y qué muestran los datos antes de usar un modelo.

### 2.1 Fuentes de datos

Usamos solo fuentes públicas y oficiales (Tabla {tab:fuentes}). Todas se descargan con un comando, que además comprueba que los archivos sean exactamente los que usamos. Descartamos Google Maps por dos razones: sus términos prohíben la descarga masiva [@google_terminos_maps] y no informa desde cuándo existe un negocio ni cuándo cerró.

| Fuente | Para qué se usó | Referencia |
|---|---|---|
| DENUE, ediciones 2015, 11/2020, 11/2024, 05/2025 y 11/2026 | Saber qué cafeterías abrieron y cuáles siguen, y describir el entorno | [@inegi_denue_2015; @inegi_denue_2020_11; @inegi_denue_2024_11; @inegi_denue_2025_05; @inegi_denue_2026_11] |
| DENUE, ediciones 2010, 11/2019, 04/2020 y 05/2026 | Repetir el ejercicio en otra época, revisar fugas y vigilar cambios | [@inegi_denue_2010; @inegi_denue_2019_11; @inegi_denue_2020_04; @inegi_denue_2026_05] |
| Censos de Población y Vivienda 2020 y 2010 | Quién vive cerca: población, escolaridad y vivienda | [@inegi_cpv2020_ageb; @inegi_cpv2010_ageb] |
| Censos Económicos 2019 e inflación (INPC) | Inversión y utilidad, en pesos de 2024 | [@inegi_ce2019; @inegi_inpc] |
| Marco Geoestadístico 2020 | Límites de las zonas censales y las alcaldías | [@inegi_marco_geo_2020] |
| Estaciones del Metro y del Metrobús, y afluencia del Metro | Movilidad | [@semovi_metro; @semovi_metrobus; @stc_afluencia_2014; @stc_afluencia_2019; @semovi_afluencia_metro] |

: Tabla {tab:fuentes}. Fuentes de datos.

El DENUE es la pieza central. Es un registro de los establecimientos del país que se actualiza dos veces al año, aunque los negocios pequeños se revisan a fondo sobre todo con cada Censo Económico, cada cinco años. A cada negocio le asigna una clave, y esa clave permite seguirlo de una edición a otra.

### 2.2 Las cafeterías que seguimos

Nuestro cliente va a abrir un negocio **nuevo**, así que el modelo debe aprender de cafeterías que acababan de abrir. Mezclarlas con las que ya llevaban años habría sido un error, porque un negocio viejo tiene más probabilidades de seguir abierto por el solo hecho de haber durado. Como fecha de la decisión fijamos el 31 de diciembre de 2019, y todo lo que usa el modelo se conocía o existía ese día. La Tabla {tab:embudo} muestra cómo se llegó al grupo de estudio.

| Paso | Filtro | Quedan |
|---|---|---|
| 1 | Giro de cafeterías, fuentes de sodas, neverías y similares (clase 722515), noviembre de 2020 | {{ cohorte.clase }} |
| 2 | Con local fijo | {{ cohorte.fijas }} |
| 3 | Con coordenadas dentro de la Ciudad de México | {{ cohorte.en_cdmx }} |
| 4 | Que no son de cadena | {{ cohorte.sin_cadenas }} |
| 5 | Nuevas: no estaban en el directorio de 2015 | {{ cohorte.entrantes }} |
| 6 | Dadas de alta entre enero de 2016 y noviembre de 2019 | **{{ cohorte.n }}** |

: Tabla {tab:embudo}. Cómo se formó el grupo de estudio. Fuente: elaboración propia con datos de INEGI, DENUE 2015 y 11/2020.

### 2.3 Cómo sabemos cuáles cerraron

Buscamos cada una de las {{ cohorte.n }} cafeterías en el directorio de mayo de 2025 [@inegi_denue_2025_05]. Si su clave sigue ahí, y a no más de {{ etiqueta.r_estrella }} de donde estaba, la contamos como sobreviviente; si no, como cerrada. Hablamos de cinco años porque es el tiempo que pasa entre dos Censos Económicos, cuando el directorio se depura a fondo. La distancia máxima no es arbitraria: es la que cubre al 95% de los negocios cuya identidad se confirma además por el nombre o por la razón social.

Comparar directorios puede fallar. Un negocio puede cambiar de clave sin cerrar, o conservarla después de traspasarse a otro dueño. Por eso construimos cuatro versiones de la etiqueta, desde la más simple, que solo mira la clave, hasta otras que buscan por nombre parecido [@rapidfuzz2026] o que tratan distinto a los posibles traspasos. La Figura {fig:enlace} muestra por qué la versión simple es razonable.

![Figura {fig:enlace}. Izquierda: cuántos metros se movió cada cafetería que conserva su clave. Derecha: qué tanto se parece su nombre entre las dos ediciones.](figuras/gate0_desplazamiento_similitud.png)

Casi todas las cafeterías que conservan su clave aparecen en el mismo punto, o a pocos metros, y con un nombre casi idéntico. Las pocas que cambiaron mucho de nombre son posibles traspasos, y para saber qué ocurrió con ellas hubo que ir a ver.

### 2.4 Comprobación a mano

Una etiqueta que nadie comprueba puede enseñarle al modelo los errores del directorio. Para medir esos errores revisamos 200 cafeterías en Google Street View, una por una y sin saber qué había decidido el algoritmo. La muestra incluyó más casos de los tipos donde era más probable equivocarse, y después cada resultado se ponderó por el tamaño real de su grupo. La Tabla {tab:auditoria} contiene el resultado.

| Qué mide | Estimación | Límite inferior (95%) | Si los {{ auditoria.no_verificables }} casos dudosos fueran errores |
|---|---|---|---|
| De las que el directorio da por cerradas, cuántas cerraron (precision) | {{ auditoria.precision_cerro }} | {{ auditoria.precision_cerro_inf }} | {{ auditoria.precision_cerro_peor }} |
| De las que cerraron, cuántas detecta (recall) | {{ auditoria.recall_cerro }} | {{ auditoria.recall_cerro_inf }} | {{ auditoria.recall_cerro_peor }} |
| De las que da por abiertas, cuántas siguen (precision) | {{ auditoria.precision_sobrevivio }} | {{ auditoria.precision_sobrevivio_inf }} | {{ auditoria.precision_sobrevivio_peor }} |
| De las que siguen, cuántas detecta (recall) | {{ auditoria.recall_sobrevivio }} | {{ auditoria.recall_sobrevivio_inf }} | {{ auditoria.recall_sobrevivio_peor }} |

: Tabla {tab:auditoria}. Qué tan confiable es la etiqueta. Fuente: elaboración propia con datos de INEGI, DENUE 11/2020 y 05/2025, y revisión manual en Street View.

Las cuatro cifras superan el mínimo de 0.90 que habíamos fijado para continuar. En palabras simples, **el directorio acierta cerca de 19 de cada 20 veces**. Entre las cuatro versiones elegimos la más simple, la que solo mira la clave, porque ninguna otra la superaba por más de 0.02, el margen establecido de antemano. La decisión tampoco depende de la edición que se use: una de las versiones alternativas, comparada contra el directorio de 2024 y contra el de 2026, coincide en {{ robustez.rs_2024 }} y {{ robustez.rs_2026 }} de los casos.

Hay una salvedad. Otra persona revisó por segunda vez 40 de los casos y coincidió en todos con la primera revisión. No lo presentamos como prueba de independencia, porque las fechas registradas de ambas revisiones no cuadran del todo. El resultado usa solo la primera revisión y no depende de la segunda.

También comprobamos que la magnitud de los cierres fuera creíble. Llevada a tasa anual, nuestra cohorte cierra {{ edn.a_cierre }}. El INEGI reporta {{ edn.inegi_2023 }} al año para los servicios de todas las edades [@inegi_edn2023] y {{ edn.primer_anio }} durante el primer año de vida [@inegi_evn2015]. Nuestra cifra queda en medio, como se espera de negocios jóvenes que ya pasaron sus primeros meses.

### 2.5 Calidad de los datos

Con la etiqueta comprobada, revisamos el resto de la información en busca de faltantes, ruido e inconsistencias. Cuatro hallazgos afectaron las decisiones posteriores:

- **Coordenadas equivocadas.** De los {{ calidad.filas_2020 }} negocios del directorio de 2020, {{ calidad.fuera_2020 }} aparecen fuera de la ciudad, casi todos en un mismo punto del océano Pacífico. Es un error de esa edición. Ninguno es de nuestras cafeterías, y los quitamos antes de describir el entorno.
- **Registros que parecen repetidos.** Hay {{ calidad.dup_registros }} negocios que comparten nombre y coordenadas con otro. No son duplicados: {{ calidad.dup_mercado }} está en un mercado, una plaza o un centro comercial, y son locales distintos del mismo edificio. Los conservamos.
- **Ubicaciones aproximadas.** El {{ calidad.cafes_compartido }} de las cafeterías de entrenamiento comparte el punto exacto con tres negocios o más, porque a veces el INEGI ubica el edificio y no el local. Por eso medimos el entorno en radios de 250 metros o más, y no a unos pasos.
- **Fechas de alta que no son de apertura.** La Figura {fig:alta} muestra que las altas se amontonan en 2010, 2014 y 2019, los años de los censos. La fecha indica cuándo el INEGI registró el negocio, no cuándo abrió.

![Figura {fig:alta}. Año en que los negocios entraron al directorio de noviembre de 2020.](figuras/calidad_fecha_alta.png)

Este último hallazgo tiene dos consecuencias. Para decidir si una cafetería era nueva no bastaba su fecha de alta, y por eso exigimos además que no estuviera en la edición de 2015. Y solo vemos a las que llegaron vivas a un censo, de modo que los cierres de los primeros meses no aparecen. Las probabilidades y los valores esperados de este reporte son, por lo tanto, algo optimistas.

Los valores faltantes fueron un problema menor, porque las columnas que usamos están casi completas. Su tratamiento se explica en la sección 3.4.

### 2.6 Análisis exploratorio

Antes de explorar, escribimos seis hipótesis sobre qué haría sobrevivir a una cafetería. Así evitamos buscar patrones hasta encontrar alguno por casualidad. Las probamos solo con las {{ particion.train }} cafeterías de entrenamiento, para no contaminar la prueba final (sección 3.1), y la Tabla {tab:hipotesis} resume el resultado. Cada diferencia viene con su intervalo de 95%: si el intervalo incluye el cero, los datos no permiten afirmar que exista una diferencia.

| Hipótesis | Comparación | Diferencia en el cierre (intervalo de 95%) | Lectura |
|---|---|---|---|
| H1. Una cadena cercana cambia la supervivencia | Con cadena a 250 m o menos, contra sin ella | {{ eda.h1 }} ({{ eda.h1_inf }} a {{ eda.h1_sup }}) | No es clara |
| H2. Las zonas de oficinas cerraron más | La quinta parte con más oficinas, contra el resto | {{ eda.h2 }} ({{ eda.h2_inf }} a {{ eda.h2_sup }}) | Sin diferencia |
| H3. Los negocios más profesionales duran más | Con teléfono registrado, contra sin él | {{ eda.h3_tel }} ({{ eda.h3_tel_inf }} a {{ eda.h3_tel_sup }}) | No se sostiene |
| | Con correo | {{ eda.h3_correo }} ({{ eda.h3_correo_inf }} a {{ eda.h3_correo_sup }}) | No se sostiene |
| | Con página web | {{ eda.h3_web }} ({{ eda.h3_web_inf }} a {{ eda.h3_web_sup }}) | No se sostiene |
| H4. La historia de cierres de la zona se repite | Pendiente contra los cierres de 2015 a 2019 | {{ eda.h4 }} ({{ eda.h4_inf }} a {{ eda.h4_sup }}) | No se ve sola |
| H6. El efecto de la competencia cambia según la zona | Con mucha competencia, contra poca | {{ eda.h6 }} ({{ eda.h6_inf }} a {{ eda.h6_sup }}) | No cambia de signo |

: Tabla {tab:hipotesis}. Hipótesis del análisis exploratorio. H5 compara métodos y se prueba en la sección 5.4. Fuente: elaboración propia con datos de INEGI y SEMOVI.

Ninguna hipótesis se confirmó por sí sola. La más interesante es la primera, porque la relación existe, pero no es una línea recta (Figura {fig:h1}).

![Figura {fig:h1}. Proporción de cierres según la distancia a la cadena más cercana. Las líneas negras son el intervalo de 95% de cada grupo y la punteada, el promedio.](figuras/eda_h1.png)

Con una cadena a 250 metros o menos cierra {{ eda.h1_250 }}, pero a más de 2 kilómetros de cualquier cadena cierra {{ eda.h1_lejos }}. Las que están en medio duran más. Una explicación posible es que, muy cerca, la cadena compite por los mismos clientes, y muy lejos falta la demanda que atrae a las cadenas. Una gráfica no puede separar esas dos causas, así que retomamos la pregunta en la sección 5.8 con un método diseñado para eso.

Para completar el panorama, la Tabla {tab:medianas} compara a las cafeterías que sobrevivieron con las que cerraron.

| Mediana de cada grupo | Sobrevivió | Cerró |
|---|---|---|
| Distancia a la cafetería independiente más cercana | {{ desc.dist_indep_sobrevivio }} | {{ desc.dist_indep_cerro }} |
| Distancia a la cadena más cercana | {{ desc.dist_cadena_sobrevivio }} | {{ desc.dist_cadena_cerro }} |
| Distancia al Metrobús | {{ desc.dist_mb_sobrevivio }} | {{ desc.dist_mb_cerro }} |
| Cafeterías independientes a 250 m o menos | {{ desc.comp_indep_a1_sobrevivio }} | {{ desc.comp_indep_a1_cerro }} |
| Personas que trabajan a 500 m o menos | {{ desc.pob_diurna_500_sobrevivio }} | {{ desc.pob_diurna_500_cerro }} |
| Personas que viven a 500 m o menos | {{ desc.pob_500_sobrevivio }} | {{ desc.pob_500_cerro }} |
| Años de escolaridad en la zona | {{ desc.escolaridad_500_sobrevivio }} | {{ desc.escolaridad_500_cerro }} |

: Tabla {tab:medianas}. Cómo son las que sobreviven y las que cierran. Fuente: elaboración propia con datos de INEGI y SEMOVI.

Los dos grupos se parecen mucho. Las sobrevivientes tienden a estar más cerca de otras cafeterías y del transporte, pero las diferencias son pequeñas: la mayor no llega a un quinto de desviación estándar.

También agrupamos las ubicaciones en cuatro tipos de zona con K-Means, según su demanda, sus residentes, su competencia y su movilidad (Tabla {tab:zonas}). Entre cuatro y ocho grupos, cuatro es el número que mejor los separa, aunque la separación es débil (silueta de {{ zonas.silueta }}, donde 1 es perfecta) [@rousseeuw1987].

| Tipo de zona | Cafeterías | Cierre (intervalo de 95%) |
|---|---|---|
| Residencial de escolaridad alta | {{ zonas.escolaridad_n }} | {{ zonas.escolaridad_cierre }} ({{ zonas.escolaridad_inf }} a {{ zonas.escolaridad_sup }}) |
| Residencial de alta densidad | {{ zonas.densidad_n }} | {{ zonas.densidad_cierre }} ({{ zonas.densidad_inf }} a {{ zonas.densidad_sup }}) |
| Corredor de oficinas | {{ zonas.oficinas_n }} | {{ zonas.oficinas_cierre }} ({{ zonas.oficinas_inf }} a {{ zonas.oficinas_sup }}) |
| Periferia poco poblada, lejos del Metro | {{ zonas.periferia_n }} | {{ zonas.periferia_cierre }} ({{ zonas.periferia_inf }} a {{ zonas.periferia_sup }}) |

: Tabla {tab:zonas}. Cierre por tipo de zona. Fuente: elaboración propia con datos de INEGI y SEMOVI.

La periferia cierra más y las zonas residenciales de escolaridad alta cierran menos, pero los intervalos se traslapan. Los tipos de zona ayudan a describir cada punto en el mapa; no bastan para decidir, y por eso no entraron al modelo.

::: negocio
**Para el inversionista.** No hay una regla de dedo que garantice sobrevivir. Ni las oficinas, ni las cadenas, ni la competencia separan por sí solas a las que cierran. Si hay una señal, está en la **combinación** de muchas características, y eso es lo que un modelo puede buscar. Este resultado también nos dio una advertencia: si el modelo acertaba demasiado, habría que sospechar de un error y no celebrarlo.
:::

## 3. Preparación de los datos

El análisis exploratorio mostró que la señal, si existe, es débil y está repartida. Con una señal así, el mayor peligro es engañarse: cualquier descuido al preparar los datos puede parecer un hallazgo. Esta fase convierte cada ubicación en variables y cuida que el modelo no vea nada que no debería.

### 3.1 Primero, apartar la prueba final

Lo primero fue separar las cafeterías con las que se evaluaría el modelo y no volver a tocarlas. La forma habitual es sortear casos al azar, pero aquí daría un resultado engañoso. Dos cafeterías de la misma cuadra comparten casi todo su entorno; si una sirve para entrenar y la otra para evaluar, el modelo parece acertar cuando en realidad está copiando al vecino [@roberts2017cv].

Por eso dividimos la ciudad en bloques y apartamos 12 bloques completos. Alrededor de ellos dejamos una franja de {{ particion.banda_m }} cuyas cafeterías no se usan ni para entrenar ni para evaluar:

- **Entrenamiento:** {{ particion.train }} cafeterías.
- **Prueba final (*test*):** {{ particion.test }} cafeterías, el {{ particion.fraccion_test }} del total. Quedaron selladas hasta tener el modelo definitivo.
- **Franja de separación:** {{ particion.banda }} cafeterías.

### 3.2 Ingeniería de características

Una coordenada por sí sola no dice nada. La convertimos en {{ seleccion.candidatas }} variables que describen el entorno de cada cafetería en la fecha de la decisión, agrupadas en ocho familias (Tabla {tab:familias}).

| Familia | Qué mide | Por qué podría importar |
|---|---|---|
| Competencia independiente | Cuántas cafeterías independientes hay a 250, 500 y 1,000 m, y a qué distancia está la más cercana | Reparten clientes, o los atraen juntas |
| Cadenas | Lo mismo, para cafeterías de cadena | Pueden quitar clientes o señalar demanda |
| Demanda | Oficinas, escuelas, universidades, hospitales, gimnasios, comercios, restaurantes y hoteles cercanos, y cuántas personas trabajan ahí | Son los clientes de paso |
| Residentes | Población, edad, escolaridad, internet y automóvil en la zona [@inegi_cpv2020_ageb] | Son los clientes habituales |
| Movilidad | Distancia al Metro y al Metrobús, y afluencia de las estaciones [@semovi_metro; @stc_afluencia_2019] | Trae gente de otras zonas |
| Historia de la zona | Cuánto creció y cuánto cerró entre 2015 y 2019 | Una zona en declive puede seguir cayendo |
| Geografía | La alcaldía | Recoge diferencias que no medimos |
| Del negocio | Tamaño, teléfono, correo, página web y tipo de establecimiento | Es lo que decide el dueño |

: Tabla {tab:familias}. Familias de variables. El diccionario completo está en `reports/tablas/diccionario.csv`.

Contamos los negocios en anillos (de 0 a 250 metros, de 250 a 500 y de 500 a 1,000) porque un competidor en la misma cuadra no pesa igual que uno a diez minutos a pie. La Figura {fig:corr} muestra qué tanto se repite la información entre variables.

![Figura {fig:corr}. Correlación entre las variables numéricas. Azul intenso: suben juntas; rojo: una sube cuando la otra baja.](figuras/variables_correlaciones.png){.mediana}

Los bloques azules son familias cuyas variables se mueven juntas: donde hay oficinas también hay restaurantes, comercios y hoteles. Esa redundancia es natural en una ciudad, pero complica saber qué variable importa, y por eso la selección de la sección 3.5 empieza por quitar las que son casi iguales.

### 3.3 Revisión de fugas de información

Una **fuga** ocurre cuando el modelo usa información que no existiría en el momento de decidir. Produce resultados excelentes en el papel e inútiles en la práctica. Para evitarla revisamos cada variable con cuatro preguntas: de dónde sale, si existía el 31 de diciembre de 2019, si estará disponible para evaluar un local hoy y cuánto cambia al quitar los negocios que aparecieron después.

La revisión encontró un punto delicado. El directorio de noviembre de 2020 ya incluía negocios abiertos ese año, que nadie podía conocer al decidir en 2019, y los quitamos antes de calcular las variables. También le faltan los que cerraron durante 2020 antes del levantamiento; devolverlos casi no cambia las variables, y lo declaramos como limitación.

Jorge D. Lafarga, que no había elaborado la tabla de revisión, la verificó sin encontrar dudas. Lo hizo después de abrir la prueba final, así que fue una comprobación y ya no habría podido cambiar el modelo.

### 3.4 Limpieza y transformación

La Tabla {tab:limpieza} resume cada tratamiento y su razón. La regla general fue intervenir lo menos posible: cada dato que se borra o se corrige es una decisión que habría que justificar.

| Qué | Qué se hizo | Por qué |
|---|---|---|
| **Valores faltantes** | Son pocos: {{ vacios.cierre_hist }} de {{ particion.train }} en la historia de cierres, donde no había cafeterías en 2015, y {{ vacios.censo }} en las variables del Censo. Se llenan con la mediana (o la moda) y se agrega una columna que avisa que faltaban | No se pierde ninguna cafetería, y el modelo puede saber que el dato faltaba |
| **Valores atípicos** | No se borra ninguno. En la regresión logística se recortan a los percentiles 1 y 99; los árboles los usan tal cual | Un valor extremo puede ser real, como el Centro Histórico. A los árboles solo les importa el orden |
| **Transformación** | Logaritmo en los conteos, solo en la logística | Muchas zonas tienen poco y unas cuantas tienen muchísimo |
| **Normalización** | Estandarización, solo en la logística | Compara coeficientes, y sin la misma escala la comparación sería injusta |
| **Codificación** (*encoding*) | Una columna de sí o no por cada alcaldía y por cada tipo de negocio | Son categorías sin orden |

: Tabla {tab:limpieza}. Limpieza y transformación de los datos.

Todos los tratamientos aprenden sus valores, como la mediana o los percentiles, **solo con los datos de entrenamiento**. Para garantizarlo van dentro de un `Pipeline` de scikit-learn [@pedregosa2011sklearn], que los recalcula en cada ronda de validación. Si la mediana se calculara con todos los datos, la evaluación ya habría visto algo que no debía.

### 3.5 Selección de variables

Más variables no significan un mejor modelo: las que no aportan añaden ruido, y con una señal débil el ruido gana con facilidad. La regla para elegirlas quedó escrita antes de ver qué cafeterías cerraron y se aplicó una sola vez, en tres pasos:

1. **Quitar las repetidas.** De cada par con una correlación mayor que 0.9 se queda una. Salieron tres, entre ellas las de internet y automóvil, casi idénticas a la escolaridad.
2. **Preguntar a un modelo lineal.** Una regresión logística con penalización L1 deja en cero las variables que no le ayudan.
3. **Preguntar a un modelo no lineal.** En un random forest preliminar se revuelve al azar cada variable y se mide cuánto empeora. Si no empeora, no la necesitaba.

Una variable se queda si el segundo paso **o** el tercero la considera útil, porque cada modelo detecta relaciones distintas. La Figura {fig:l1} ilustra el segundo paso.

![Figura {fig:l1}. Peso de cada variable en la regresión logística según la fuerza de la penalización. Fuente: elaboración propia con datos de INEGI y SEMOVI.](figuras/seleccion_ruta_l1.png)

Cada línea es una variable. A la izquierda la penalización es tan fuerte que todas valen cero; conforme se afloja, van entrando las que más ayudan. La línea vertical marca el punto que eligió la validación, y las que ahí siguen en cero se descartan en este paso.

**Quedaron {{ seleccion.entran }} de las {{ seleccion.candidatas }} variables.** La lista se registró antes de entrenar los modelos finales. Entre las descartadas está la afluencia del Metro, que no aporta nada que no digan ya la distancia a la estación y la demanda de la zona.

::: negocio
**Lo que deja esta fase.** Cada cafetería quedó descrita por {{ seleccion.entran }} características de su entorno, medidas como las habría visto alguien que decidía a finales de 2019. La prueba final está sellada. Con eso se puede entrenar sin hacerse trampa.
:::

## 4. Modelado

Con los datos listos, la pregunta pasa a ser qué algoritmo aprovecha mejor una señal débil sin inventarse patrones. Esta fase compara varios, del más simple al más complejo, y elige uno con una regla escrita de antemano.

### 4.1 Selección de algoritmos

El problema es de clasificación: cada cafetería sobrevivió o cerró. Como el negocio necesita una probabilidad y no solo un sí o no, todos los modelos se juzgan por las probabilidades que dan.

Empezamos por las **reglas simples** que el modelo tiene que superar, porque un modelo solo vale si mejora lo que el cliente haría sin él:

- **La tasa general:** suponer la misma probabilidad para todos los lugares.
- **La intuición:** "donde hay más gente de día", medida con las personas que trabajan cerca. Probamos también la afluencia del Metro.
- **El método publicado:** el puntaje del trabajo de referencia [@nguyen2025], con sus propios pesos.
- **"Donde ya hay cadenas":** un modelo que aprende dónde se instalan las cadenas y recomienda lugares parecidos.

Después elegimos **cinco modelos**, de menor a mayor complejidad. Cada uno tiene una razón para estar en la comparación (Tabla {tab:modelos}):

| Modelo | Por qué se incluyó |
|---|---|
| Regresión logística (M1) | Es la referencia más simple y sus coeficientes se pueden leer |
| Árbol de decisión (M2) | Produce reglas que cualquiera entiende |
| Random forest (M3) [@breiman2001] | Promedia cientos de árboles, capta combinaciones de variables y resiste bien el ruido |
| LightGBM (M4a) [@ke2017lightgbm] y XGBoost (M4b) [@chen2016xgboost] | Suelen ser los mejores con datos en tabla. Son dos para no depender de una sola implementación |

: Tabla {tab:modelos}. Modelos comparados.

No usamos redes neuronales. Con {{ particion.train }} cafeterías en una tabla, los árboles y el *boosting* son la opción recomendada [@caballero2026], y una red habría tenido de sobra con qué memorizar el ruido.

### 4.2 Entrenamiento y validación

La prueba final ya estaba apartada, así que para comparar modelos hacía falta otra forma de evaluar **dentro del entrenamiento**. Usamos validación cruzada espacial: el entrenamiento se divide en cinco partes formadas por bloques de la ciudad, se entrena con cuatro, se mide en la quinta y se repite hasta que todas hayan servido para medir. De cada ronda se excluyen, además, las cafeterías de entrenamiento a menos de un kilómetro de las que se evalúan, por la misma razón que en la prueba final.

Los modelos se comparan por su **log-loss**, que mide el error de las probabilidades y castiga con fuerza a quien se equivoca con mucha seguridad. Lo preferimos al AUC porque el valor en pesos depende de la probabilidad, no solo del orden.

La regla de elección fue: **gana el menor log-loss, salvo que un modelo más simple quede a menos de un error estándar**. Dicho de otro modo, si dos modelos empatan dentro del margen de error, preferimos el más sencillo, porque es más fácil de explicar y menos propenso a fallar con datos nuevos.

### 4.3 Ajuste de hiperparámetros

Cada algoritmo tiene perillas que controlan qué tanto se adapta a los datos. Las ajustamos siempre con la validación cruzada espacial y nunca con la prueba final (Tabla {tab:hiper}).

| Modelo | Qué se ajustó | Cómo |
|---|---|---|
| Regresión logística | La fuerza de la penalización (20 valores) y su tipo (L1 o L2) | Búsqueda en malla |
| Árbol | La profundidad, hasta 5 niveles, y la poda | Búsqueda en malla |
| Random forest | Cuántas variables mira cada división y cuántas cafeterías debe tener cada hoja, con 500 árboles | 12 combinaciones |
| LightGBM y XGBoost | Velocidad de aprendizaje, tamaño de los árboles, submuestreo y regularización | 100 pruebas por modelo con Optuna [@akiba2019optuna] |

: Tabla {tab:hiper}. Ajuste de hiperparámetros.

En los dos modelos de *boosting* hay demasiadas combinaciones para probarlas todas. Optuna usa el resultado de cada prueba para decidir la siguiente y abandona pronto las que van mal (Figura {fig:optuna}).

![Figura {fig:optuna}. Error de cada combinación probada por Optuna. La línea negra es la mejor hasta ese momento. Fuente: elaboración propia con datos de INEGI y SEMOVI.](figuras/modelos_optuna.png)

En los dos casos, las mayores mejoras llegan en la primera mitad de la búsqueda y después la línea casi se aplana. Seguir buscando habría dado muy poco: lo que limita al modelo es la información disponible, no el ajuste.

### 4.4 Comparación y elección

La Tabla {tab:cv} reúne el resultado de todos los competidores, medidos con las mismas cinco partes.

| | Log-loss (± error estándar) | AUC |
|---|---|---|
| La tasa general | {{ seleccion.b0.log_loss }} ± {{ seleccion.b0.ee }} | {{ seleccion.b0.auc }} |
| La intuición: gente de día | {{ seleccion.b1.log_loss }} ± {{ seleccion.b1.ee }} | {{ seleccion.b1.auc }} |
| Afluencia del Metro | {{ seleccion.b1b.log_loss }} ± {{ seleccion.b1b.ee }} | {{ seleccion.b1b.auc }} |
| El método publicado | {{ seleccion.b2a.log_loss }} ± {{ seleccion.b2a.ee }} | {{ seleccion.b2a.auc }} |
| "Donde ya hay cadenas" | {{ seleccion.b2b.log_loss }} ± {{ seleccion.b2b.ee }} | {{ seleccion.b2b.auc }} |
| Regresión logística (M1) | {{ seleccion.m1.log_loss }} ± {{ seleccion.m1.ee }} | {{ seleccion.m1.auc }} |
| Árbol (M2) | {{ seleccion.m2.log_loss }} ± {{ seleccion.m2.ee }} | {{ seleccion.m2.auc }} |
| **Random forest (M3), el elegido** | **{{ seleccion.m3.log_loss }} ± {{ seleccion.m3.ee }}** | **{{ seleccion.m3.auc }}** |
| LightGBM (M4a) | {{ seleccion.m4a.log_loss }} ± {{ seleccion.m4a.ee }} | {{ seleccion.m4a.auc }} |
| XGBoost (M4b) | {{ seleccion.m4b.log_loss }} ± {{ seleccion.m4b.ee }} | {{ seleccion.m4b.auc }} |

: Tabla {tab:cv}. Comparación en la validación cruzada. Un log-loss menor es mejor; un AUC mayor es mejor. Fuente: elaboración propia con datos de INEGI y SEMOVI.

De la tabla se leen tres cosas. Primero, **ninguna regla simple ordena las ubicaciones**: todas quedan alrededor de 0.5, es decir, como el azar. La intuición de "donde hay más gente" incluso queda por debajo. Segundo, los modelos que combinan muchas variables sí ordenan, aunque con poca ventaja. Tercero, el menor error es el de XGBoost, pero el random forest queda a menos de un error estándar y es más simple, así que la regla **elige el random forest**. Su configuración final usa {{ modelo.n_variables }} variables, mira el 30% de ellas en cada división y exige al menos {{ modelo.min_samples_leaf }} cafeterías por hoja.

Probamos además si convenía corregir sus probabilidades con dos métodos de calibración [@niculescu2005]. Ninguno redujo el error (de {{ calibrador.m3.sin_calibrar }} sin corregir a {{ calibrador.m3.platt }} y {{ calibrador.m3.isotonica }}), así que se quedó sin corrección. La Figura {fig:calibracion} muestra cómo se comportan.

![Figura {fig:calibracion}. Probabilidad que da el modelo contra lo que ocurrió, en la validación cruzada. Fuente: elaboración propia con datos de INEGI y SEMOVI.](figuras/modelos_calibracion.png){.chica}

Sobre la diagonal, lo que el modelo dice es lo que pasa. En el centro, donde está la mayoría de las cafeterías, la línea azul la sigue de cerca. En los extremos se separa, pero ahí hay muy pocos casos.

### 4.5 Una estimación más exigente

El AUC de {{ seleccion.m3.auc }} de la tabla es algo optimista, porque se usaron los mismos datos para elegir al ganador y para calificarlo. Es como escoger al mejor alumno de un examen y presumir esa misma calificación. Para corregirlo repetimos **todo el proceso** (selección de variables, ajuste, calibración y elección) cinco veces, dejando fuera cada vez una parte de la ciudad que no participa en nada. Este procedimiento se llama validación cruzada anidada.

El resultado es un AUC de **{{ cv.auc }}**, con un intervalo de {{ cv.auc_t_inf }} a {{ cv.auc_t_sup }} que no incluye el azar. En pesos, abrir en el 10% de lugares mejor calificados vale **{{ cv.dve10 }}** más que abrir al azar (de {{ cv.dve10_t_inf }} a {{ cv.dve10_t_sup }}). En ese grupo sobrevive {{ cv.p_top10 }}, contra {{ cv.supervivencia }} en general. El proceso eligió el random forest en tres de las cinco repeticiones, lo que sugiere que la elección es razonable, pero también que los primeros lugares estaban muy cerca.

Con el modelo elegido, lo reentrenamos con todo el entrenamiento y lo **congelamos**: registramos su huella digital, de modo que cualquier cambio posterior, por mínimo que fuera, se notaría. Solo entonces abrimos la prueba final.

::: negocio
**Lo que deja esta fase.** Las reglas simples que hoy usa un inversionista no distinguen los buenos lugares de los malos. Un modelo que combina muchas señales sí lo hace, con una ventaja modesta. Faltaba comprobarlo en zonas que no participaron en ninguna decisión.
:::

## 5. Evaluación

Esta fase responde tres preguntas en orden: si el modelo funciona, cuánto vale en pesos y si resuelve el problema del que partimos.

### 5.1 El resultado principal

La prueba final se abrió **una sola vez**, el 10 de diciembre de 2026 a las 18:13. La Tabla {tab:principal} muestra los dos criterios que decidían la lectura del proyecto.

| Criterio | Resultado | Límite que decide | ¿Se cumple? |
|---|---|---|---|
| **Ordena mejor que el azar (T0)** | AUC de {{ test.auc }} | {{ test.auc_limite_t4 }}; debía pasar de 0.5 | {{ criterio.t0 }} |
| **El 10% mejor vale más que el azar (N1)** | {{ test.dve10 }} más por cafetería | {{ test.dve10_limite_t }}; debía pasar de $0 | {{ criterio.n1 }} |

: Tabla {tab:principal}. Criterios principales en la prueba final, con {{ particion.test }} cafeterías. Fuente: elaboración propia con datos de INEGI y SEMOVI.

Los dos se cumplen, y según la tabla de lectura que habíamos fijado el resultado es **concluyente**. Esa es la lectura oficial. Presentarla sin matices, sin embargo, sería deshonesto, porque **el primer criterio se cumple por muy poco**. El cálculo del margen de error incluye un sorteo; al repetirlo con 100 sorteos distintos, el criterio se cumple en {{ estabilidad.t0_pasa }} de ellos. Con otro sorteo, la lectura oficial pudo haber sido "no concluyente". Además, la regla solo exigía revisar el límite de abajo; si se miran los dos lados, el intervalo del AUC va de {{ test.auc_t_inf }} a {{ test.auc_t_sup }} y sí incluye el azar. El segundo criterio es mucho más firme: se cumple en {{ estabilidad.n1_pasa }} de los sorteos. Esta revisión la agregamos después de ver el resultado y no cambia la lectura, pero quien use el modelo debe conocerla.

¿Cómo puede ser débil el orden y firme la ganancia? Porque el modelo no ordena bien toda la ciudad; donde se distingue es en el extremo. Al dividir la prueba final en diez grupos, de mejor a peor calificados, en el primero sobrevive {{ test.p_top10 }} y en el último {{ test.decil10 }}, pero en los grupos de en medio el orden casi se pierde. El noveno, por ejemplo, sobrevive {{ test.decil9 }}, más que varios mejor calificados. Para un inversionista eso basta, porque abrirá un solo local y le interesa la punta de la lista, no el lugar 400.

### 5.2 El valor en pesos

Abrir al azar en las zonas de prueba tiene un valor esperado de {{ test.ve_azar }} por cafetería: una pérdida, como anticipaba la fase 1. Abrir en el 10% mejor calificado tiene un valor de {{ test.ve_top10 }}. La diferencia, **{{ test.dve10 }}**, es lo que vale usar el modelo, con un intervalo de {{ test.dve10_t_inf }} a {{ test.dve10_t_sup }}. La Figura {fig:beneficio} muestra qué pasa al abrir en más lugares.

![Figura {fig:beneficio}. Ganancia acumulada al abrir en las ubicaciones mejor calificadas, una por una.](figuras/finanzas_curva_beneficio.png)

La curva sube al principio, se mantiene hasta cerca del 25% y después cae de forma casi continua. Los mejores lugares crean valor y los demás lo destruyen: si se abriera en todos, la pérdida superaría los 30 millones de pesos. Las líneas punteadas marcan dos reglas posibles, quedarse con el 10% mejor o abrir donde la probabilidad supera el umbral.

Con la segunda regla, el modelo aprueba {{ confusion.abiertas }} de las {{ particion.test }} ubicaciones. La Tabla {tab:confusion} es la **matriz de confusión** convertida en estado de resultados: en cada casilla va cuántas cafeterías cayeron y cuánto dinero representan.

| | Sobrevivió | Cerró |
|---|---|---|
| **El modelo dice abrir** | {{ confusion.tp }} aciertos: {{ confusion.gana }} | {{ confusion.fp }} errores: {{ confusion.pierde }} |
| **El modelo dice no abrir** | {{ confusion.fn }} oportunidades perdidas: $0 | {{ confusion.tn }} pérdidas evitadas: $0 |

: Tabla {tab:confusion}. Matriz de confusión en pesos de 2024. Fuente: elaboración propia con datos de INEGI y SEMOVI.

**El saldo es de {{ confusion.neto }} a favor.** Las {{ confusion.fn }} oportunidades perdidas no cuentan como pérdida, porque quien no abre conserva su dinero, pero sí muestran el estilo del modelo: deja pasar buenos lugares a cambio de evitar los malos.

Hay que leer estas cifras con cuidado. El 10% mejor son solo {{ test.n_top10 }} cafeterías. La **ventaja** sobre el azar supera el margen de error, pero la **ganancia** en sí no: su intervalo va de {{ test.ve_top10_t_inf }} a {{ test.ve_top10_t_sup }}. Con el modelo se elige mejor, y aun así se puede perder. El resultado también depende de los supuestos financieros. Con la mitad de la utilidad anual, abrir en el 10% mejor tendría un valor de {{ tornado.pi_bajo }}; con el doble, de {{ tornado.pi_alto }}.

### 5.3 Métricas de clasificación

Vistas como métricas de clasificación, las mismas decisiones confirman que el modelo es cauto (Tabla {tab:clasificacion}).

| Clase | Precision | Recall | F1 |
|---|---|---|---|
| Cierra | {{ clasificacion.cierra_precision }} | {{ clasificacion.cierra_recall }} | {{ clasificacion.cierra_f1 }} |
| Sobrevive | {{ clasificacion.sobrevive_precision }} | {{ clasificacion.sobrevive_recall }} | {{ clasificacion.sobrevive_f1 }} |
| Promedio simple (macro) | {{ clasificacion.macro_precision }} | {{ clasificacion.macro_recall }} | {{ clasificacion.macro_f1 }} |
| Promedio ponderado | {{ clasificacion.ponderado_precision }} | {{ clasificacion.ponderado_recall }} | {{ clasificacion.ponderado_f1 }} |

: Tabla {tab:clasificacion}. Métricas de clasificación en la prueba final. Fuente: elaboración propia con datos de INEGI y SEMOVI.

La *precision* responde "cuando el modelo lo dice, ¿acierta?" y el *recall*, "de todos los casos, ¿cuántos encontró?". El modelo detecta a la gran mayoría de las que cierran (recall de {{ clasificacion.cierra_recall }}), pero a pocas de las que sobreviven ({{ clasificacion.sobrevive_recall }}). Es el equilibrio que conviene aquí, porque abrir en un mal lugar cuesta toda la inversión y dejar pasar uno bueno no cuesta dinero.

La proporción total de aciertos es de {{ clasificacion.accuracy }}, apenas mejor que decir siempre "cierra". No la usamos para decidir, porque trata igual un error caro que uno barato. Las demás medidas cuentan lo mismo: el área bajo la curva de precision y recall para los cierres es de {{ test.pr_auc_modelo }}, contra {{ test.pr_auc_b0 }} de la tasa general, y el error cuadrático de las probabilidades (Brier) es de {{ test.brier }}. El *lift* resume bien el alcance del modelo: el 10% mejor calificado sobrevive {{ test.lift1 }} veces lo que el promedio, y el peor, {{ test.lift10 }} veces.

### 5.4 Contra la intuición y el método publicado

Un modelo modesto puede ser valioso si las alternativas son peores. La Tabla {tab:alternativas} compara los cuatro métodos en la prueba final.

| Si abro en el 10% mejor según… | Valor esperado por cafetería | AUC |
|---|---|---|
| **Nuestro modelo** | **{{ test.ve_top10 }}** | **{{ test.auc }}** |
| La intuición: donde hay más gente de día | {{ test.ve_top10_b1 }} | {{ test.auc_b1 }} |
| El método publicado | {{ test.ve_top10_b2a }} | {{ test.auc_b2a }} |
| "Donde ya hay cadenas" | {{ test.ve_top10_b2b }} | {{ test.auc_b2b }} |

: Tabla {tab:alternativas}. El modelo contra las alternativas. Fuente: elaboración propia con datos de INEGI y SEMOVI.

**En pesos, el modelo es el único con un valor positivo.** Quien siguiera cualquiera de las otras reglas perdería dinero en promedio. La diferencia con la intuición todavía no supera el margen de error, así que se cumple el mínimo fijado, pero no la meta.

**Al ordenar toda la ciudad, en cambio, el modelo no gana.** La regla de "más gente de día" obtiene un AUC casi igual, y por eso el criterio T2 no se cumple. Dudamos que esa regla sea confiable, porque en la validación cruzada había quedado por debajo del azar ({{ seleccion.b1.auc }}); un método que unas veces ayuda y otras estorba no sirve para decidir.

**El método publicado ordena como el azar.** Esto responde la hipótesis H5: parecerse a los lugares donde hay cadenas no es lo mismo que sobrevivir. Tampoco supera a la intuición: la diferencia entre ambos AUC es de {{ test.h5 }} (de {{ test.h5_t_inf }} a {{ test.h5_t_sup }}). El intervalo es ancho, así que no prueba que el método publicado sea peor, solo que no hay evidencia de que sea mejor. Puede servir para su propósito original, imitar la expansión de las cadenas, pero no contesta la pregunta de nuestro cliente.

### 5.5 Los demás criterios y la robustez

La Tabla {tab:resto} completa el examen que nos pusimos en la fase 1.

| Criterio | Resultado | Mínimo | Meta |
|---|---|---|---|
| Resiste una tasa alta (N2) | El 10% mejor sigue conviniendo con una tasa de 15% | {{ criterio.n2 }} | {{ meta.n2 }} |
| Supera en pesos a las alternativas (N3) | Más valor que las tres | {{ criterio.n3 }} | {{ meta.n3 }} |
| Mejora la probabilidad base (T1) | Log-loss de {{ test.log_loss }}, contra {{ test.log_loss_b0 }} | {{ criterio.t1 }} | {{ meta.t1 }} |
| Supera al ordenar a las alternativas (T2) | Empata con la intuición | {{ criterio.t2 }} | — |
| Probabilidades confiables (T3) | Error de calibración de {{ test.ece }}, con un máximo de 0.05 | {{ criterio.t3 }} | {{ meta.t3 }} |
| Etiqueta confiable (T4) | Las cuatro cifras sobre 0.90 | {{ criterio.t4 }} | {{ meta.t4 }} |

: Tabla {tab:resto}. Los demás criterios del preregistro en la prueba final. Fuente: elaboración propia con datos de INEGI y SEMOVI.

Dos criterios no se cumplieron. Del T2 ya hablamos. El T3 significa que las probabilidades no son exactas: donde el modelo dice 60%, la realidad puede ser algo distinta. La consecuencia es práctica: las probabilidades sirven para **comparar** lugares, y por eso la ficha las presenta con un rango y no como un número preciso.

También comprobamos que el resultado no dependiera de una decisión particular. Al quitar la alcaldía, el AUC es {{ robustez.sin_alcaldia }}; con otras dos formas de definir el cierre, {{ robustez.rs }} y {{ robustez.rc }}. El resultado más débil es también el que más interesa al cliente: entre las {{ robustez.cafe_n }} que se identifican por su nombre como cafés, y no como neverías o fuentes de sodas, el AUC baja a {{ robustez.cafe }}. Son pocas para concluir, pero es una señal que hay que vigilar.

### 5.6 ¿Habría servido en otra época?

La duda natural es si el modelo aprendió algo estable o solo las rarezas de la pandemia. Para responderla hicimos la prueba más parecida a usarlo en la vida real. Entrenamos otro modelo **solo con cafeterías que abrieron entre 2010 y 2014**, lo congelamos y lo evaluamos con las {{ cohorte.n }} que abrieron entre 2016 y 2019.

Ese modelo también ordena mejor que el azar, con un AUC de **{{ backtest.auc }}** y un límite inferior de {{ backtest.auc_limite_t }}. Aquí el margen no es dudoso, porque hay casi cinco veces más cafeterías que en la prueba final. Su 10% mejor calificado vale {{ backtest.dve10 }} más que el azar, y la supervivencia promedio que predijo se desvió solo {{ backtest.deriva }} de la real. Las dos variables que más pesan son las mismas en ambas épocas.

La prueba tiene dos límites. La etiqueta de esas cafeterías más antiguas no se comprobó a mano, y ambos grupos están en las mismas zonas, así que demuestra que la señal aguanta **otra época**, no otra ciudad. Tampoco es una evidencia del todo independiente, porque las {{ cohorte.n }} incluyen a las de la prueba final. Aun así, es la razón principal por la que confiamos en el resultado más de lo que permitiría una sola prueba en el filo.

### 5.7 Qué aprendió el modelo

Para recomendarlo, además de saber que funciona, hay que entender en qué se fija. La Figura {fig:shap} muestra cuánto mueve cada variable la probabilidad, en promedio [@lundberg2017shap].

![Figura {fig:shap}. Cuánto mueve cada variable la probabilidad de sobrevivir, en promedio, en la prueba final.](figuras/interpretacion_shap.png){.baja}

Una variable destaca: **la distancia a la cafetería independiente más cercana** (`dist_indep`). Le siguen, con la mitad de peso, la distancia a la cadena más cercana (`dist_cadena`), el tipo de negocio (`subtipo`) y los comercios a entre 500 y 1,000 metros (`comercio_a3`). La Figura {fig:pdp} muestra la forma de esa relación y de otras cuatro.

![Figura {fig:pdp}. Cómo cambia la probabilidad al mover una variable y dejar fijas las demás.](figuras/interpretacion_pdp.png)

La probabilidad es mayor cuando hay otra cafetería prácticamente en el mismo punto, baja hasta que la vecina está a unos 75 metros y después casi no cambia. Las demás curvas son casi planas. Un resultado tan marcado merecía desconfianza, así que revisamos si era una fuga. No lo es: ninguna cafetería se cuenta a sí misma, y la variable casi no se altera al devolver al directorio los negocios que faltaban.

La explicación es más sencilla. El {{ punto.comparte }} de las cafeterías comparte el punto con otra independiente, y {{ punto.comparte_plaza }} de ellas está en un mercado, una plaza o un centro comercial, contra {{ punto.resto_plaza }} de las demás. Las que comparten el punto sobreviven {{ punto.comparte_superv }}; el resto, {{ punto.resto_superv }}. La variable mide, sobre todo, **estar en un mercado o en una plaza**. Una explicación posible es que esos lugares tienen clientela propia, y que eso pesa más que la competencia de al lado.

La segunda variable en importancia, cuando se revuelven al azar una por una, es el tamaño del negocio: las cafeterías de seis personas o más salen mejor que las más pequeñas. Eso lo decide el dueño, no la ubicación. De ahí en adelante, cada variable aporta poco. **No encontramos un ingrediente secreto.**

### 5.8 ¿Una cadena cercana perjudica?

El modelo dice dónde duran más las cafeterías, no por qué. Para una pregunta en particular, la que quedó abierta en la sección 2.6, intentamos llegar a la causa: ¿tener una cadena al lado **provoca** más cierres?

Comparar sin más a las que tienen una cadena cerca con las que no mezcla dos cosas, porque las cadenas eligen zonas que ya son distintas. Usamos Double Machine Learning [@chernozhukov2018dml], que primero descuenta todo lo que las demás características del lugar explican, tanto de la supervivencia como de la presencia de la cadena, y compara solo lo que queda.

El resultado es que una cadena a 250 metros o menos se asocia con **{{ dml.principal }}** de supervivencia, con un intervalo de {{ dml.principal_inf }} a {{ dml.principal_sup }}. Excluye el cero por muy poco. El signo es el mismo en todas las variantes que probamos, aunque con radios de 200 y 300 metros el intervalo sí incluye el cero. Como control medimos el efecto de una cadena a entre 1 y 2 kilómetros, donde no debería haber ninguno, y salió prácticamente nulo ({{ dml.placebo }}).

La evidencia apunta a que la cadena quita clientes, sin llegar a demostrarlo. Para afirmarlo habría que haber medido todo lo que atrae a una cadena y a la vez afecta la supervivencia, y nos falta al menos la renta del local. Además, la conclusión vale solo para zonas comerciales: {{ dml.recortadas }} de las cafeterías se excluyó porque en su zona casi nunca hay una cadena con qué comparar.

### 5.9 A quién podría perjudicar

Una herramienta que recomienda zonas puede reforzar desigualdades, así que revisamos a qué colonias descarta. La quinta parte de la ciudad con menor escolaridad es la que menos se recomienda: {{ etica.q1_rec }} de sus ubicaciones, contra {{ etica.q5_rec }} en la de mayor. No parece un sesgo del modelo, porque ahí predice una supervivencia de {{ etica.q1_p }} y se observó {{ etica.q1_obs }}. Donde sí se equivoca es en algunas zonas de escolaridad media y alta, y en la alcaldía Cuauhtémoc: esperaba {{ etica.cuauhtemoc_p }} y sobrevivió {{ etica.cuauhtemoc_obs }}. Ahí descarta lugares que funcionan. Son grupos pequeños, así que lo tomamos como una alerta y no como una conclusión.

Hay también un riesgo de escala. Si muchos inversionistas siguieran el mismo mapa, abrirían en las mismas zonas. Eso podría encarecer las rentas, dejar sin inversión a otras colonias y, de paso, invalidar las predicciones, que suponen la competencia actual. Por eso la herramienta se plantea como apoyo para una decisión individual. No debe usarse para negar créditos o permisos por zona, y una zona sin calificación significa "no sabemos", no "no conviene".

### 5.10 Validación de negocio: ¿se respondió la pregunta?

La fase 1 preguntaba qué probabilidad tiene una cafetería de seguir abierta en un punto de la ciudad, cuánto vale eso en pesos y por qué. El modelo contesta las tres partes, con distinta firmeza:

- **La probabilidad** sirve para separar los mejores lugares de los peores, no para afinar entre dos lugares parecidos.
- **El valor en pesos** es la parte más sólida. Los lugares mejor calificados superan al azar en la validación anidada, en la prueba final y en otra época.
- **El porqué** se puede describir, pero no explicar del todo. Pesan los mercados y plazas, el tamaño del negocio y quizá la presencia de una cadena; el resto de la supervivencia probablemente depende de cosas que no medimos.

::: negocio
**Decisión.** El modelo se despliega **como filtro para descartar zonas y armar una lista corta**, acompañado de sus advertencias, y no como una decisión automática. Lo sostienen tres mediciones que apuntan al mismo lado. Lo limitan los dos criterios que no se cumplieron y el poco margen del primero.
:::

## 6. Despliegue

Un modelo que se queda en un notebook no ayuda a nadie. Esta fase lo convierte en dos herramientas que el cliente puede usar hoy, describe cómo se integran en un entorno productivo y define cómo sabríamos que dejaron de funcionar.

### 6.1 El mapa

El mapa está publicado en <https://maip-fred.github.io/Proyecto_CafeteriasML/> y se abre en cualquier navegador. Divide la ciudad en {{ mapa.celdas }} hexágonos y muestra, para cada uno, la probabilidad de sobrevivir, el valor esperado en pesos y las tres razones que más pesan. Usa el mismo tipo de modelo, reentrenado con las {{ cohorte.n }} cafeterías y con el entorno de 2025 (Figura {fig:mapa}).

![Figura {fig:mapa}. Probabilidad de sobrevivir cinco años. En gris, las zonas donde el modelo no da calificación.](figuras/mapa_p.png){.mediana}

Los tonos más oscuros se concentran en el centro de la ciudad, y conviene abrir en {{ mapa.conviene }} de los hexágonos que tienen calificación ({{ mapa.conviene_n }} de {{ mapa.con_soporte }}). La alcaldía con la mayor proporción es Cuauhtémoc, con {{ mapa.cuauhtemoc }}. **El {{ mapa.fuera }} del mapa está en gris a propósito.** Son lugares que no se parecen a ninguno de los que el modelo conoció [@meyer2021aoa], sobre todo en el sur, y ahí cualquier número sería una adivinanza.

El mapa tiene una limitación conocida. Evalúa el centro de cada hexágono, así que no capta los mercados y plazas, que son la señal más fuerte del modelo. Para un local dentro de uno de ellos hay que usar la ficha, con su coordenada exacta.

### 6.2 La ficha de una ubicación

La ficha contesta la segunda parte de la decisión: si conviene abrir en un local concreto. Recibe la coordenada, las características del negocio y, si el usuario quiere, su propia inversión y utilidad. Devuelve la probabilidad con su rango, el valor esperado, si conviene abrir y las tres razones principales. También avisa cuando el punto queda fuera de lo que el modelo conoce. Hoy funciona por línea de comando, por ejemplo `just ficha 19.35 -99.1622`.

### 6.3 Integración en un entorno productivo

El modelo trabaja **por lotes**: cada vez que el INEGI publica una edición del directorio, se recalcula toda la ciudad y se publica el mapa nuevo. No hace falta calificar en tiempo real, porque los datos cambian dos veces al año. La Tabla {tab:produccion} describe el proceso.

| Paso | Qué ocurre | Estado |
|---|---|---|
| 1. Entran los datos | Se descarga la edición nueva y se comprueba que esté completa | Funciona |
| 2. Se calculan las variables | Con el mismo código del entrenamiento, para que signifiquen lo mismo | Funciona |
| 3. Se califica | El modelo da la probabilidad de cada hexágono, se pasa a pesos y se marca lo que no conoce | Funciona |
| 4. Se publica | Si las pruebas automáticas pasan, el mapa se sube como página estática, sin servidor ni costo | Funciona |
| 5. Se consulta | El inversionista descarta zonas con el mapa y evalúa cada local con la ficha | Funciona |
| 6. Ficha en línea | Un formulario web que pida la dirección, la inversión y la utilidad | Siguiente paso |

: Tabla {tab:produccion}. Flujo de producción.

El cambio de edición ya se probó. Al rehacer el mapa con el directorio de noviembre de 2026, el orden de los hexágonos casi no cambió (correlación de {{ mapa.sens_spearman }}) y la decisión fue distinta en solo {{ mapa.sens_cambia }} de ellos. Cada versión del modelo queda identificada en el repositorio, así que siempre se puede volver a la anterior. Una ficha técnica documenta para qué sirve y para qué no [@mitchell2019modelcards].

### 6.4 Mantenimiento y monitoreo

Este modelo tiene una dificultad particular: saber si acertó tarda cinco años, porque hay que esperar a ver quién cierra. Para no esperar a ciegas, la vigilancia tiene dos tiempos (Tabla {tab:monitoreo}). Con cada edición del directorio se revisa si la **ciudad** cambió tanto que el modelo ya no la reconoce, y con cada Censo Económico se revisa si el modelo sigue **acertando**.

| Qué se vigila | Cuándo | Señal de alarma | Qué se hace |
|---|---|---|---|
| Cambio en las 10 variables que más pesan (PSI) | Cada edición del directorio | Más de 0.10, alerta; más de 0.25, acción | Revisar la variable; si son varias, reentrenar |
| Los datos de entrada | Cada edición del directorio | Cambian más de 5% o cambia el formato | Corregir la lectura antes de publicar |
| Los aciertos: AUC y log-loss | Cada Censo Económico; el próximo, en 2029 | Ya no ordena mejor que el azar | Reentrenar con cafeterías más recientes |
| Las probabilidades: calibración | Cada Censo Económico | Error mayor de 0.05; hoy es {{ test.ece }} | Recalibrar; mientras tanto, mostrar un rango |
| El umbral de apertura | Cuando cambien los costos o la utilidad | Se mueve más de 0.05 | Actualizar los supuestos y el mapa |

: Tabla {tab:monitoreo}. Plan de monitoreo.

**La primera revisión ya está hecha.** Comparamos las cafeterías que entraron al directorio entre 2020 y 2025 con las que usó el modelo, con un índice que mide cuánto cambió cada variable [@yurdakul2018psi]. De las 48 revisadas, {{ psi.estables }} siguen estables, {{ psi.alerta }} está en alerta y {{ psi.accion }} piden acción. Las diez que más pesan están estables, así que el modelo se puede usar hoy.

::: negocio
**Lo que deja esta fase.** La herramienta está en línea, publicarla no cuesta y tiene fechas y señales claras para decidir cuándo revisarla. Lo que sigue es poner la ficha en un formulario web, para que cualquiera la use sin instalar nada.
:::

## 7. Limitaciones

Reunimos aquí lo que conviene tener presente al usar los resultados, de lo más a lo menos importante para la decisión.

**Es asociación, no causa.** El modelo dice dónde han durado más las cafeterías, no qué haría durar a una nueva. Nada garantiza que un negocio mejore por instalarse en una zona bien calificada.

**La ubicación explica poco.** El AUC está entre 0.54 y 0.58 en todas las pruebas. No observamos la renta, el producto, el servicio ni la experiencia del dueño, que probablemente pesan más.

**La prueba final es pequeña.** Tiene {{ particion.test }} cafeterías en 12 bloques, y los márgenes de error son amplios. Por eso nos apoyamos en tres mediciones y no en una.

**El periodo es atípico.** Las cafeterías del estudio vivieron la pandemia. La prueba con otra época sugiere que la señal no depende de ella, pero el nivel de supervivencia sí: del grupo anterior sobrevivió {{ eda.sup_b }}; del de entrenamiento, {{ eda.sup_a }}.

**No vemos los cierres más tempranos.** Las cafeterías que abrieron y cerraron entre dos levantamientos del directorio nunca aparecen. Las probabilidades son algo optimistas y el valor esperado debe leerse como un techo.

**La etiqueta tiene errores.** Cerca de una de cada 20 está mal, y eso limita a cualquier modelo.

**El giro es mixto.** La clase 722515 junta cafeterías con fuentes de sodas, neverías y similares. El modelo funciona peor en las que se identifican claramente como cafés.

**Falta una variable evidente.** Teníamos anotado evaluar "está en un mercado o plaza" y no lo hicimos antes de cerrar la lista de variables. Agregarla después de ver los resultados habría roto nuestras reglas, así que queda como la primera mejora.

**Los supuestos financieros son promedios del sector** y no describen un local concreto. La ficha permite sustituirlos por los propios.

## 8. Conclusiones y recomendaciones

Empezamos con una pregunta de inversionista, dónde abrir, y con la sospecha de que los datos públicos podían contestarla mejor que la intuición. La respuesta es que sí, en parte:

1. **La ubicación dice algo sobre quién sobrevive, pero poco.** El modelo ordena mejor que el azar en las tres mediciones, siempre con una ventaja modesta. No encontramos una fórmula, y ahora sabemos que las reglas de dedo tampoco lo son.
2. **Esa ventaja pequeña vale dinero.** En el 10% de lugares mejor calificados sobrevive {{ test.p_top10 }}, contra {{ test.supervivencia }} en general. Son {{ test.dve10 }} más por cafetería que elegir al azar, sin que la ganancia esté garantizada.
3. **Abrir en cualquier lugar pierde dinero en promedio.** La decisión más valiosa que permite el modelo es, muchas veces, no abrir.
4. **Parecerse a donde hay cadenas no es sobrevivir.** El método publicado ordena como el azar cuando se mide contra cierres reales.
5. **Los mercados y las plazas merecen atención.** Las cafeterías que comparten el punto con otra independiente sobreviven {{ punto.dif }} más.

A quien va a abrir una cafetería le recomendamos, en este orden:

1. **Calcular sus propios números** de inversión y utilidad, porque definen el umbral que necesita.
2. **Usar el mapa para descartar** zonas y quedarse con una lista corta, no para escoger el local.
3. **Evaluar cada local con la ficha,** con su coordenada exacta. Conviene incluir locales en mercados y plazas, y tener cautela junto a una cadena en zonas comerciales.
4. **Completar con lo que el modelo no ve:** la renta, el producto y una visita al lugar a distintas horas.

Para el proyecto, los siguientes pasos son agregar la variable de mercados y plazas, conseguir datos de rentas comerciales, poner la ficha en línea y reentrenar con el Censo Económico de 2029. Con eso, la herramienta seguiría siendo un filtro, pero uno que aprende de cada generación de cafeterías.

## Referencias

::: {#refs}
:::

## Anexos

### Anexo A. Glosario

| Término | Qué significa |
|---|---|
| AUC | Probabilidad de que el modelo califique mejor a una cafetería que sobrevivió que a una que cerró. 0.5 es el azar; 1, acertar siempre |
| Bootstrap por bloques | Forma de calcular márgenes de error que sortea zonas completas de la ciudad, porque las cafeterías vecinas se parecen |
| Calibración | Qué tanto coinciden las probabilidades con lo que ocurre: de los lugares con 60%, deberían sobrevivir 60 de cada 100. El ECE mide el error promedio |
| Cohorte | Grupo de cafeterías que abrieron en el mismo periodo y que seguimos juntas |
| DENUE | Directorio de negocios del INEGI |
| Double Machine Learning | Método para estimar un efecto causal descontando lo que otras variables explican |
| Fuga de información | Cuando el modelo usa datos que no existirían al momento de decidir |
| Intervalo de 95% | Rango de valores compatibles con los datos. Si incluye el cero (o el azar), no se puede afirmar que haya un efecto |
| Log-loss | Error de las probabilidades; castiga más a quien se equivoca con mucha seguridad |
| Preregistro | Documento fechado con las reglas de evaluación, escrito antes de ver los resultados |
| PSI | Índice que mide cuánto cambió una variable entre dos momentos |
| SHAP | Método que reparte cada predicción entre las variables que la movieron |
| Test o prueba final | Las {{ particion.test }} cafeterías apartadas desde el principio y usadas una sola vez |
| Umbral de apertura, t\* | La probabilidad de sobrevivir a partir de la cual conviene abrir |
| Valor esperado | Promedio de lo que se gana si el negocio dura y lo que se pierde si cierra, según la probabilidad de cada caso |

: Tabla {tab:glosario}. Glosario.

### Anexo B. Dónde está cada cosa

El repositorio del proyecto, <https://github.com/maip-fred/Proyecto_CafeteriasML>, contiene todo lo necesario para reproducir este reporte, y el README explica los pasos. Las cifras de los resultados se llenan automáticamente desde las tablas que producen los notebooks; no se copiaron a mano.

| Contenido | Archivo |
|---|---|
| Análisis de cada fase | `notebooks/` (13 notebooks, en el orden del README) |
| Reglas fijadas de antemano | `preregistro.md` |
| Hipótesis, incluidas las que fallaron | `bitacora/hipotesis.md` |
| Revisión manual de las 200 cafeterías | `data/manual/auditoria_*.csv` |
| Diccionario de las variables | `reports/tablas/diccionario.csv` |
| Ficha técnica del modelo | `model_card.md` |
| Uso de inteligencia artificial | `bitacora/uso_ia.md` |

: Tabla {tab:repositorio}. Contenido del repositorio.

**Uso de inteligencia artificial.** El equipo usó Claude [@anthropic2026claude] para programar, revisar y redactar. Las decisiones las revisó y aprobó el equipo, y la comprobación manual de las cafeterías la hicieron personas. La bitácora registra qué se pidió, qué se aceptó y dónde se equivocó la herramienta.
