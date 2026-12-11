# Bitácora del proyecto, en lenguaje natural

Este archivo cuenta, fase por fase y sin jerga, qué hicimos, por qué y qué aportó. De aquí salió el [`README.md`](../README.md), que es el resumen; esto es la historia completa.

**Reglas:**

- Al cerrar cada fase se agrega una entrada al final, con la plantilla de la sección 1.3 de `PLAN.md`.
- Se escribe para alguien que no estudió minería de datos.
- Las entradas anteriores no se reescriben. Si algo cambió, se agrega una nota fechada.

---

## Antes de empezar: la propuesta y la verificación de los datos (2026-12-07 a 2026-12-08)

**En una frase:** definimos qué problema vamos a resolver y comprobamos que los datos públicos para resolverlo de verdad existen.

**Qué hicimos:**

- Escribimos la propuesta del proyecto. La primera versión se revisó contra todos los requisitos del profesor y contra un artículo académico que ya intentó resolver un problema parecido, y así salió una segunda versión más rigurosa.
- Leímos completo ese artículo. Su "éxito" consiste en parecerse a donde ya se instalan las grandes cadenas, no en sobrevivir. Por eso decidimos medir algo distinto: si las cafeterías nuevas siguen abiertas cinco años después.
- Encontramos en el portal del INEGI las 26 versiones publicadas del directorio de negocios de la Ciudad de México, de 2010 a noviembre de 2026, y descargamos las que vamos a usar.
- Revisamos si se puede seguir a un mismo negocio de una versión a otra. Se puede, porque cada negocio conserva su número de identificación, salvo en la versión de 2010, que no lo trae.
- Verificamos que existen las demás fuentes: el Censo de Población por zona, las estaciones del Metro y del Metrobús, y los Censos Económicos, que dicen cuánto vende y cuánto gasta una cafetería típica.
- Escribimos el plan completo del proyecto (`PLAN.md`) y le pedimos a un revisor independiente que lo revisara de principio a fin. Corregimos los 43 puntos que encontró.

**Por qué lo hicimos:** antes de construir cualquier modelo había que asegurarse de que la pregunta se puede contestar con datos reales. Si no hubiera forma de saber qué cafeterías cerraron, el proyecto no tendría sentido.

**Qué encontramos** (`PLAN.md`, secciones 4.2 y 4.3):

- **Muchas cafeterías nuevas.** Entre las versiones de 2015 y 2020 del directorio (es decir, entre los censos de 2014 y 2019) aparecieron unas 3,100 cafeterías independientes nuevas que seguían abiertas en 2019. El mínimo que nos pusimos para que el estudio valga la pena era 1,000.
    - En la estadística oficial, "cafetería" incluye también neverías, juguerías y fuentes de sodas. Solo 4 de cada 10 son cafeterías en sentido estricto.
- **La mitad no llegó a 2025.** Cerca de la mitad de esas cafeterías nuevas ya no aparecía en 2025.
    - Entre 2020 y 2025 siguieron abiertas el 69% de las que ya existían en 2015, contra el 51% de las nuevas.
    - Abrir un negocio nuevo es arriesgado, y esa es justo la decisión que queremos ayudar a tomar.
- **El número de identificación es estable.** Casi ningún negocio "desaparece" solo por cambiar de número.
    - Pero de los negocios que conservan su número, 4 de cada 10 aparecen con otro nombre. Puede ser una corrección o un negocio distinto en el mismo local, y lo vamos a revisar a mano.
- **Lo que gana una cafetería pequeña.** En promedio, una cafetería de 0 a 10 personas vendía unos $890 mil al año en 2018. Después de pagar insumos, renta y sueldos le quedaban unos $245 mil, sin contar el trabajo del propio dueño.
    - Si a eso le restamos lo que valdría el trabajo del dueño y su familia, apenas alcanza para recuperar lo que cuesta abrir.
    - Dicho de otro modo: en promedio, abrir es casi una apuesta pareja. La diferencia la hace elegir bien el lugar, y eso es lo que el proyecto quiere medir.

**Qué le aporta al proyecto:** sabemos que, con datos, podemos saber qué cafeterías siguieron abiertas y cuáles cerraron, que es justo lo que el modelo va a aprender a predecir. Y hay suficientes casos para entrenarlo y evaluarlo con honestidad.

**Cómo ayuda al cliente:** quien quiera abrir una cafetería va a recibir una recomendación basada en lo que de verdad les pasó a miles de cafeterías parecidas, no en intuiciones.

**Decisiones que tomamos y por qué:**

