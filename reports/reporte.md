# ¿Dónde sobrevive una cafetería nueva en la CDMX?

## Reporte final del proyecto, con la metodología CRISP-DM

Minería de Datos · ITAM 2026 · Prof. Saúl Caballero · Equipo: Alfredo S. Ibáñez Vargas, Jorge D. Lafarga Axotla y Valentina Covarrubias · Repositorio: <https://github.com/maip-fred/Proyecto_CafeteriasML> · Cada número sale de una tabla de `reports/tablas/` (`just pdf`); ninguno se copió a mano.

*Cómo leer las claves:* D1, D21 y similares son decisiones del equipo, explicadas en `PLAN.md` §3. [Nv2] y [Nv3] marcan los análisis que van más allá del núcleo del proyecto. `01_negocio`, `06_evaluacion` y similares son los notebooks.

<!-- TOC -->

## Resumen ejecutivo

**El problema.** De las {{ cohorte.n }} cafeterías independientes que abrieron en la CDMX entre 2016 y 2019, {{ etiqueta.cierre_y_id }} ya no estaba en el directorio del INEGI cinco años después. Abrir una pequeña cuesta unos {{ negocio.inversion }} y solo conviene si la probabilidad de sobrevivir pasa de {{ negocio.t_estrella }}. En un lugar al azar se pierde dinero en promedio.

**Qué hicimos.** Un modelo que estima esa probabilidad según la ubicación y la traduce a pesos. Aprendió de cierres reales, comprobados a mano en 200 casos, y se evaluó una sola vez con {{ particion.test }} cafeterías de zonas que nunca vio. Las reglas para juzgarlo se escribieron antes.

**¿Sirve?** Sí, como filtro. Con la regla fijada de antemano, el resultado es concluyente, pero **en el filo**: el AUC es {{ test.auc }} (0.5 es el azar) y el límite que decide, {{ test.auc_limite_t4 }}. Al repetir el cálculo con otras semillas, el criterio se cumple en {{ estabilidad.t0_pasa }} de los casos. Lo que nos da confianza es el conjunto: la ganancia en pesos se cumple siempre, y un segundo modelo, entrenado solo con cafeterías de 2010 a 2014, ordenó a las de 2016 a 2019 con un AUC de {{ backtest.auc }}, claramente arriba del azar.

**¿Cuánto vale?** En el 10% de lugares mejor calificados sobrevive {{ test.p_top10 }}, contra {{ test.supervivencia }} en general. Son {{ test.dve10 }} más por cafetería que elegir al azar (IC de {{ test.dve10_t_inf }} a {{ test.dve10_t_sup }}). Aun así, la ganancia de abrir ahí puede ser negativa: mejora la apuesta, no la garantiza.

**¿Le gana a la intuición y al paper?** En pesos sí les gana en el 10% mejor calificado, aunque con un margen de error amplio. En capacidad de ordenar toda la ciudad, no le gana a la regla de "donde hay más gente de día". El método publicado que tomamos de referencia ordena como el azar ({{ test.auc_b2a }}).