- El cliente es una persona que invierte en su propia cafetería pequeña. El 97% de las cafeterías de la ciudad tienen 10 personas o menos.
- Medimos cinco años porque es lo que separa un Censo Económico del siguiente.
- El mapa usará hexágonos de unos 350 metros de ancho, más o menos lo que una persona camina en cinco minutos.
- El mapa usará la versión de 2025 del directorio y no la de 2026. Las versiones intermedias casi no borran a los negocios pequeños que cerraron, y contaríamos como competencia a cafeterías que ya no existen.

**Qué salió mal o nos sorprendió:**

- Las versiones de 2015 y 2010 no estaban donde esperábamos en el portal del INEGI. Hubo que encontrarlas en la lista completa de archivos que publica el propio portal.
- La versión de 2010 no trae número de identificación, y muchos nombres repetidos son genéricos ("jugos y licuados") y no cadenas.
- Todavía no encontramos los Censos Económicos 2024 con el detalle que necesitamos. Si no aparecen, usaremos los de 2019 actualizados por inflación.
- Hay versiones de 2026 que no conocíamos. Nos sirven para medir cuánto ha cambiado la ciudad y para vigilar el modelo.

**Qué propuso la IA y qué hicimos con eso:**

- La IA propuso el rediseño de la propuesta, encontró las versiones históricas del directorio y escribió el plan.
- Un segundo revisor, también de IA, encontró 43 problemas en el plan, entre ellos cuatro graves; los corregimos todos.
- El equipo decidió el cliente, los niveles del proyecto y que el repositorio lo crea el equipo.

**Dónde está:** `propuesta/` (la propuesta v2 en Markdown y PDF), `PLAN.md` (secciones 3 y 4) y `data/raw/` (los archivos descargados, que no se suben al repositorio).

## Nota: de dónde salen las cifras y cómo citamos (2026-12-08)

**Qué hicimos:** revisamos cada número de la propuesta y del plan que no fuera nuestro y le pusimos su fuente. Las citas siguen el formato APA y se generan solas a partir de una lista única de referencias (`referencias.bib`), así que no se puede citar algo que no esté en la lista.

**De dónde salen las cifras de la entrada anterior:**

- Las cifras de cafeterías que abrieron, cerraron, cambiaron de nombre o se movieron son **cálculos nuestros** con el Directorio Estadístico Nacional de Unidades Económicas (DENUE) del INEGI, ediciones 2010, 2015, 11/2020 y 05/2025.
- Lo que vende y gana una cafetería pequeña, y el 97% de cafeterías con 10 personas o menos, son **cálculos nuestros** con los Censos Económicos 2019 del INEGI.
- El ancho de los hexágonos sale de la tabla oficial del sistema H3. Los cinco minutos caminando salen de un estudio sobre la velocidad normal al caminar (Bohannon, 1997).

**Qué salió mal o nos sorprendió:**

- Habíamos escrito que la Línea 7 del Metrobús abrió en 2021. En realidad empezó a operar el 28 de febrero de 2018. Ya está corregido.
- El nombre de la norma del INEGI que define la clave de cada negocio estaba mal. Ya está corregido.
- La tasa con la que traemos a valor presente las ganancias futuras (8% real) tenía una parte que no venía de ninguna fuente.
    - Con datos de Banxico y de un profesor de finanzas que publica las primas de riesgo de cada país (Damodaran), la tasa sale cerca de 10%.
    - Con 10%, abrir una cafetería en un lugar cualquiera deja de convenir en promedio, y elegir bien el lugar se vuelve todavía más importante.
    - El equipo decidirá cuál usar (decisión pendiente P5).

**Qué propuso la IA y qué hicimos con eso:** la IA buscó y verificó las fuentes, y encontró los dos errores y la tasa sin respaldo. El equipo decide la tasa.

**Dónde está:** `FUENTES.md` (las reglas, el registro de cada cifra y la lista completa de referencias), `referencias.bib` y la sección de referencias de la propuesta.

**Actualización del mismo día (2026-12-08):**

- El equipo eligió la tasa de **10%**.
    - Con eso, una cafetería pequeña necesita al menos 53% de probabilidad de seguir abierta cinco años para que convenga abrirla.
    - En promedio sobreviven 51%. Abrir en un lugar cualquiera deja, en promedio, una pequeña pérdida (unos $15 mil), y elegir bien el lugar es lo que hace la diferencia.
- Ya tenemos repositorio público en GitHub: https://github.com/maip-fred/Proyecto_CafeteriasML

## Fase 1: entendimiento del negocio (2026-12-08 a 2026-12-09)

**En una frase:** calculamos con datos oficiales cuánto vende, cuánto cuesta abrir y cuánto gana una cafetería pequeña de la CDMX. También dejamos escrito, antes de ver los resultados, qué tendría que lograr el modelo para que valga la pena.

**Qué hicimos:**

- Con los Censos Económicos 2019 describimos al cliente: la cafetería de hasta 10 personas, que son 97 de cada 100 en la ciudad.
- Calculamos cuánto gana al año una cafetería así y cuánto cuesta abrirla. A la ganancia le descontamos el trabajo que el dueño y su familia hacen sin cobrar sueldo.
- Pasamos todo a pesos de 2024 con el índice de precios al consumidor (INPC) del INEGI. Lo bajamos de su servicio oficial y lo comparamos con sus boletines.
- Calculamos qué tan probable tiene que ser que siga abierta para que convenga abrir, y cuánto cambia esa cifra si nos equivocamos en los supuestos.
- Escribimos los criterios de éxito y cuánta evidencia podremos reunir, antes de ver los datos de prueba.

**Por qué lo hicimos:** para que el modelo responda una pregunta de negocio en pesos, y para no acomodar los criterios a los resultados después de verlos.

**Qué encontramos:**

- Una cafetería pequeña vende unos $1.2 millones al año y gana unos $246 mil. Abrirla cuesta unos $493 mil (pesos de 2024; `reports/tablas/supuestos_financieros.csv`).
- Solo conviene abrir si la probabilidad de seguir abierta cinco años es de al menos 53%. Con la etiqueta provisional, en promedio sobreviven 48 de cada 100. Abrir en un lugar al azar no conviene: lo que vale es elegir bien el lugar.
- Las ventas y la inversión cambian mucho de una alcaldía a otra, pero se mueven juntas. Por eso ese 53% casi no cambia: queda entre 38% y 65% en 9 de 10 alcaldías.
- Si el modelo sube en 10 puntos la probabilidad de seguir abierta, cada inversionista gana en promedio unos $93 mil.
- Con unas 670 cafeterías de prueba, una mejora de 10 puntos en las mejores ubicaciones se detectaría solo la mitad de las veces. Por eso agregamos una prueba que usa todas las cafeterías de prueba.

**Qué le aporta al proyecto:** las fases 4 y 5 usan estas cifras para convertir las predicciones en pesos y para juzgar el modelo con criterios que ya quedaron fijos.

**Cómo ayuda al cliente:** le dice cuánto arriesga, cuánto puede ganar y qué tan seguro tiene que estar del lugar antes de abrir.

**Decisiones que tomamos y por qué** (en la tabla de decisiones de `PLAN.md`):

- **D18:** el criterio de robustez (N2) se mide con una tasa de interés alta y un horizonte corto.
- **D19:** usamos el Censo de 2019, porque el de 2024 no se puede descargar.
- **D20:** la clave secreta de la auditoría se publica al terminarla, para que cualquiera pueda repetirla.
- **D21:** agregamos una prueba que usa todas las cafeterías de prueba, y una segunda evidencia con el entrenamiento.

**Qué salió mal o nos sorprendió:**

- El criterio de robustez, como lo habíamos escrito, era imposible de cumplir aunque el modelo fuera perfecto. Lo encontramos antes de ver los datos y lo cambiamos.
- El INEGI no tiene un archivo descargable del INPC, y una de sus páginas se quedó en julio de 2024. Lo bajamos de su servicio oficial con una clave gratuita.
- **Nota del 2026-12-08 sobre la entrada anterior:** el 51% de supervivencia promedio era un cálculo preliminar. Con la etiqueta del Gate 0, que todavía espera la auditoría, es de 48%.

**Qué propuso la IA y qué hicimos con eso:** la IA hizo los cálculos, encontró el criterio imposible y propuso D18 a D21. El equipo las revisó y las aprobó.

**Dónde está:**

- `notebooks/01_negocio.ipynb`;
- `reports/tablas/supuestos_financieros.csv` y `negocio_*.csv`;
- `reports/figuras/negocio_*.png`;
- `preregistro.md`, secciones 1, 2, 9 y 10;
- `data/manual/inpc_mensual.csv`.

## Gate 0: la etiqueta pasa la auditoría (2026-12-08 a 2026-12-10)

**En una frase:** comprobamos a mano, en Street View, si lo que dice el directorio del INEGI sobre qué cafeterías siguen abiertas coincide con la realidad, y sí coincide: en más de 93 de cada 100 casos.

**Qué hicimos:**

- Elegimos al azar 200 cafeterías nuevas y las revisamos en Street View, sin saber qué decía el algoritmo de cada una. Tomamos más casos de los grupos donde el algoritmo se podía equivocar más.
- Una persona de fuera del equipo revisó otra vez 40 de esos casos.
- Comparamos lo que vimos con las cuatro formas de medir si una cafetería sobrevivió, y elegimos la que dicta la regla que habíamos fijado antes.

**Por qué lo hicimos:** el modelo aprende de la etiqueta. Si el directorio dijera "abierta" de cafeterías que ya cerraron, el modelo aprendería eso y no la supervivencia real.