**Qué recomendamos.** Usar el [mapa](https://maip-fred.github.io/Proyecto_CafeteriasML/) para descartar zonas, evaluar cada local de la lista corta con la ficha y los números propios, y completar con lo que el modelo no ve, como la renta y el producto.

**Sus límites principales.** Es asociación, no causa. El periodo incluye la pandemia. Las probabilidades no están bien calibradas: sirven para comparar lugares, no como valores exactos.

## 1. Fase 1: Entendimiento del negocio

### 1.1 El problema, el cliente y la pregunta

**El contexto.** Entre dos Censos Económicos entran al directorio unas {{ negocio.aperturas }} cafeterías independientes al año en la CDMX. De las que seguimos, {{ etiqueta.cierre_y_id }} ya no estaba cinco años después. Abrir una cuesta unos {{ negocio.inversion }}, y el local es de lo más difícil de cambiar una vez abierto.

**La necesidad.** El directorio del INEGI dice qué negocios hay en cada lugar, pero no en qué lugares han durado. Quien va a invertir no tiene con qué comparar dos locales, ni cómo saber si el riesgo vale la pena.

- **Cliente:** una persona o un grupo pequeño que va a invertir en abrir **una** cafetería independiente en la CDMX, de 0 a 10 personas. No es una cadena (D1).
- **Decisión:** entre las ubicaciones posibles, ¿dónde abrir? Y, para una ubicación concreta, ¿conviene abrir ahí?
- **Pregunta:** *si abro una cafetería independiente en este punto de la CDMX, ¿qué probabilidad tengo de seguir abierto cinco años después, cuánto vale eso en pesos y por qué?*

### 1.2 Cuánto vale elegir bien

Con los Censos Económicos 2019 [@inegi_ce2019], pasados a pesos de 2024 con el INPC [@inegi_inpc], una cafetería de hasta 10 personas gana unos {{ negocio.pi }} al año y abrirla cuesta unos {{ negocio.inversion }} (elaboración propia; `01_negocio`, `supuestos_financieros.csv`). Con una tasa real de {{ negocio.r }} y cinco años, el valor presente de su utilidad es de {{ negocio.g }}.

- **El umbral para abrir** es t\* = (I − R)/(G + V5 − R) = **{{ negocio.t_estrella }}**: solo conviene abrir donde la probabilidad de seguir abierta cinco años supera ese valor.
- **La supervivencia promedio queda por debajo de t\*:** de las {{ cohorte.n }} cafeterías cerró {{ etiqueta.cierre_y_id }}. Abrir en un punto al azar no conviene en promedio; el valor está en encontrar los puntos que sí.
- **El valor del modelo** es lo que mejora la elección: ΔVE = (p̄ del top 10% − p̄ sin modelo) × (G + V5 − R). Si el modelo sube 10 puntos la supervivencia del top 10%, cada inversionista gana en promedio {{ negocio.dve_meta }}; con unas {{ negocio.aperturas }} aperturas al año, el impacto en la ciudad tiene como cota superior {{ negocio.impacto_meta }} al año.

![El umbral de decisión t\* y su sensibilidad a los supuestos. Fuente: elaboración propia con datos de INEGI, Censos Económicos 2019.](figuras/negocio_tornado.png)

**Cómo se lee.** Cada barra mueve un supuesto a la vez, dentro de su rango.
- **Lo que más mueve a t\*** es la relación entre lo que cuesta abrir y lo que se gana. Con la mitad o el doble de la inversión, t\* va de {{ negocio.t_i_bajo }} a {{ negocio.t_i_alto }}: en el peor caso no conviene abrir en ningún lugar, porque el umbral supera 1. La utilidad tiene el efecto espejo.
- **La tasa de descuento** lo mueve mucho menos: de {{ negocio.t_r_bajo }} a {{ negocio.t_r_alto }}.
- **El trabajo no pagado del dueño** baja t\* a {{ negocio.t_sin_trabajo }} si no se cobra como costo.

**Para el cliente:** antes de mirar el mapa, tiene que poner **sus** números de inversión y utilidad. El mapa da la probabilidad, pero el umbral es de cada quien. Por eso la ficha por línea de comando acepta la inversión y la utilidad propias (`just ficha LAT LON --inversion … --utilidad …`) y recalcula t\* y la decisión con ellas.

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
| DENUE del INEGI, ediciones 2015, 11/2020, 11/2024, 05/2025 y 11/2026 | La cohorte, la etiqueta, la competencia, la demanda y el mapa | [@inegi_denue_2015; @inegi_denue_2020_11; @inegi_denue_2024_11; @inegi_denue_2025_05; @inegi_denue_2026_11] |
| DENUE 2010, 11/2019, 04/2020 y 05/2026 | La cohorte del backtest [Nv2], las fugas y el monitoreo | [@inegi_denue_2010; @inegi_denue_2019_11; @inegi_denue_2020_04; @inegi_denue_2026_05] |
| Censo de Población y Vivienda 2020 por AGEB | Población residente, escolaridad y vivienda | [@inegi_cpv2020_ageb] |
| Censo de Población y Vivienda 2010 por AGEB | Lo mismo, para la cohorte del backtest [Nv2] | [@inegi_cpv2010_ageb] |
| Marco Geoestadístico 2020 | Polígonos de las AGEB y las alcaldías | [@inegi_marco_geo_2020] |
| Censos Económicos 2019 | Utilidad, inversión y valor residual | [@inegi_ce2019] |
| Estaciones del Metro y del Metrobús | Movilidad | [@semovi_metro; @semovi_metrobus] |
| Afluencia del Metro por estación, 2014, 2019 y 2024 | Movilidad [Nv2] | [@stc_afluencia_2014; @stc_afluencia_2019; @semovi_afluencia_metro] |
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

**Cómo se lee.**
- **Izquierda:** casi todas las cafeterías que conservan su clave aparecen en el mismo punto o a pocos metros. El radio r\* solo deja fuera la cola de las que se mudaron lejos, que ya no son "la misma cafetería en el mismo lugar".
- **Derecha:** la mayoría conserva el nombre casi idéntico. Las de nombre muy distinto son los posibles reemplazos, y la auditoría decide qué son.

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

Los resultados de la etiqueta `y_id`, ponderados por el tamaño de cada estrato en la cohorte, con su IC al 95% y la cota pesimista (si los {{ auditoria.no_verificables }} casos no verificables fueran todos errores):

| Cifra | Estimación | Límite inferior del IC | Cota pesimista |
|---|---|---|---|
| Precision de "cerró" | {{ auditoria.precision_cerro }} | {{ auditoria.precision_cerro_inf }} | {{ auditoria.precision_cerro_peor }} |
| Recall de "cerró" | {{ auditoria.recall_cerro }} | {{ auditoria.recall_cerro_inf }} | {{ auditoria.recall_cerro_peor }} |
| Precision de "sobrevivió" | {{ auditoria.precision_sobrevivio }} | {{ auditoria.precision_sobrevivio_inf }} | {{ auditoria.precision_sobrevivio_peor }} |
| Recall de "sobrevivió" | {{ auditoria.recall_sobrevivio }} | {{ auditoria.recall_sobrevivio_inf }} | {{ auditoria.recall_sobrevivio_peor }} |

Fuente: elaboración propia con datos de INEGI, DENUE 11/2020 y 05/2025, y la auditoría en Street View (`gate0_condicion1.csv`).

- **La etiqueta que se congela** es `y_id`: la regla escrita antes de la auditoría (`PLAN.md` §7.4) elige la de mayor F1 en "cerró" y, si la diferencia es menor que 0.02, la más simple. `y_id` es la más simple y ninguna otra le gana por más de ese margen. Sus cuatro cifras superan el mínimo de 0.90. Su tasa de cierre es {{ gate0.cierre }} en {{ gate0.n }} cafeterías, y quedó en el preregistro (§3) antes de entrenar cualquier modelo.
- **Los posibles reemplazos** se decidieron con una mitad de los casos ({{ auditoria.regla_n }}) y se midieron con la otra. La regla resultante es contarlos como "{{ auditoria.regla }}". No cambia la etiqueta elegida: `y_id` solo mira la clave y los cuenta como supervivencia.
- **Las dos revisiones** de los 40 casos dobles coincidieron en todos, así que el kappa es 1. Por eso no se reporta como evidencia de independencia: las fechas de la segunda no cuadran con la primera, y lo dejamos escrito (`PLAN.md` §7.4). El resultado usa la primera revisión y no depende de la segunda.

**Qué significa.** Cuando el directorio dice que una cafetería cerró, acierta con una precision de {{ auditoria.precision_cerro }}; cuando dice que sobrevivió, de {{ auditoria.precision_sobrevivio }}. Es la diferencia más importante con el paper de referencia, que no valida su variable de respuesta.

### 2.5 Calidad de los datos

El notebook `03_eda_calidad` revisa cada edición del DENUE. Los hallazgos que importan para el modelo:

- **Coordenadas fuera de la CDMX:** {{ calidad.fuera_2020 }} de {{ calidad.filas_2020 }} registros en 11/2020, casi todos en un mismo punto del océano Pacífico, un error de esa edición. Ninguno es de la cohorte, y se quitan del universo de las variables.
- **Registros repetidos:** {{ calidad.dup_registros }} registros comparten nombre y coordenadas con otro, y {{ calidad.dup_mercado }} están en un mercado, plaza o centro comercial: son locales distintos de un mismo edificio, no duplicados.
- **Puntos aproximados:** {{ calidad.cafes_compartido }} de las cafeterías de entrenamiento comparten el punto con 3 o más negocios. El INEGI ubica a veces el edificio o la manzana, no el local, y por eso las variables se cuentan en anillos de 250 m o más y no a unos metros.
- **Vacíos:** las columnas que usa el proyecto están casi completas (`calidad_vacios.csv`).

![Año de incorporación al DENUE 11/2020. Fuente: elaboración propia con datos de INEGI, DENUE 11/2020.](figuras/calidad_fecha_alta.png)

**Cómo se lee.** `fecha_alta` no es la fecha de apertura, sino la de entrada al directorio, y se amontona en los años de los censos (2010, 2014 y 2019). Por eso "entrante" se define comparando ediciones (la clave no estaba en el DENUE 2015) y no solo con la fecha, y la edad de cada cafetería en t0 no se conoce con precisión. Esa es una de las razones de que el VE sea una cota superior (§1.2).

### 2.6 Análisis exploratorio guiado por hipótesis

Cada hipótesis se escribió antes de ver los datos (`bitacora/hipotesis.md`) y se prueba **solo con el entrenamiento**, con la etiqueta congelada.
- **Las barras** llevan el intervalo de Wilson.
- **Las diferencias** se juzgan con un IC al 95% por bootstrap de bloques: las cafeterías vecinas se parecen, y sin eso una diferencia de pocos puntos parecería real.
- **Todo es asociación, no causa.**

| Hipótesis | Qué comparamos | Diferencia en el cierre (IC 95%) | Lectura |
|---|---|---|---|
| H1: una cadena cercana cambia la supervivencia | Con cadena a 250 m o menos contra sin cadena | {{ eda.h1 }} ({{ eda.h1_inf }} a {{ eda.h1_sup }}) | No es clara; la curva tiene forma de U |
| H2: las zonas de oficinas cerraron más | El quintil con más oficinas contra el resto | {{ eda.h2 }} ({{ eda.h2_inf }} a {{ eda.h2_sup }}) | Sin efecto en A; la comparación con B, en el §4 |
| H3: las cafeterías profesionalizadas sobreviven más | Con teléfono contra sin él | {{ eda.h3_tel }} ({{ eda.h3_tel_inf }} a {{ eda.h3_tel_sup }}) | No se sostiene |
| | Con correo | {{ eda.h3_correo }} ({{ eda.h3_correo_inf }} a {{ eda.h3_correo_sup }}) | |
| | Con página web | {{ eda.h3_web }} ({{ eda.h3_web_inf }} a {{ eda.h3_web_sup }}) | |
| H4: la historia de cierres de la zona predice | Pendiente del cierre contra `cierre_hist_500` | {{ eda.h4 }} ({{ eda.h4_inf }} a {{ eda.h4_sup }}) | No se ve sola; el modelo la conserva |
| H6: paradoja de Simpson con la competencia | Mucha contra poca competencia, en toda la muestra | {{ eda.h6 }} ({{ eda.h6_inf }} a {{ eda.h6_sup }}) | No hay cambio de signo entre los cuartiles de población diurna |

Fuente: elaboración propia con datos de INEGI (DENUE 11/2020 y 05/2025, Censo 2020) y SEMOVI (`eda_diferencias.csv`, `eda_h3.csv` y `eda_h6.csv`). H5 se prueba con los modelos (§4 y §5).

![H1: cierre por distancia a la cadena más cercana. Fuente: elaboración propia con datos de INEGI y SEMOVI.](figuras/eda_h1.png)

**Cómo se lee H1.** Con una cadena a 250 m o menos cierra {{ eda.h1_250 }}, pero también cierra {{ eda.h1_lejos }} a más de 2 km de cualquier cadena: las cafeterías del medio sobreviven más. Una explicación posible es que, muy cerca, la cadena compite por los mismos clientes, y muy lejos falta la demanda que atrae a las cadenas. El EDA no puede separar las dos; el efecto causal se estima en la Fase 7.

**Cómo son las que sobreviven y las que cierran.** Estas son las medianas en el entrenamiento:

| Variable | Sobrevivió | Cerró |
|---|---|---|
| Distancia a la independiente más cercana | {{ desc.dist_indep_sobrevivio }} | {{ desc.dist_indep_cerro }} |
| Distancia a la cadena más cercana | {{ desc.dist_cadena_sobrevivio }} | {{ desc.dist_cadena_cerro }} |
| Distancia al Metrobús | {{ desc.dist_mb_sobrevivio }} | {{ desc.dist_mb_cerro }} |
| Independientes a 250 m o menos | {{ desc.comp_indep_a1_sobrevivio }} | {{ desc.comp_indep_a1_cerro }} |
| Personas que trabajan a 500 m o menos | {{ desc.pob_diurna_500_sobrevivio }} | {{ desc.pob_diurna_500_cerro }} |
| Personas que viven a 500 m o menos | {{ desc.pob_500_sobrevivio }} | {{ desc.pob_500_cerro }} |
| Años de escolaridad en la zona | {{ desc.escolaridad_500_sobrevivio }} | {{ desc.escolaridad_500_cerro }} |

Fuente: elaboración propia con datos de INEGI y SEMOVI (`eda_por_clase.csv`, con todas las variables).

Los dos grupos se parecen mucho. La mayor diferencia entre sus medias no llega a un quinto de desviación estándar.

**Supervivencia por cohorte.** Sobrevivió el {{ eda.sup_b }} de la cohorte B (2014 → 2019) y el {{ eda.sup_a }} del entrenamiento de A (2019 → 2025): el periodo del COVID fue más duro.

**Tipos de zona con K-Means [Nv2].** Agrupamos las ubicaciones por demanda, residentes, competencia y movilidad, con las variables estandarizadas. K = {{ zonas.k }} es el de mayor silueta entre 4 y 8, y se revisó también con el codo y Davies-Bouldin (`07_zonas`).

| Tipo de zona | Cafeterías | Cierre (IC 95%) |
|---|---|---|
| Residencial de escolaridad alta | {{ zonas.escolaridad_n }} | {{ zonas.escolaridad_cierre }} ({{ zonas.escolaridad_inf }} a {{ zonas.escolaridad_sup }}) |
| Residencial de alta densidad | {{ zonas.densidad_n }} | {{ zonas.densidad_cierre }} ({{ zonas.densidad_inf }} a {{ zonas.densidad_sup }}) |
| Corredor de oficinas | {{ zonas.oficinas_n }} | {{ zonas.oficinas_cierre }} ({{ zonas.oficinas_inf }} a {{ zonas.oficinas_sup }}) |
| Periferia poco poblada, lejos del Metro | {{ zonas.periferia_n }} | {{ zonas.periferia_cierre }} ({{ zonas.periferia_inf }} a {{ zonas.periferia_sup }}) |

La silueta es baja ({{ zonas.silueta }}): son tipos útiles para describir, no grupos bien separados, y los intervalos se traslapan. Sirven para que el mapa y la ficha digan en qué clase de zona está cada punto. No entran al modelo.

**Qué nos dice el EDA.** Ninguna idea simple separa por sí sola a las cafeterías que cierran de las que sobreviven. Si hay señal, está en la combinación de variables, que es lo que busca el modelo. También nos da una vara: un modelo con resultados espectaculares sería sospechoso de fuga. Para el cliente, la advertencia es honesta: no hay una regla de dedo ("ponla cerca de oficinas") que garantice sobrevivir.

## 3. Fase 3: Preparación de los datos

### 3.1 Todo se mide en t0

Cada variable se calcula con lo que existía el 31 de diciembre de 2019: el DENUE 11/2020 sin las altas posteriores, las estaciones abiertas a esa fecha y el Censo 2020. Una auditoría de fugas revisó cada variable: de dónde sale, si existe en t0, si está disponible hoy para el despliegue y si cambia al quitar los negocios posteriores a t0 (`auditoria_fugas.csv`). Un integrante que no la elaboró, Jorge D. Lafarga, revisó la tabla el 2026-12-10 y no encontró dudas. Lo declaramos con su límite: la revisión se hizo después de congelar las variables y de abrir el test, así que ya no habría podido cambiar el modelo.

### 3.2 Variables

Hay {{ seleccion.candidatas }} variables candidatas, en ocho familias. El diccionario completo, con la fuente, la unidad y la fórmula de cada una, va en el anexo (`diccionario.csv`).

| Familia | Qué mide | Ejemplos |
|---|---|---|
| Competencia independiente | Cafeterías independientes cerca | `comp_indep_a1` a `a3` (anillos de 0–250, 250–500 y 500–1000 m), `dist_indep`, `semifijos_500` |
| Cadenas | Cafeterías de cadena cerca | `cadenas_a1` a `a3`, `dist_cadena`, `cadena_250` |
| Demanda | Negocios que traen clientes: oficinas, escuelas, universidades, salud, gimnasios, comercio, restaurantes y hoteles | `oficinas_a1`, `univ_a2`, `comercio_a3`; `oficinas_pd_500` y `pob_diurna_500` (personal ocupado) |
| Residentes | Quién vive cerca, del Censo 2020 [@inegi_cpv2020_ageb] | `pob_500`, `p18a24_500`, `escolaridad_500`, `internet_500`, `auto_500` |
| Movilidad | Metro y Metrobús [@semovi_metro] | `dist_metro`, `dist_mb`, `n_est_800`, `afluencia_metro` [@stc_afluencia_2019] |
| Historia de la zona | Cómo cambió y cuánto cerró entre 2015 y t0 | `delta_estab_500`, `cierre_hist_500` |
| Geografía | La alcaldía | `alcaldia` |
| Del establecimiento | Lo que dice el registro de la propia cafetería | `estrato`, `tiene_tel`, `tiene_correo`, `tiene_web`, `subtipo`, `multi_unidad` |

![Correlaciones entre las variables candidatas. Fuente: elaboración propia con datos de INEGI y SEMOVI.](figuras/variables_correlaciones.png)

**Cómo se lee.** Las variables de una misma familia en anillos vecinos se parecen mucho, y las de demanda se parecen entre sí, porque las zonas comerciales concentran de todo. Por eso el paso 1 de la selección (§3.4) quita las casi repetidas antes de entrenar.

### 3.3 Partición espacial

Las cafeterías cercanas comparten entorno, así que una partición al azar daría un error optimista [@roberts2017cv]. La ciudad se divide en bloques; el test son bloques completos, sellados desde el principio (D22), con una banda de exclusión de {{ particion.banda_m }} alrededor:

- **Entrenamiento:** {{ particion.train }} cafeterías.
- **Test:** {{ particion.test }} cafeterías ({{ particion.fraccion_test }} de la cohorte), sellado hasta congelar el modelo.
- **Banda:** {{ particion.banda }} cafeterías que no entran ni al entrenamiento ni al test; solo se usan en el modelo de despliegue.

### 3.4 Selección de variables

La regla se fijó antes de ver la etiqueta (D23) y se aplicó una sola vez, con el entrenamiento y la etiqueta congelada (`04_variables` §14):

1. **Correlación:** de cada par con |r| de Spearman mayor que 0.9 se queda una. Salen `cadenas_a1` (casi igual a `cadena_250`, que usa H1), `internet_500` y `auto_500` (casi iguales a `escolaridad_500`, que usa el paper).
2. **Ruta L1:** una logística con penalización L1, con la penalización que elige la CV espacial, deja en cero las variables que no ayudan.
3. **Permutación:** en un random forest preliminar, cuánto empeora el log-loss de la validación al barajar cada variable.

Una variable entra si la L1 la conserva **o** si su permutación mejora el log-loss. **Entran {{ seleccion.entran }} de {{ seleccion.candidatas }}.** La lista y el SHA-256 de su tabla quedaron en el preregistro (§7) antes de entrenar los modelos.

La afluencia del Metro [Nv2] no entra: la L1 la deja en cero y barajarla no empeora el log-loss. Ser más concurrida no le dice al modelo nada que la distancia a la estación y la demanda no le digan ya.

![Ruta L1: coeficientes contra la penalización. Fuente: elaboración propia con datos de INEGI y SEMOVI.](figuras/seleccion_ruta_l1.png)

**Cómo se lee.** Cada línea es una variable. A la izquierda la penalización es fuerte y casi todas valen cero; al aflojarla, van entrando. La raya marca la penalización que eligió la CV espacial: las que ahí siguen en cero son las que la L1 descarta.

### 3.5 Limpieza y transformación: el `Pipeline`

| Qué | Qué se hizo | Por qué |
|---|---|---|
| **Nulos** | Son pocos: {{ vacios.cierre_hist }} de {{ particion.train }} en `cierre_hist_500`, donde no había cafeterías en 2015 a 500 m, y {{ vacios.censo }} en las variables del Censo. Se imputan con la mediana (la moda en las de sí o no), con una columna que avisa que faltaba | No se pierde ninguna cafetería, y el modelo puede saber que el dato faltaba |
| **Valores atípicos** | No se borra ninguno. En la logística se recortan a los percentiles 1 y 99; los árboles los usan tal cual | Cerca de 1% de los casos por variable pasa del percentil 99, y no se puede distinguir un valor real de un error. A los árboles solo les importa el orden |
| **Duplicados** | Ninguna clave se repite en el DENUE 11/2020. Los que comparten nombre y punto se quedan | Son locales distintos de un mismo mercado (§2.5) |
| **Transformación** | log(1 + x) en los conteos, solo en la logística | Están muy sesgados: muchas zonas con poco y unas cuantas con muchísimo |
| **Normalización** | Estandarización, solo en la logística | La penalización compara coeficientes, y sin la misma escala sería injusta. Los árboles no la necesitan |
| **Encoding** | One-hot en la alcaldía y el subtipo | Son categorías sin orden |

Todo aprende solo del entrenamiento, dentro de un `Pipeline` de scikit-learn [@pedregosa2011sklearn], y en la CV cada fold aprende lo suyo. Si la mediana se calculara con todos los datos, la validación ya habría visto algo que no debía. El detalle por variable está en `04_variables` §11 y §12 y en `atipicos.csv`.

## 4. Fase 4: Modelado

### 4.1 Cómo se eligió

Todos los modelos y los baselines se midieron con los mismos 5 folds espaciales del entrenamiento: los folds se arman por bloques, y del entrenamiento de cada fold se quitan las cafeterías a menos de 1 km de su validación [@roberts2017cv]. Se elige por log-loss, que castiga las probabilidades mal calibradas, porque el VE de la Fase 1 usa la probabilidad y no solo el orden. La regla quedó escrita en el preregistro (§8) antes de entrenar: **gana el menor log-loss, salvo que un modelo más simple quede a menos de un error estándar** (en orden: M1, M2, M3, M4).

- **Baselines:**
    - B0: la misma probabilidad para todas, la tasa del entrenamiento.
    - B1: la población diurna sola, que es la regla simple del inversionista.
    - B1b [Nv2]: la afluencia del Metro.
    - B2a: el score AHP del paper [@nguyen2025].
    - B2b: un modelo de "aquí hay una cadena".
- **Modelos:**
    - M1: una logística con penalización, la referencia más simple. Se lee con razones de momios.
    - M2: un árbol podado, que da reglas legibles.
    - M3: un random forest [@breiman2001], que capta combinaciones sin mucho ajuste.
    - M4a y M4b: LightGBM [@ke2017lightgbm] y XGBoost [@chen2016xgboost], lo que suele funcionar mejor en datos tabulares. Son dos para que el resultado no dependa de una implementación.
    - Sin redes neuronales: con {{ particion.train }} filas en una tabla, el curso recomienda árboles y boosting [@caballero2026].
- **Hiperparámetros,** siempre por CV espacial y nunca con el test:

| Modelo | Qué se ajustó | Cómo |
|---|---|---|
| M1 | La fuerza de la penalización (20 valores) y si es L1 o L2 | CV interna |
| M2 | Profundidad hasta 5 y la poda, entre 20 valores de `ccp_alpha` | CV interna |
| M3 | `max_features` en {√p, 0.3, 0.5} y `min_samples_leaf` en {5, 10, 20, 50}, con 500 árboles | 12 combinaciones |
| M4a y M4b | Tasa de aprendizaje, tamaño de los árboles, submuestreo y regularización, con *early stopping* | 100 pruebas de Optuna [@akiba2019optuna] cada uno |

- **Calibración:** a cada modelo se le prueban Platt y la isotónica [@niculescu2005], ajustadas en 4 folds y medidas en el quinto.

### 4.2 Resultado: gana el random forest

| | Log-loss (± EE) | AUC |
|---|---|---|
| B0, la tasa del entrenamiento | {{ seleccion.b0.log_loss }} ± {{ seleccion.b0.ee }} | {{ seleccion.b0.auc }} |
| B1, la población diurna | {{ seleccion.b1.log_loss }} ± {{ seleccion.b1.ee }} | {{ seleccion.b1.auc }} |
| B1b, la afluencia del Metro [Nv2] | {{ seleccion.b1b.log_loss }} ± {{ seleccion.b1b.ee }} | {{ seleccion.b1b.auc }} |
| B2a, el score del paper | {{ seleccion.b2a.log_loss }} ± {{ seleccion.b2a.ee }} | {{ seleccion.b2a.auc }} |
| B2b, "aquí hay una cadena" | {{ seleccion.b2b.log_loss }} ± {{ seleccion.b2b.ee }} | {{ seleccion.b2b.auc }} |
| M1, logística | {{ seleccion.m1.log_loss }} ± {{ seleccion.m1.ee }} | {{ seleccion.m1.auc }} |
| M2, árbol | {{ seleccion.m2.log_loss }} ± {{ seleccion.m2.ee }} | {{ seleccion.m2.auc }} |
| **M3, random forest (elegido)** | **{{ seleccion.m3.log_loss }} ± {{ seleccion.m3.ee }}** | **{{ seleccion.m3.auc }}** |
| M4a, LightGBM | {{ seleccion.m4a.log_loss }} ± {{ seleccion.m4a.ee }} | {{ seleccion.m4a.auc }} |
| M4b, XGBoost | {{ seleccion.m4b.log_loss }} ± {{ seleccion.m4b.ee }} | {{ seleccion.m4b.auc }} |

*Fuente: elaboración propia con datos de INEGI y SEMOVI (`05_modelado` §3, `reports/tablas/modelos_cv.csv`). CV espacial de 5 folds del entrenamiento.*

- **Ningún baseline ordena.** La regla simple del inversionista (B1) queda por debajo del azar, y el score del paper (B2a) apenas por encima. En la CV, la regla simple tampoco le gana al paper. La prueba formal de H5 es en el test.
- **Los modelos con todas las variables sí ordenan, con poca ventaja.** El menor log-loss es el de M4b, y M3 queda a menos de un error estándar. Por la regla gana **{{ modelo.elegido }}**, un random forest con `max_features` {{ modelo.max_features }}, `min_samples_leaf` {{ modelo.min_samples_leaf }} y {{ modelo.n_variables }} variables.
- **Calibración:** en el fold de medición ningún calibrador mejora a M3: sin calibrar {{ calibrador.m3.sin_calibrar }}, Platt {{ calibrador.m3.platt }} e isotónica {{ calibrador.m3.isotonica }}. Queda **{{ modelo.calibrador }}**.
- **Fugas:** ningún modelo se acerca a la alarma del preregistro (AUC > 0.85).
- **Congelamiento:** el modelo se reentrenó con todo el entrenamiento, y su SHA-256 quedó en el preregistro (§13) y en el tag `modelo-congelado` antes de abrir el test.

![Curva de confiabilidad del modelo elegido en la CV. Fuente: elaboración propia con datos de INEGI y SEMOVI.](figuras/modelos_calibracion.png)

**Cómo se lee.** Sobre la diagonal, lo que el modelo predice es lo que pasa. En la CV queda cerca en el centro, donde está la mayoría, y se separa en los extremos, con pocos casos. En el test la separación fue mayor y la calibración no pasó (§5.4).

### 4.3 La estimación honesta: CV anidada

Elegir el modelo con los mismos folds con que se mide es algo optimista. Por eso, en cada uno de 5 folds externos se repitió **toda** la elección solo con los otros 4: la selección de variables, Optuna, la calibración y la regla de un error estándar (D21). La CV anidada eligió M3 en 3 de los 5 folds (M1 y M4b en los otros dos; `05_modelado` §4).

- **AUC {{ cv.auc }}** (IC t {{ cv.auc_t_inf }} a {{ cv.auc_t_sup }}) y log-loss {{ cv.log_loss }}.
- **En pesos:** abrir al azar tiene un VE de {{ cv.ve_azar }}. Abrir en el 10% de lugares que el modelo ve más seguros lo sube en **{{ cv.dve10 }}** (IC t {{ cv.dve10_t_inf }} a {{ cv.dve10_t_sup }}). En ese 10% sobrevive {{ cv.p_top10 }}, contra {{ cv.supervivencia }} en general.
- **Aun así, el VE del top 10% es de {{ cv.ve_top10 }}**, con un intervalo de {{ cv.ve_top10_t_inf }} a {{ cv.ve_top10_t_sup }}: elegir bien evita pérdidas, pero no vuelve rentable cualquier apertura.
- **Lectura del preregistro:** con el límite t, T0 (límite {{ cv.auc_limite_t }} > 0.5) y N1 (límite {{ cv.dve10_limite_t }} > 0) se cumplen en la CV anidada. Era la segunda fuente de evidencia, por si el test salía dudoso.

### 4.4 Qué pesa

La importancia por permutación en la CV (cuánto empeora el log-loss al barajar cada variable) pone muy arriba a `dist_indep`, la distancia a la cafetería independiente más cercana: {{ importancia.dist_indep }}, contra {{ importancia.dist_cadena }} de la segunda (`dist_cadena`). Le siguen el estrato, el subtipo y el comercio a 500–1,000 m.

Revisamos que no fuera una fuga:

- La cafetería no se cuenta a sí misma, porque se excluye por `id`.
- Si se devuelven al universo los negocios que salieron del directorio en 2020, `dist_indep` casi no cambia: su correlación de rangos con la original es {{ fugas.dist_indep.spearman }} y su AUC se mueve {{ fugas.dist_indep.dauc }} como mucho (`auditoria_fugas.csv`).

Lo que mueve a `dist_indep` es **compartir el punto** (`06_evaluacion` §6.1, solo el entrenamiento). El {{ punto.comparte }} de las cafeterías tiene otra independiente a 5 m o menos, y {{ punto.comparte_plaza }} de ellas está en un centro comercial, mercado o plaza registrado en el DENUE [@inegi_denue_2020_11], contra {{ punto.resto_plaza }} del resto. Las que comparten el punto sobreviven {{ punto.comparte_superv }}, contra {{ punto.resto_superv }}: {{ punto.dif }} más (IC por bloques de {{ punto.dif_inf }} a {{ punto.dif_sup }}). Compartir el punto pesa aun sin plaza registrada ({{ punto.sin_plaza_superv }}). `dist_indep` mide sobre todo "estar en un mercado o plaza" y no competencia. Es asociación, no causa.

## 5. Fase 5: Evaluación

### 5.1 El resultado principal

El test se abrió **una sola vez**, el 2026-12-10 a las 18:13, con el modelo ya congelado (`registro_test.csv`). Son {{ particion.test }} cafeterías de bloques que nunca se usaron para entrenar ni para elegir.

| Criterio principal | Valor en el test | Límite inferior que decide | ¿Se cumple? |
|---|---|---|---|
| **T0:** ordena mejor que el azar | AUC {{ test.auc }} | {{ test.auc_limite_t4 }}, contra 0.5 | {{ criterio.t0 }} |
| **N1:** el 10% mejor calificado gana más que el azar | ΔVE₁₀ de {{ test.dve10 }} | {{ test.dve10_limite_t }}, contra $0 | {{ criterio.n1 }} |

*Fuente: elaboración propia con datos de INEGI y SEMOVI (`06_evaluacion` §2 y §8). Límite t unilateral al 95%, por bootstrap de bloques.*

Con la tabla fijada en el preregistro, esa combinación se lee como **concluyente**. Esa es la lectura oficial, pero **T0 está en el filo** y no la presentamos como una prueba firme:

- Con un intervalo de dos lados, el AUC va de {{ test.auc_t_inf }} a {{ test.auc_t_sup }} y sí incluye el azar.
- **T0 depende de la semilla del bootstrap.** Con 100 semillas distintas se cumple en {{ estabilidad.t0_pasa }} de ellas: el límite va de {{ estabilidad.t0_min }} a {{ estabilidad.t0_max }}, con mediana de {{ estabilidad.t0_mediano }}. Con otra semilla, la lectura oficial pudo haber sido "no concluyente".
- **N1 no depende de ella:** se cumple en {{ estabilidad.n1_pasa }}, con un límite de {{ estabilidad.n1_min }} a {{ estabilidad.n1_max }}.
- Esta revisión se agregó después de ver el resultado. Es exploratoria y no cambia la lectura oficial (`06` §8.1).
- El AUC bajó de {{ cv.auc }} en la CV anidada a {{ test.auc }} en el test.

El modelo no ordena bien toda la ciudad. Donde se distingue es en el extremo: en el 10% mejor calificado sobrevive {{ test.p_top10 }}, contra {{ test.supervivencia }} en general. En los deciles de en medio el orden casi se pierde, y el noveno sobrevive {{ test.decil9 }}, más que varios mejor calificados.

### 5.2 Cuánto vale en pesos

- **Abrir al azar** tiene un VE de {{ test.ve_azar }} por cafetería.
- **Abrir en el 10% mejor calificado** tiene un VE de {{ test.ve_top10 }}. Son {{ test.dve10 }} más (IC t de {{ test.dve10_t_inf }} a {{ test.dve10_t_sup }}).
- **En el 20% mejor,** la ganancia contra el azar baja a {{ test.dve20 }}.

Ese 10% son solo {{ test.n_top10 }} cafeterías. La ventaja sobre el azar se distingue de cero, pero la ganancia en sí no: el intervalo del VE del top 10% va de {{ test.ve_top10_t_inf }} a {{ test.ve_top10_t_sup }}. **El modelo mejora la apuesta; no garantiza que abrir sea rentable.**

![Beneficio total según en qué fracción de las ubicaciones se abre, de mayor a menor probabilidad. Fuente: elaboración propia con datos de INEGI.](figuras/finanzas_curva_beneficio.png)

**Cómo se lee.** La curva suma lo que se gana o se pierde si se abre en las mejor calificadas, una por una. Sube al principio, oscila sin ganar más hasta cerca del 25% y después cae: abrir en más lugares destruye valor.

**La matriz de confusión como estado de resultados.** Con la regla "abrir si la probabilidad pasa de t\*", el modelo aprueba {{ confusion.abiertas }} de las {{ particion.test }} ubicaciones:

| | Sobrevivió | Cerró |
|---|---|---|
| **El modelo dice abrir** | {{ confusion.tp }} aciertos: {{ confusion.gana }} | {{ confusion.fp }} errores: {{ confusion.pierde }} |
| **El modelo dice no abrir** | {{ confusion.fn }} oportunidades perdidas: $0 | {{ confusion.tn }} pérdidas evitadas: $0 |

*Fuente: elaboración propia con datos de INEGI y SEMOVI (`06_evaluacion` §2.1 y §3, `test_confusion.csv` y `finanzas_estado_resultados.csv`). Pesos de 2024.*

**El saldo es de {{ confusion.neto }} a favor.** Abrir en cualquiera de las {{ particion.test }}, en cambio, pierde dinero en promedio ({{ test.ve_azar }} por cafetería). No abrir vale cero: no se gana, pero tampoco se arriesga la inversión. El saldo es la cuenta de este test, no una garantía.

**Sensibilidad.** El supuesto que más mueve el VE del top 10% es la utilidad anual, de {{ tornado.pi_bajo }} con la mitad a {{ tornado.pi_alto }} con el doble. Le sigue la inversión: de {{ tornado.i_bajo }} si cuesta la mitad a {{ tornado.i_alto }} si cuesta el doble. La tasa de descuento pesa menos y no cambia el signo. Por eso la ficha pide los números de cada inversionista.

### 5.3 Contra la intuición y el paper

| Método | AUC en el test | VE del top 10% |
|---|---|---|
| **Modelo** | **{{ test.auc }}** | **{{ test.ve_top10 }}** |
| B1, la población diurna | {{ test.auc_b1 }} | {{ test.ve_top10_b1 }} |
| B2a, el score del paper | {{ test.auc_b2a }} | {{ test.ve_top10_b2a }} |
| B2b, "aquí hay una cadena" | {{ test.auc_b2b }} | {{ test.ve_top10_b2b }} |

*Fuente: elaboración propia con datos de INEGI y SEMOVI (`06_evaluacion` §4).*

- **En AUC, el modelo no le gana a la regla simple** (T2 {{ criterio.t2 }}). La población diurna saca casi lo mismo en el test, aunque en la CV había quedado por debajo del azar ({{ seleccion.b1.auc }}): no es una regla estable.
- **En pesos sí les gana a los tres** (N3 {{ criterio.n3 }}), porque acierta más en el extremo. La diferencia con la regla simple todavía incluye el cero, así que no alcanza la meta.
- **El score del paper ordena como el azar.** H5 se sostiene con la regla del preregistro: su AUC menos el de la población diurna es {{ test.h5 }} (IC t de {{ test.h5_t_inf }} a {{ test.h5_t_sup }}). El intervalo es ancho: no prueba que el paper sea peor, solo que no hay evidencia de que sea mejor.

### 5.4 Métricas de clasificación, los demás criterios y la robustez

**Qué tan bien clasifica,** con la misma regla (abrir si p ≥ t\*):

| Clase | Precision | Recall | F1 |
|---|---|---|---|
| Cierra | {{ clasificacion.cierra_precision }} | {{ clasificacion.cierra_recall }} | {{ clasificacion.cierra_f1 }} |
| Sobrevive | {{ clasificacion.sobrevive_precision }} | {{ clasificacion.sobrevive_recall }} | {{ clasificacion.sobrevive_f1 }} |
| Promedio macro | {{ clasificacion.macro_precision }} | {{ clasificacion.macro_recall }} | {{ clasificacion.macro_f1 }} |
| Promedio ponderado | {{ clasificacion.ponderado_precision }} | {{ clasificacion.ponderado_recall }} | {{ clasificacion.ponderado_f1 }} |

*Fuente: elaboración propia con datos de INEGI y SEMOVI (`06_evaluacion` §2, `test_clasificacion.csv`). Test de {{ particion.test }} cafeterías.*

- **El modelo es cauto.** Descarta a la mayoría de las que cierran (recall de {{ clasificacion.cierra_recall }}), a cambio de dejar pasar a muchas que habrían sobrevivido (recall de {{ clasificacion.sobrevive_recall }}). Es lo que conviene aquí: abrir mal cuesta toda la inversión, y no abrir no cuesta dinero.
- **El accuracy ({{ clasificacion.accuracy }}) dice poco.** Apenas supera a decir siempre "cierra", y no distingue un error caro de uno barato. Por eso decidimos en pesos.
- **Otras métricas:** PR-AUC de "cierra" de {{ test.pr_auc_modelo }}, contra {{ test.pr_auc_b0 }} de la tasa base, y Brier de {{ test.brier }}.
- **Lift:** el mejor 10% sobrevive {{ test.lift1 }} veces lo que el promedio, y el peor, {{ test.lift10 }} veces (`test_deciles.csv`).

**Los demás criterios del preregistro:**

| Criterio | Mínimo | Meta |
|---|---|---|
| N2, el top 10% gana aun con la tasa desfavorable | {{ criterio.n2 }} | {{ meta.n2 }} |
| N3, más VE que los baselines | {{ criterio.n3 }} | {{ meta.n3 }} |
| T1, menos log-loss que la tasa base ({{ test.log_loss }} contra {{ test.log_loss_b0 }}) | {{ criterio.t1 }} | {{ meta.t1 }} |
| T2, más AUC que todos los baselines | {{ criterio.t2 }} | — |
| T3, calibración: ECE de {{ test.ece }}, con un máximo de 0.05 | {{ criterio.t3 }} | {{ meta.t3 }} |
| T4, calidad de la etiqueta | {{ criterio.t4 }} | {{ meta.t4 }} |

**La calibración no pasa.** Las probabilidades sirven para ordenar los extremos, pero no deben leerse como exactas. Por eso la ficha da cada probabilidad con un rango, y no como un número exacto.

**Robustez (exploratoria).** El mismo modelo, reentrenado con cada variante:

- Sin la alcaldía, el AUC es {{ robustez.sin_alcaldia }}; con 500 personas en los negocios de "251 y más", {{ robustez.p500 }}; con las otras dos formas de enlazar la etiqueta, {{ robustez.rs }} y {{ robustez.rc }}.
- **En las {{ robustez.cafe_n }} que se identifican como café por palabras clave, el AUC es {{ robustez.cafe }}.** Es el resultado más débil, y es el negocio que más le importa al cliente.
- Las cafeterías nuevas cierran {{ robustez.cierre_nuevas }} y las que ya existían, {{ robustez.cierre_viejas }}. Mezclarlas habría dado un AUC más alto solo por distinguir viejas de nuevas, que no es la pregunta.

### 5.5 ¿Habría servido en otra época? El backtest [Nv2]

Es la prueba más parecida a usar el modelo de verdad. Se entrenó otro modelo **solo con cafeterías que abrieron de 2010 a 2014**, se congeló, y después de abrir el test se evaluó en las {{ cohorte.n }} de la cohorte A, que abrieron de 2016 a 2019 y vivieron la pandemia. El diseño y la lectura quedaron escritos antes de entrenarlo (preregistro §12).

- **Ordena mejor que el azar:** AUC de **{{ backtest.auc }}**, con un límite inferior de {{ backtest.auc_limite_t }}. Aquí el margen sobre 0.5 no es dudoso, porque hay casi cinco veces más cafeterías que en el test.
- **Vale dinero:** el 10% mejor calificado gana {{ backtest.dve10 }} más que el azar por cafetería (IC t de {{ backtest.dve10_inf }} a {{ backtest.dve10_sup }}).
- **Casi acierta el nivel:** la supervivencia que predice se desvía {{ backtest.deriva }} de la observada, con un ECE de {{ backtest.ece }}.
- **Las reglas simples no sirven tampoco aquí:** la población diurna tiene un AUC de {{ backtest.b1 }} y el score del paper, {{ backtest.b2a }}.
- **Las dos variables que más pesan son las mismas en las dos épocas:** la distancia a otra cafetería independiente y el tamaño del negocio.

Dos límites: la etiqueta de ese modelo no se auditó, y sus cafeterías están en las mismas zonas que las que evalúa. Prueba que la señal aguanta **otra época**, no otra ciudad. No cambia la lectura del test (§5.1), pero la respalda con un modelo que aprendió de otras cafeterías. No es una evidencia del todo independiente: las {{ cohorte.n }} incluyen a las del test y a las de la CV anidada.

### 5.6 Qué aprendió el modelo

![Cuánto mueve cada variable la probabilidad, en promedio, en el test (SHAP). Fuente: elaboración propia con datos de INEGI y SEMOVI. Asociación, no causa.](figuras/interpretacion_shap.png)

- **La distancia a otra cafetería independiente es la que más pesa,** por SHAP [@lundberg2017shap] y por permutación. Barajarla empeora el log-loss del test en {{ importancia_test.dist_indep }}, casi lo mismo que en la CV ({{ importancia.dist_indep }}): el patrón se repite en zonas que el modelo no vio. Como se explicó en la §4.4, mide sobre todo compartir el punto en un mercado o plaza.
- **El tamaño del negocio es la segunda por permutación** ({{ importancia_test.estrato }}): las de 6 personas o más salen mejor que las de 0 a 5. Eso lo decide el dueño, no la ubicación.
- Las demás mueven poco cada una. No hay un "ingrediente secreto" de la ubicación.

![Dependencia parcial de las cinco variables con mayor importancia en el test. Fuente: elaboración propia con datos de INEGI y SEMOVI. Asociación, no causa.](figuras/interpretacion_pdp.png)

La probabilidad baja de más de 0.5 a cerca de 0.42 entre compartir el punto y tener la siguiente independiente a unos 75 m, y después casi no cambia. Las líneas de las demás variables son casi planas.

### 5.7 A quién podría perjudicar

El riesgo es que el modelo descarte de forma sistemática a las zonas de menor nivel socioeconómico. Se revisó en el test por quintil de escolaridad y por alcaldía (`etica_*.csv`):

- **La zona de menor escolaridad es la que menos se recomienda** ({{ etica.q1_rec }} de sus ubicaciones, contra {{ etica.q5_rec }} en la de mayor). No parece un error del modelo: ahí predice {{ etica.q1_p }} y se observó {{ etica.q1_obs }}. El quintil 4, de escolaridad alta, se recomienda casi igual de poco ({{ etica.q4_rec }}).
- **Donde sí se equivoca es en la de escolaridad media y en la de mayor,** en sentido pesimista: en el quintil 3 predice {{ etica.q3_p }} y sobrevivió {{ etica.q3_obs }}; en el 5, {{ etica.q5_p }} y {{ etica.q5_obs }}.
- **En Cuauhtémoc es demasiado pesimista:** esperaba {{ etica.cuauhtemoc_p }} y sobrevivió {{ etica.cuauhtemoc_obs }} de {{ etica.cuauhtemoc_n }}. Ahí descarta lugares que sí funcionan.

Son grupos chicos y sin intervalo, así que indican dónde vigilar, no una conclusión. El mapa no debe usarse para negar crédito o permisos en una zona.

**El riesgo de usarlo a gran escala.** Si muchos inversionistas siguen el mismo mapa, abrirían en las mismas zonas, que suelen ser las más comerciales. Eso podría encarecer la renta, empujar la gentrificación y dejar sin inversión a las zonas con baja calificación o en gris. También invalidaría las predicciones, porque el modelo supone que la competencia es la que ya existe. Por eso es un apoyo para una decisión individual, y una zona en gris significa "no sabemos", no "no conviene".

### 5.8 ¿Es creíble tanta mortalidad? Comparación con el INEGI [Nv2]

Llevado a tasa anual, la cohorte A cierra {{ edn.a_cierre }} y la B {{ edn.b_cierre }}. El INEGI reporta {{ edn.inegi_2023 }} al año para los servicios de todas las edades [@inegi_edn2023] y {{ edn.primer_anio }} en el primer año de vida [@inegi_evn2015]. Las dos cohortes quedan en medio, como se espera de negocios jóvenes que ya pasaron sus primeros meses. Los periodos y los giros no son idénticos: es una prueba de que el orden de magnitud es razonable.

### 5.9 ¿Una cadena cerca perjudica? Double ML [Nv3]

El modelo ordena lugares, pero no dice por qué unos duran más. Para H1 se estimó el **efecto** de tener una cadena a 250 m o menos con Double Machine Learning [@chernozhukov2018dml]: se quita, de la supervivencia y de la presencia de la cadena, todo lo que explican las demás variables del lugar, y se comparan los sobrantes.

- **Resultado:** {{ dml.principal }} de supervivencia (IC de {{ dml.principal_inf }} a {{ dml.principal_sup }}). Excluye el cero por muy poco. La comparación simple daba {{ dml.ingenua }}.
- **El signo se mantiene en todas las variantes,** aunque con radios de 200 y 300 m el intervalo incluye el cero ({{ dml.r200 }} y {{ dml.r300 }}).
- **El placebo sale en cero:** una cadena a entre 1 y 2 km, donde no debería haber efecto, da {{ dml.placebo }} (IC de {{ dml.placebo_inf }} a {{ dml.placebo_sup }}). El intervalo es ancho, así que no descarta toda confusión.
- **Vale para las zonas comerciales.** El {{ dml.recortadas }} de las cafeterías se excluye porque está donde casi nunca hay una cadena con qué comparar.

H1 se inclina hacia la **canibalización**, sin quedar demostrada. Para leerlo como causa hay que suponer que medimos todo lo que atrae a una cadena y además afecta la supervivencia. La renta del local, por ejemplo, no la tenemos.

### 5.10 La respuesta al cliente

**¿Dónde conviene abrir?** El modelo no señala un lugar ganador, pero sí una lista corta mejor que el azar. La ubicación explica una parte pequeña de la supervivencia; el resto probablemente depende de cosas que no medimos, como la renta, el producto o el servicio.

**Decisión:** se despliega **como filtro para descartar y hacer una lista corta**, con sus avisos, y no como una decisión automática. Lo sostienen tres mediciones que apuntan al mismo lado, aunque comparten cafeterías: la CV anidada, el test y el backtest. Lo limitan los dos criterios que no se cumplieron, T2 y T3, y el poco margen de T0.

## 6. Fase 6: Despliegue

### 6.1 El mapa

El mapa está publicado en <https://maip-fred.github.io/Proyecto_CafeteriasML/>. Divide la ciudad en {{ mapa.celdas }} hexágonos y da para cada uno la probabilidad de sobrevivir, el valor esperado en pesos y las tres razones que más pesan. Usa un modelo con los mismos hiperparámetros, reentrenado con las {{ cohorte.n }} cafeterías y con los datos de 2025.

![Probabilidad de sobrevivir cinco años. En gris, donde el modelo no da calificación. Fuente: elaboración propia con datos de INEGI (DENUE 05/2025, Censo 2020) y SEMOVI.](figuras/mapa_p.png)

- **El {{ mapa.fuera }} del mapa está en gris, a propósito.** Son lugares sin cafeterías parecidas entre las que el modelo vio, sobre todo en el sur de la ciudad [@meyer2021aoa]. Ahí solo estaría adivinando.
- **Donde sí califica, conviene abrir en {{ mapa.conviene }} de los hexágonos** ({{ mapa.conviene_n }} de {{ mapa.con_soporte }}). La proporción más alta está en Cuauhtémoc ({{ mapa.cuauhtemoc }}).
- **Se queda corto en los mercados y plazas.** Compartir el punto con otra cafetería es la señal más fuerte del modelo y le ocurre a {{ mapa.punto_cohorte }} de la cohorte, pero solo a {{ mapa.punto_celdas }} hexágonos, porque el mapa mide su centro. Un local en un mercado se evalúa con la ficha y su coordenada exacta.
- **Casi no depende de la edición del directorio.** Con el DENUE 11/2026, el orden de los hexágonos se parece {{ mapa.sens_spearman }} (correlación de rangos) y la decisión cambia en {{ mapa.sens_cambia }}.

### 6.2 La ficha de una ubicación

Para una coordenada y un perfil de negocio, la ficha da la probabilidad con un rango, el valor esperado, la decisión, las tres razones y si el punto queda fuera de lo que el modelo vio. Acepta la inversión y la utilidad de cada inversionista, porque son los supuestos que más cambian la respuesta (§5.2). Se usa desde la línea de comando: `just ficha 19.35 -99.1622`.

### 6.3 Cómo se integra en producción

El modelo trabaja **por lotes**: cada vez que sale una edición del DENUE se recalcula toda la ciudad y se publica el mapa. No hace falta calificar en tiempo real, porque el directorio cambia dos veces al año.

| Paso | Qué pasa | Estado |
|---|---|---|
| 1. Entran los datos | Se baja la edición nueva y se comprueba que el archivo esté completo y con las columnas de siempre | Funciona |
| 2. Se calculan las variables | Con el mismo código del entrenamiento, para que signifiquen lo mismo | Funciona |
| 3. Se califica | El modelo da la probabilidad de cada hexágono, se pasa a pesos y se marca lo que queda fuera de soporte | Funciona |
| 4. Se publica | Si las pruebas pasan, el mapa se sube a GitHub Pages. Es un sitio estático: no necesita servidor ni cuesta | Funciona |
| 5. Se consulta | El inversionista descarta zonas en el mapa y evalúa cada local con la ficha | Funciona; la ficha, por línea de comando |
| 6. Ficha en línea | Un formulario web que pida la dirección, la inversión y la utilidad, y llame a la misma función de la ficha | Propuesta |

El paso de una edición a otra ya se probó: el mapa se rehízo con el DENUE 11/2026 (§6.1). Cada versión del modelo lleva su etiqueta en el repositorio y su SHA-256, así que siempre se puede volver a la anterior. La ficha técnica, con sus usos previstos y no previstos, está en `model_card.md` [@mitchell2019modelcards].

### 6.4 Mantenimiento: cómo se sabría que el modelo ya no sirve

**El problema:** saber si el modelo se degradó tarda cinco años, porque hay que esperar a ver quién cerró. Por eso se vigila en dos tiempos: lo que cambia en la ciudad, con cada edición, y los aciertos, con cada Censo Económico.

| Qué se vigila | Cuándo | Señal de alarma | Qué se hace |
|---|---|---|---|
| Las 10 variables que más pesan (PSI) | Cada edición del DENUE | 0.10, alerta; 0.25, acción | Revisar la variable; si son varias, reentrenar |
| Los datos: conteos, coordenadas y columnas | Cada edición del DENUE | Cambian más de 5%, o cambia el formato | Corregir la lectura antes de publicar |
| Los aciertos: AUC y log-loss | Cada Censo Económico; el próximo, en 2029 | El AUC ya no le gana al azar, con la regla de T0 | Reentrenar con la cohorte nueva |
| La calibración (ECE) | Cada Censo Económico | Más de 0.05; hoy es {{ test.ece }} | Recalibrar; mientras tanto, la ficha da un rango |
| El negocio: t\* | Cuando cambien los costos o la utilidad | Se mueve más de 0.05 | Actualizar los supuestos y el mapa |

**La primera revisión ya está hecha.** Se comparó a las cafeterías que entraron al directorio entre 2020 y 2025 con las de la cohorte, con el PSI [@yurdakul2018psi]. De las 48 variables, {{ psi.estables }} están estables, {{ psi.alerta }} en alerta y {{ psi.accion }} piden acción. **Las diez que más pesan en el modelo están estables,** así que se puede usar hoy. Una de las dos que piden acción, la afluencia del Metro, no entra al modelo; la otra, el crecimiento de la zona, casi no pesa.

## 7. Limitaciones

- **La etiqueta mide el directorio, no el local.** `y_id` dice si el registro del INEGI sigue en el DENUE 05/2025. La auditoría manual en Street View acota el error: las cuatro cifras de precision y recall van de {{ auditoria.recall_sobrevivio }} a {{ auditoria.recall_cerro }} (§2.4). Cerca de 1 de cada 20 etiquetas está mal, y eso pone un techo a cualquier modelo.
- **Truncamiento.** Solo vemos las cafeterías que llegaron vivas a un levantamiento del DENUE. Las que abrieron y cerraron entre dos levantamientos nunca aparecen. Por eso la probabilidad del modelo no incluye la mortalidad de los primeros meses, y el VE es una **cota superior** (§1.2).
- **El COVID.** La cohorte A abrió entre 2016 y 2019, y su horizonte de cinco años incluye la pandemia. El modelo aprende de un periodo atípico. El backtest mide cuánto se sostiene un modelo entrenado antes del COVID, y se sostuvo (§5.5).
- **Poder del test.** El test tiene {{ particion.test }} cafeterías en 12 bloques. El efecto mínimo que N1 detecta con 80% de poder es de {{ negocio.mde_n1 }}, y la meta de 10 puntos tiene un poder de {{ negocio.poder_meta }}. N1 se cumplió, pero con un intervalo muy ancho; por eso también se reporta la CV anidada (§4.3). Con tan pocos bloques, el bootstrap percentil resultó optimista, y T0 y N1 se deciden con el límite t, calibrado por simulación (§1.3).
- **Supuestos financieros.** La inversión y la utilidad son promedios de la clase en los Censos Económicos 2019 [@inegi_ce2019], no las de un local concreto. La sensibilidad (§5.2) muestra cuánto cambia la decisión con cada supuesto, y la ficha acepta los números propios del inversionista (§6.2).
- **La clase 722515 es mixta.** Junta cafeterías con fuentes de sodas, neverías y refresquerías. En 11/2019 además incluía cientos de clubes de nutrición, que el INEGI reclasificó en 2020. Por eso la competencia y las cadenas se miden con la clasificación de 11/2020.
- **Puntos compartidos.** En mercados y plazas, muchos negocios tienen la misma coordenada: {{ calidad.cafes_compartido }} de las cafeterías del entrenamiento comparte el punto con 3 o más negocios (§2.5). Los conteos por anillo no se ven afectados, pero la distancia mínima encuentra "vecinas" a 0 m. Por eso `dist_indep` mide sobre todo estar en un mercado o plaza (§4.4). Teníamos anotado evaluar "está en un mercado o plaza" como variable candidata y no lo hicimos antes de congelar la lista. Agregarla después de ver la CV habría roto el preregistro, así que queda como la primera mejora a futuro.
- **t0 con la edición 11/2020.** Las variables se miden con el DENUE 11/2020 sin las altas posteriores a 2019, porque es la edición que trae los resultados definitivos de los Censos Económicos 2019. A esa edición le faltan los negocios que cerraron en 2020 antes del levantamiento. Devolverlos al universo cambia muy poco cada variable (`auditoria_fugas.csv`; para `dist_indep`, §4.4).
- **Asociación, no causa.** El modelo dice dónde han sobrevivido más las cafeterías, no qué haría sobrevivir a una nueva. La pregunta causal de H1, si una cadena cerca ayuda o perjudica, se aborda en la §5.9, con sus propios supuestos.
- **Dominio de aplicabilidad.** Las zonas de la ciudad que no se parecen a ninguna del entrenamiento quedan fuera de soporte, y el mapa las marca (§6).

## 8. Conclusiones y recomendaciones

1. **La ubicación dice algo sobre quién sobrevive, pero poco.** El modelo ordena mejor que el azar en la CV anidada, en el test y en el backtest, siempre con un AUC entre 0.54 y 0.58. No encontramos una fórmula.
2. **El modelo sirve como filtro.** En el 10% mejor calificado sobrevive {{ test.p_top10 }}, contra {{ test.supervivencia }}, y eso vale {{ test.dve10 }} por cafetería frente a elegir al azar. No garantiza ganar.
3. **Abrir en cualquier lugar pierde dinero en promedio,** y ninguna regla simple lo arregla de forma confiable.
4. **Parecerse a donde hay cadenas no es sobrevivir.** El score publicado ordena como el azar cuando se mide contra cierres reales.
5. **Los mercados y plazas merecen atención.** Compartir el punto con otra independiente va con {{ punto.dif }} más de supervivencia. Es asociación, no causa.

**Recomendaciones para quien va a abrir:**

1. Usar el mapa para **descartar** zonas y hacer una lista corta, no para escoger el local.
2. Evaluar cada local de esa lista con la **ficha**, su coordenada exacta y **sus propios números** de inversión y utilidad.
3. Incluir locales en mercados y plazas en la lista, y tener cautela junto a una cadena en zonas comerciales.
4. Completar con lo que el modelo no ve: la renta, el producto y una visita al lugar.

**Qué sigue para el proyecto:** agregar "está en un mercado o plaza" como variable, conseguir rentas comerciales, auditar la etiqueta de la cohorte 2010–2014 y reentrenar con el Censo Económico de 2029.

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