**Qué encontramos:**

- La forma más simple de medir, "la misma clave del INEGI sigue a menos de 120 m", acierta en más de 93% de los casos, tanto en las que cerraron como en las que sobrevivieron (`reports/tablas/gate0_condicion1.csv`). Es la etiqueta del proyecto.
- Con esa etiqueta, de las 3,345 cafeterías nuevas, 45 de cada 100 seguían abiertas cinco años después. Para que convenga abrir hacen falta 53: abrir al azar no conviene, y el valor está en elegir bien el lugar.
- Cuando la clave sigue pero el nombre y el dueño cambian (los "posibles reemplazos"), la mayoría de las veces (12 de 17 verificables) era la misma cafetería con otro nombre.
- La medida de respaldo, "hay alguna cafetería a 70 m", no sirve como etiqueta: en una zona con muchas cafeterías casi siempre hay una cerca, aunque la nuestra haya cerrado.

**Qué le aporta al proyecto:** una etiqueta validada contra la realidad, que es lo que le faltaba al paper de referencia.

**Cómo ayuda al cliente:** las probabilidades del modelo van a hablar de cierres reales, no de errores del directorio.

**Decisiones que tomamos y por qué:** la etiqueta la eligió la regla escrita antes de la auditoría (`PLAN.md` §7.4); no la elegimos nosotros al ver los resultados.

**Qué salió mal o nos sorprendió:**

- La hoja pedía el año de cada imagen de Street View, pero todos anotamos los años de las ediciones del INEGI (2020 y 2025). No cambia ninguna cifra, pero no podemos fechar los casos dudosos.
- Las dos revisiones de los 40 casos dobles coincidieron en todo, hasta en la confianza, y las fechas de la segunda no cuadran con la primera. Lo dejamos escrito tal cual (`PLAN.md` §7.4); como no hubo desacuerdos, el resultado usa la primera revisión y no depende de la segunda.
- El notebook del Gate 0 tenía un error en una parte que nunca se había corrido, porque la auditoría estaba vacía. Se corrigió.

**Qué propuso la IA y qué hicimos con eso:**

- La IA preparó la muestra, las hojas y el cálculo.
- Al importar las hojas, revisó si había señales de que no fueran independientes y las planteó. Una de sus preocupaciones estaba mal razonada, y lo reconoció.
- El equipo explicó cómo se hizo la auditoría. Todo quedó documentado en `bitacora/uso_ia.md`.

**Dónde está:**

- `notebooks/02_enlace_etiqueta.ipynb`;
- `data/manual/auditoria_*.csv`;
- `reports/tablas/gate0_*.csv`;
- `preregistro.md` §3.



## Fase 2: entendimiento de los datos (2026-12-09 a 2026-12-10)

**En una frase:** revisamos qué tan buenos son los datos y vimos si nuestras ideas sobre qué hace que una cafetería cierre se notan a simple vista. Casi ninguna se nota.

**Qué hicimos:**

- Separamos y sellamos una parte de las cafeterías (el "test") antes de mirar nada, para que la evaluación final sea honesta.
- Revisamos cada edición del directorio del INEGI: datos faltantes, negocios ubicados fuera de la ciudad, fechas incompletas y negocios que comparten el mismo punto.
- Con la etiqueta ya validada en el Gate 0, comparamos las cafeterías que cerraron con las que sobrevivieron, una idea a la vez: cadenas cerca, oficinas, teléfono o página web, la historia de cierres de la zona y la competencia.

**Por qué lo hicimos:** antes de entrenar un modelo hay que saber si los datos son confiables y qué esperamos encontrar. Así un resultado raro se nota.

**Qué encontramos:**

- Los datos son consistentes entre ediciones. Hay dos problemas de ubicación (un error que pone negocios en el océano Pacífico y muchos negocios en puntos compartidos), y ninguno afecta a la cohorte.
- **Ninguna de nuestras ideas separa por sí sola a las cafeterías que cierran de las que sobreviven.** Las diferencias son de pocos puntos y caben dentro del margen de error.
- Tener una cadena cerca parece ir con más cierres, pero también cierran más las que están muy lejos de cualquier cadena: la relación tiene forma de U.
- Registrar teléfono, correo o página web no va con cerrar menos.
- La competencia no cambia de signo al separar por tipo de zona: no hay "paradoja de Simpson".
- Sobrevivió el 46.8% de las cafeterías que abrieron entre 2010 y 2014, y el 43.8% de las que abrieron entre 2016 y 2019: el periodo con el COVID fue más duro.

**Qué le aporta al proyecto:** sabemos que el problema es difícil y que, si hay señal, está en la combinación de muchas variables, que es lo que busca el modelo. También tenemos una vara para juzgar al modelo: si diera resultados espectaculares, sospecharíamos de una fuga.

**Cómo ayuda al cliente:** le da una advertencia honesta. No hay una regla simple ("ponla cerca de oficinas") que garantice sobrevivir.

**Decisiones que tomamos y por qué:** juzgamos cada diferencia con un margen de error que toma en cuenta que las cafeterías vecinas se parecen (bootstrap por bloques). Sin eso, diferencias de pocos puntos parecerían reales.

**Qué salió mal o nos sorprendió:** esperábamos que la historia de cierres de la zona se notara a simple vista, y no se nota. El modelo la conservó de todos modos, en combinación con las demás variables.

**Qué propuso la IA y qué hicimos con eso:** la IA programó y corrió el EDA con el entrenamiento, y propuso juzgar las diferencias con el bootstrap por bloques. Los resultados quedan en `bitacora/hipotesis.md` para que el equipo los revise.

**Dónde está:**

- `notebooks/03_eda_calidad.ipynb`;
- `reports/tablas/calidad_*.csv` y `eda_*.csv`;
- `reports/figuras/eda_*.png`;
- `bitacora/hipotesis.md`.

## Fase 3: preparación de los datos (2026-12-09 a 2026-12-10)

**En una frase:** convertimos cada cafetería en una descripción de su entorno como era a finales de 2019, y revisamos que no se colara nada de lo que pasó después.

**Qué hicimos:**

- Para cada cafetería medimos qué había alrededor: otras cafeterías, cadenas, oficinas, escuelas, hospitales, población, Metro y Metrobús. Salieron 54 variables.
- Quitamos los negocios que llegaron después de esa fecha, para que el modelo no "viera el futuro".
- Hicimos una tabla que revisa, variable por variable, de dónde sale el dato y si ya existía en 2019.
- Con una regla escrita antes, nos quedamos con las 37 que aportan algo.
- Dejamos preparadas las mismas medidas para las cafeterías selladas, para las de 2010 a 2014 y para el mapa.

**Por qué lo hicimos:** el error más común en estos proyectos es la "fuga": usar sin querer un dato que no se conocía al decidir. El modelo parece excelente y en la vida real no sirve.

**Qué encontramos:**

- Ninguna variable da señales de fuga (`reports/tablas/auditoria_fugas.csv`).
- Queda un detalle pequeño: en la edición que usamos faltan los negocios que cerraron durante 2020. Regresarlos casi no cambia nada.
- En 2019 el INEGI tenía cientos de clubes de nutrición registrados como cafeterías, y los corrigió en 2020. Por eso usamos la clasificación corregida.
- La cantidad de pasajeros del Metro no aporta nada que no diga ya la distancia a la estación.

**Qué le aporta al proyecto:** los datos con los que el modelo aprende, con la seguridad de que son los que tendría alguien que decide hoy.

**Cómo ayuda al cliente:** lo que el modelo le dice se basa en información que sí puede conocer antes de abrir.

**Decisiones que tomamos y por qué:** congelamos la lista de variables antes de entrenar, para no escogerlas viendo los resultados.

**Qué salió mal o nos sorprendió:**

- La revisión de la tabla de fugas por otro integrante se hizo después de abrir el test, no antes como queríamos. Jorge la revisó el 10 de diciembre y no encontró dudas; si hubiera encontrado algo, ya no se habría podido corregir con un test limpio.
- No probamos a tiempo "está en un mercado o plaza" como variable.

**Qué propuso la IA y qué hicimos con eso:** la IA programó las variables y la tabla de fugas. El equipo aprobó las reglas y revisó la tabla.

**Dónde está:** `notebooks/04_variables.ipynb`, `reports/tablas/diccionario.csv`, `auditoria_fugas.csv` y `seleccion_variables.csv`.

## Fase 4: modelado (2026-12-09 a 2026-12-10)

**En una frase:** probamos cinco tipos de modelo y nos quedamos con un "bosque aleatorio", que ordena las ubicaciones mejor que el azar aunque con poca ventaja.

**Qué hicimos:**

- Entrenamos cinco modelos, de los más simples (una regresión) a los más complejos (dos de *boosting*), y cinco reglas de comparación ("baselines"), como "más población durante el día es mejor".
- Los evaluamos a todos con el mismo método: entrenar con unas zonas de la ciudad y medir en otras, para que el modelo no se califique con vecinas de lo que ya vio.
- Elegimos con una regla escrita antes de ver los resultados: gana el que menos se equivoca, salvo que uno más simple quede prácticamente empatado.
- Repetimos toda la elección cinco veces, cada vez sin una parte de los datos ("CV anidada"), para medir cuánto nos engaña elegir y evaluar con los mismos datos.
- Congelamos el modelo: guardamos su huella digital en el preregistro antes de abrir el test.

**Por qué lo hicimos:** el riesgo principal de esta fase es engañarnos, ya sea eligiendo el modelo que tuvo suerte o mirando el test antes de tiempo. La regla escrita, la CV anidada y el congelamiento cierran esas puertas.

**Qué encontramos:**

- **Ninguna regla simple funciona.** "Más población durante el día" ordena peor que el azar, y la puntuación del artículo que inspiró el proyecto tampoco ordena (`reports/tablas/modelos_cv.csv`).
- **Los modelos con todas las variables sí ordenan, con poca ventaja.** El que menos se equivocó fue uno de *boosting*. El bosque aleatorio quedó prácticamente empatado y es más simple, así que gana por la regla.
- **La estimación honesta (CV anidada):** de cada 100 parejas de cafeterías, una que sobrevive y una que cierra, el modelo acierta cuál es cuál en unas 58 (con el azar serían 50). Abrir al azar pierde en promedio unos 84 mil pesos. Abrir en el 10% de lugares que el modelo ve más seguros sube la ganancia esperada en unos 91 mil pesos por cafetería; aun así, en ese 10% la ganancia sigue cerca de cero (`reports/tablas/cv_anidada_resumen.csv`).
- **Lo que más pesa es estar pegada a otra cafetería independiente**, en dos de cada tres casos dentro de un mercado, una plaza o un centro comercial. Esas cafeterías sobreviven 55% contra 41% (`reports/tablas/importancia_cv.csv`).

**Qué le aporta al proyecto:** un modelo congelado para abrir el test una sola vez, y una expectativa realista de lo que el test debería mostrar.

**Cómo ayuda al cliente:** el modelo no garantiza el éxito, pero ayuda a descartar lugares. Elegir entre los mejor calificados es claramente mejor que elegir al azar.

**Decisiones que tomamos y por qué:**

- Gana el modelo más simple dentro del empate, para no pagar complejidad que no mejora la predicción.
- Antes de entrenar simulamos el método de los intervalos con datos sin señal. El método de percentiles "veía" señal donde no la hay más de 5% de las veces, así que, como dice el preregistro, decidimos con el otro método (el límite t).

**Qué salió mal o nos sorprendió:**

- La variable más importante resultó ser la de compartir el punto con otra cafetería, no las oficinas ni la población. Revisamos que no fuera una trampa de los datos (una fuga), y no lo es.
- El cálculo tardó tres horas y media.

**Qué propuso la IA y qué hicimos con eso:** la IA programó y corrió el modelado con las reglas del preregistro. También revisó que la variable más importante no fuera una fuga, comparándola con los mercados y plazas que registra el INEGI.

**Dónde está:**

- `notebooks/05_modelado.ipynb`;
- `reports/tablas/modelos_*.csv`, `cv_anidada_resumen.csv` e `importancia_cv.csv`;
- `reports/figuras/modelos_*.png`;
- `preregistro.md` §13.

## Fase 5: evaluación (2026-12-09 a 2026-12-10)

**En una frase:** abrimos una sola vez las cafeterías que teníamos selladas, y el modelo sí ordena mejor que el azar, aunque por poco.

**Qué hicimos:**

- Ensayamos todo el proceso dos veces con respuestas al azar, para comprobar que no inventara resultados.
- Abrimos el test el 10 de diciembre a las 18:13 y calificamos el modelo con las reglas escritas antes.
- Tradujimos los aciertos y errores a pesos, y probamos qué pasa si cambian los supuestos.
- Probamos otro modelo, entrenado solo con cafeterías de 2010 a 2014, en las que abrieron después y vivieron la pandemia.
- Revisamos si el modelo trata distinto a zonas con menor nivel de escolaridad.

**Por qué lo hicimos:** un modelo se puede ver bien con los datos con que se construyó. La única forma honesta de saber si sirve es probarlo con algo que nunca vio.

**Qué encontramos:**

- **El modelo ordena mejor que el azar, por un margen mínimo.** El criterio pedía pasar de 0.5 y quedó en 0.5018 (`reports/tablas/test_criterios.csv`). Está en el filo: al repetir el cálculo cambiando solo el sorteo al azar, pasa en 64 de cada 100 intentos. La ganancia en pesos pasa en todos.
- **Donde más sirve es en los mejores lugares.** De cada 100 cafeterías en el 10% mejor calificado sobreviven 65, contra 48 en general. Eso vale unos 163 mil pesos más por cafetería que elegir al azar.
- **No garantiza ganar.** Aun en ese 10%, la ganancia podría ser negativa.
- **La prueba con otra época salió más clara** (0.570, con un límite de 0.547): la señal es pequeña, pero aguantó el COVID (`reports/tablas/backtest.csv`).
- **El método del artículo de referencia ordena como el azar** cuando se mide contra cierres reales.

**Qué le aporta al proyecto:** la respuesta a la pregunta inicial, con su nivel de confianza.

**Cómo ayuda al cliente:** puede usar el modelo para descartar lugares y hacer una lista corta, sabiendo que no decide por él.

**Decisiones que tomamos y por qué:**

- Desplegar el modelo como filtro, no como decisión automática.
- Agregar una prueba de qué tan frágil es el resultado principal. La hicimos después de verlo, así que la reportamos aparte y no cambia la lectura.

**Qué salió mal o nos sorprendió:**

- Dos criterios no se cumplieron. En capacidad de ordenar, el modelo no le gana a la regla de "donde hay más gente de día". Y sus probabilidades no son exactas: sirven para comparar, no como valores finales.
- En la alcaldía Cuauhtémoc es demasiado pesimista: esperaba que sobreviviera 41% y sobrevivió 58%.
- Teníamos anotado probar "está en un mercado o plaza" como variable y no lo hicimos a tiempo. Agregarla después habría sido trampa, así que queda para la siguiente versión.

**Qué propuso la IA y qué hicimos con eso:** la IA corrió la evaluación y propuso la prueba de fragilidad. El equipo autorizó abrir el test.

**Dónde está:** `notebooks/06_evaluacion.ipynb`, `reports/tablas/test_*.csv`, `finanzas_*.csv`, `robustez*.csv`, `backtest*.csv` y la sección 5 del reporte.

## Fase 6: despliegue (2026-12-09 a 2026-12-10)

**En una frase:** pusimos el modelo en un mapa de la ciudad que cualquiera puede abrir, y en una ficha para evaluar un local concreto.

**Qué hicimos:**

- Dividimos la ciudad en 8,828 hexágonos y calificamos cada uno con datos de 2025.
- Pintamos de gris los lugares donde el modelo no tiene con qué comparar.
- Armamos una ficha que, para una ubicación, da la probabilidad, el dinero esperado y las razones. Acepta la inversión y la ganancia de cada persona.
- Comparamos a las cafeterías de hoy con las que vio el modelo, para saber si todavía se puede usar.

**Por qué lo hicimos:** un modelo que nadie puede usar no le sirve al cliente.

**Qué encontramos:**

- **La mitad del mapa queda en gris, a propósito** (49%). Ahí el modelo solo estaría adivinando.
- **Donde sí califica, conviene abrir en 1 de cada 10 hexágonos.** La mayor proporción está en Cuauhtémoc.
- **Las variables que más pesan no han cambiado** entre 2019 y 2025, así que se puede usar hoy.

**Cómo ayuda al cliente:** empieza por el mapa para descartar zonas y termina con la ficha de cada local.

**Qué salió mal o nos sorprendió:** el mapa se queda corto en los mercados y plazas. Mide el centro de cada hexágono, y la ventaja de compartir el punto con otra cafetería casi nunca cae justo ahí. Un local en un mercado se tiene que evaluar con la ficha. También vimos que las razones que mostraba el mapa eran demasiado técnicas: las reescribimos en lenguaje claro y dejamos solo las del lugar. Ninguna cifra cambió.

**Dónde está:** el [mapa](https://maip-fred.github.io/Proyecto_CafeteriasML/), `notebooks/08_despliegue.ipynb`, `notebooks/09_monitoreo.ipynb` y `model_card.md`.

## Fase 7: ¿una cadena cerca perjudica? (2026-12-10)

**En una frase:** todo apunta a que una cadena a menos de 250 metros le quita supervivencia a una cafetería independiente en zonas comerciales, pero no lo podemos asegurar.

**Qué hicimos:** comparamos cafeterías con y sin una cadena cerca, en lugares parecidos en todo lo demás que pudimos medir. También repetimos la cuenta donde no debería haber efecto, para comprobar el método.

**Qué encontramos:** con una cadena cerca sobreviven unas 10 de cada 100 menos. El margen va de casi 0 a 20. Donde no debía haber efecto, no lo hubo.

**Cómo ayuda al cliente:** es una razón para tener cautela junto a una cadena, no para descartar el lugar.

**Qué salió mal o nos sorprendió:** no tenemos la renta de los locales. Las cadenas van donde la renta es alta, y una renta alta también cierra cafeterías: parte del efecto podría ser eso.

**Dónde está:** `notebooks/10_dml_cadenas.ipynb` y `reports/tablas/dml_*.csv`.

## Antes de entregar: la revisión final (2026-12-10)

**En una frase:** revisamos todo el proyecto como si fuéramos alguien que lo ve por primera vez, y arreglamos lo que no funcionaba.

**Qué hicimos:**

- Bajamos el proyecto de internet en una carpeta vacía y seguimos nuestros propios pasos.
- Leímos todos los documentos y los 13 notebooks, y comprobamos que cada número saliera de su tabla.
- Usamos el mapa y la ficha como lo haría un cliente.

**Por qué lo hicimos:** que algo funcione en nuestra computadora no quiere decir que funcione en otra.

**Qué encontramos:**

- **En otra computadora no funcionaba.** Faltaban 5 de las 18 descargas. Aquí no se notaba porque los archivos ya estaban.
- **El reporte no mostraba algo importante:** de los lugares donde el modelo dijo "abre", cuántos sobrevivieron y cuántos no, y cuánto dinero representa.
- **El mapa cortaba el texto** con las razones de cada lugar.
- Varios documentos decían que faltaban cosas que ya estaban hechas.

Todo quedó corregido. Ningún resultado cambió.

**Qué le aporta al proyecto:** ahora cualquiera puede comprobar lo que decimos, con pasos que dicen cómo saber si cada uno salió bien.

**Dónde está:** el [`README.md`](../README.md) (los pasos) y `PLAN.md` §19, versión 1.48 (cada cambio).

## Fase 0: setup (2026-12-08 a 2026-12-11)

**En una frase:** dejamos el proyecto listo para que cualquier persona lo baje, lo instale y compruebe que funciona.

**Qué hicimos:**

- Creamos el repositorio público y fijamos la versión exacta de cada programa que usamos.
- Escribimos los comandos que bajan las 18 fuentes públicas y comprueban que sean exactamente los mismos archivos que usamos nosotros.
- Escribimos pruebas automáticas que avisan si algo se rompe.
- Seguimos los pasos del README en otra computadora, hasta correr las pruebas.

**Por qué lo hicimos:** un resultado que solo sale en la computadora de quien lo hizo no se puede comprobar.

**Por qué se cierra hasta ahora:** casi todo el trabajo se hizo el primer día, pero nos pusimos una condición: que lo probara alguien más, en otra computadora. La prueba llegó al final.

**Qué salió mal o nos sorprendió:** la revisión final encontró que faltaban 5 de las 18 descargas. Si hubiéramos hecho esta prueba al principio, como decía el plan, lo habríamos sabido mucho antes.

**Hasta dónde llega la prueba:** en la otra computadora se instaló todo, se bajaron los datos y se corrieron las pruebas. Rehacer los 13 notebooks desde cero, que toma unas cuatro horas y media, solo lo hicimos en la computadora donde se desarrolló el proyecto, en una carpeta limpia.

**Dónde está:** el [`README.md`](../README.md), pasos 1 a 5, y `notebooks/00_datos.ipynb`.

## Fase 8: entregables (2026-12-09 a 2026-12-11)

**En una frase:** convertimos el análisis en un reporte, una presentación y un mapa que se entienden sin haber estado en el proyecto.

**Qué hicimos:**

- Escribimos el reporte para leerse de corrido: el problema, los datos, el modelo, cuánto vale y qué recomendamos.
- Hicimos una presentación de 13 diapositivas con el mapa en vivo, un guion con lo que dice cada quien y las respuestas a 26 preguntas probables.
- Escribimos una explicación corta, sin tecnicismos, de por qué hicimos cada cosa así.
- Leímos los textos, ensayamos tres veces con cronómetro y grabamos un video del mapa por si falla el internet.

**Por qué lo hicimos:** quien decide dónde abrir una cafetería no va a leer trece notebooks. Necesita saber qué encontramos, cuánto confiar en ello y qué hacer.

**Qué salió mal o nos sorprendió:** al reescribir encontramos una frase exagerada. Decíamos que compartir el punto con otra cafetería era "casi siempre" estar en un mercado o plaza, y el dato es dos de cada tres.

**Qué le aporta al proyecto:** los resultados del reporte y de las diapositivas se llenan desde las tablas del análisis, para que no queden números viejos copiados a mano.

**Dónde está:** la carpeta `reports/` y la [presentación en línea](https://maip-fred.github.io/Proyecto_CafeteriasML/presentacion.html).

*Nota (2026-12-11, 16:45): agregamos una diapositiva con la tabla de los cinco modelos y por qué elegimos el random forest. Ahora son 14 y la exposición dura unos 9:55, con solo 5 segundos de margen.*

*Nota (2026-12-11, 17:00): agregamos otra, la 7, que explica de qué bases salen los datos y cómo armamos y partimos la tabla para entrenar. Son 15 y el guion dura unos 10:25. Decidimos no recortar ninguna diapositiva, aunque así pasamos del límite de 10 minutos por unos 25 segundos.*
