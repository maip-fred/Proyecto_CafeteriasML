<div class="membrete"><img src="recursos/logo_itam.svg" alt="ITAM"><p>Minería de Datos · 11 de diciembre de 2026</p></div>

# El proyecto, explicado en palabras simples

Qué hicimos, por qué lo hicimos así y qué encontramos, sin dar por sabido nada técnico. Es para estudiar antes de la exposición y para quien quiera entender el proyecto sin leer el reporte completo. Equipo: Alfredo S. Ibáñez Vargas, Jorge D. Lafarga Axotla y Valentina Covarrubias.

## 1. El proyecto en un minuto

Más de la mitad de las cafeterías independientes que abren en la Ciudad de México ya no está cinco años después. Abrir una cuesta cerca de medio millón de pesos, y el local es lo más difícil de cambiar. Nos preguntamos si los datos públicos pueden ayudar a elegir mejor el lugar.

Seguimos a {{ cohorte.n }} cafeterías reales para saber cuáles sobrevivieron, describimos el entorno de cada una y entrenamos un modelo que aprende qué lugares se parecen a los que duraron. Después lo probamos con cafeterías que nunca había visto.

**El resultado:** el modelo acierta un poco más que el azar, y ese poco vale dinero. En el 10% de lugares que mejor califica sobrevive {{ test.p_top10 }} de las cafeterías, contra {{ test.supervivencia }} en general. Es un filtro para descartar malos lugares, no una bola de cristal.

## 2. El contexto y la pregunta

**¿Por qué cafeterías?** Porque hay muchas, abren y cierran seguido, y quien las abre suele ser una persona que arriesga sus ahorros en un solo local. Una cadena puede equivocarse en un lugar y compensarlo con otros; nuestro cliente, no.

**¿Por qué la ubicación?** Porque es la decisión que menos se puede corregir. El menú, los precios y el horario se ajustan sobre la marcha. Mudarse es casi volver a empezar.

**¿Qué había antes?** Reglas de sentido común ("donde hay más gente", "donde ya hay cadenas") y un artículo de 2025 que recomienda lugares parecidos a donde se instalan las cadenas [@nguyen2025]. Ninguna se había comprobado, que sepamos, con cafeterías que cerraron. Parecerse a donde hay una cadena no es lo mismo que sobrevivir.

**La pregunta que contestamos:** si abro una cafetería en este punto, ¿qué probabilidad tengo de seguir abierto en cinco años, cuánto vale eso en pesos y por qué?

## 3. El camino: seis pasos

Seguimos CRISP-DM, la metodología del curso. Su idea central es que un proyecto de datos empieza y termina en el negocio, no en el algoritmo.

| Paso | En palabras simples | Qué hicimos |
|---|---|---|
| 1. Negocio | Entender qué decisión se quiere mejorar | Calculamos cuándo conviene abrir |
| 2. Datos | Conseguir la información y ver si es confiable | Seguimos cafeterías en el directorio del INEGI y revisamos 200 a mano |
| 3. Preparación | Convertir la realidad en una tabla | Describimos cada lugar con {{ seleccion.candidatas }} características y nos quedamos con {{ seleccion.entran }} |
| 4. Modelado | Enseñarle a la computadora a partir de ejemplos | Comparamos cinco modelos y elegimos uno |
| 5. Evaluación | Comprobar si sirve y cuánto vale | Lo probamos una sola vez, con cafeterías apartadas |
| 6. Despliegue | Ponerlo en manos de quien lo necesita | Publicamos un mapa y una ficha por local |

La regla que más nos importó fue **escribir primero cómo íbamos a juzgar el resultado y mirarlo después**. Es como acordar las reglas de un juego antes de jugarlo: si se cambian al final, siempre se puede ganar. Ese documento se llama preregistro.

## 4. Las cuentas: ¿cuándo conviene abrir?

Con los Censos Económicos del INEGI estimamos los números de una cafetería pequeña [@inegi_ce2019]. Abrirla cuesta unos {{ negocio.inversion }} y deja unos {{ negocio.pi }} al año, ya descontado el trabajo del dueño. Si dura cinco años, todo lo que gana vale hoy unos {{ negocio.g }}. Si cierra, suponemos que pierde lo que invirtió.

Es como una apuesta: se gana si dura y se pierde si cierra. ¿Qué tan probable tiene que ser que dure para que convenga? La respuesta es **{{ negocio.t_estrella_pct }}**. Lo llamamos el umbral. El promedio de la ciudad es {{ etiqueta.sobrevive_y_id }}, menos que el umbral, así que **abrir en un lugar cualquiera pierde dinero en promedio**.

**Un ejemplo con números redondos.** Cien personas abren una cafetería en lugares promedio. Duran 45, y cada una gana cerca de 440 mil pesos (los 932 menos la inversión). Cierran 55, y cada una pierde 493 mil. Al sumar todo, el grupo pierde unos 7 millones. Si en lugar de 45 duraran 65, que es lo que pasó en los lugares mejor calificados, el mismo grupo ganaría unos 11 millones. Por eso 20 puntos de diferencia importan tanto.

**¿Por qué medir en pesos y no solo en aciertos?** Porque los errores no cuestan lo mismo. Recomendar un lugar que fracasa cuesta medio millón; dejar pasar uno bueno no cuesta dinero. Un modelo que solo cuenta aciertos no ve esa diferencia.

## 5. Los datos: ¿cómo supimos quién cerró?

Ese dato no lo encontramos publicado, así que lo construimos. El INEGI publica dos veces al año un directorio de todos los negocios, el DENUE, y a cada uno le pone una clave. Tomamos las cafeterías independientes que acababan de abrir entre 2016 y 2019 y buscamos su clave en el directorio de 2025. Si seguía ahí, la contamos como sobreviviente; si no, como cerrada.

**¿Por qué solo las nuevas?** Porque el cliente va a abrir una nueva. Las que llevan diez años abiertas ya demostraron que duran, y mezclarlas habría dado un resultado bonito y engañoso.

**¿Y si el directorio se equivoca?** Era nuestra mayor duda, porque un modelo que aprende de datos malos aprende mal. Por eso revisamos 200 cafeterías a mano en Street View, sin saber qué decía el directorio. Acertaba en cerca de 19 de cada 20. Con eso decidimos seguir.

**¿Por qué no usamos Google Maps?** Porque sus términos prohíben descargar datos en masa y no dice cuándo cerró un negocio. Street View lo usamos solo para mirar, a mano.

## 6. Lo que los datos dicen por sí solos

Antes de entrenar nada, escribimos seis ideas y probamos cinco con los datos: que una cadena cercana influye, que las zonas de oficinas cerraron más, que los negocios con teléfono y página web duran más, que las zonas con muchos cierres siguen cerrando, y que la competencia afecta distinto según la zona. La sexta, sobre el método publicado, se contestó al evaluar el modelo.

**Ninguna se confirmó por sí sola.** La más curiosa fue la de las cadenas (Figura {fig:u}): cierran más las cafeterías que están pegadas a una cadena, y también las que están muy lejos de todas.

![Figura {fig:u}. Proporción de cafeterías que cerraron, según la distancia a la cadena más cercana.](figuras/eda_h1.png){.baja}

Quizá muy cerca la cadena quita clientes, y muy lejos no hay clientes que quitar. La lección fue que no existe una regla de dedo. Si hay una señal, está en la combinación de muchas características, y combinar muchas cosas a la vez es lo que hace bien un modelo.

**También agrupamos la ciudad en cuatro tipos de zona:** corredores de oficinas, zonas residenciales densas, zonas residenciales de escolaridad alta y periferia. Usamos K-Means, un método que junta los lugares parecidos sin que nadie le diga cómo se llaman. La periferia cierra un poco más, pero los grupos se traslapan. Sirven para describir cada punto en el mapa, no para decidir, y por eso no entraron al modelo.

## 7. Preparar los datos sin hacerse trampa

**Describir cada lugar.** Para cada cafetería contamos lo que tenía alrededor: otras cafeterías, cadenas, oficinas, escuelas, comercios, gente que vive y que trabaja cerca, distancia al Metro y al Metrobús, y cuánto había crecido o cerrado la zona.

**Viajar en el tiempo.** Todo se midió como estaba a finales de 2019. Si usáramos datos de después, el modelo tendría información que nadie tenía al decidir. Eso se llama *fuga*, y es la forma más común de construir un modelo que parece genial y no sirve.

**Apartar el examen.** Guardamos {{ particion.test }} cafeterías desde el principio y no las volvimos a mirar hasta el final. Un modelo se evalúa como un alumno: con preguntas que no vio al estudiar.

**¿Por qué apartamos zonas completas?** Porque dos cafeterías de la misma cuadra son casi iguales. Si una está en el material de estudio y la otra en el examen, el modelo copia la respuesta del vecino. Por eso apartamos 12 zonas enteras, con un kilómetro de separación alrededor.

**Quitar lo que sobra.** De {{ seleccion.candidatas }} características nos quedamos con {{ seleccion.entran }}. Más datos no siempre ayudan: los que no aportan meten ruido.

## 8. Los modelos: cuáles y por qué esos

Un modelo aprende de ejemplos: ve miles de lugares con su desenlace y busca patrones. Comparamos cinco, del más sencillo al más complejo.

| Modelo | Cómo piensa | Por qué lo incluimos |
|---|---|---|
| Regresión logística | Suma y resta puntos por cada característica | Es lo más simple. Si ganaba, no hacía falta complicarse |
| Árbol de decisión | Hace preguntas de sí o no, una tras otra | Se entiende a simple vista |
| **Random forest** | Pregunta a 500 árboles distintos y promedia sus respuestas | Muchas opiniones se equivocan menos que una |
| LightGBM y XGBoost | Construyen árboles en fila; cada uno corrige al anterior | Suelen ganar con datos en tabla |

**Cómo piensa un random forest.** Imaginen a 500 asesores. A cada uno le enseñamos una muestra distinta de cafeterías y lo dejamos mirar solo algunas características. Uno aprende a fijarse en el Metro; otro, en las oficinas. Cada uno hace sus preguntas ("¿hay otra cafetería a menos de 20 metros?, ¿hay muchos comercios cerca?") y da su opinión. El modelo promedia las 500. Los errores de cada asesor apuntan a lados distintos y se cancelan; lo que tienen en común, que es la señal, se queda.

**Cómo decidimos cuál era mejor.** Usamos una medida llamada *log-loss*, que castiga más a quien se equivoca con mucha seguridad. Decir "90% de que dura" y fallar cuesta más que decir "55%" y fallar. Nos importa porque las cuentas en pesos usan la probabilidad, no solo el sí o no.

**Ganó el random forest.** XGBoost tuvo un error un poco menor, pero la diferencia cabía dentro del margen de error, y la regla que habíamos escrito decía que en un empate gana el más simple.

**¿Por qué no redes neuronales?** Necesitan muchísimos ejemplos. Con unas 2,000 cafeterías habrían memorizado en lugar de aprender.

**¿Cómo ajustamos cada modelo?** Cada uno tiene perillas, como cuántas preguntas hace un árbol. Probamos muchas combinaciones **solo con los datos de entrenamiento**, divididos en cinco partes: se aprende con cuatro, se mide en la quinta y se va rotando. Eso se llama validación cruzada. El examen final no se usó para ajustar nada.

**También le pusimos rivales:** la intuición de "donde hay más gente", la regla de "donde ya hay cadenas" y el método publicado. Un modelo que no mejora lo que la gente ya hace gratis no sirve.

## 9. Qué encontramos

**¿Ordena mejor que el azar? Sí, por poco.** Lo medimos con el AUC. Tomamos una cafetería que sobrevivió y una que cerró; el AUC dice cuántas veces el modelo le da mejor calificación a la primera. Lanzar una moneda da 0.5. El modelo obtuvo {{ test.auc }} en la prueba final: 54 de cada 100.

**¿Se puede confiar en algo tan justo?** La prueba final pasó en el filo: el límite era {{ test.auc_limite_t4 }} y debía superar 0.5. Si fuera lo único que tenemos, desconfiaríamos. Pero hicimos otras dos pruebas. Una, dentro del entrenamiento, dio {{ cv.auc }}. La otra fue la más exigente: entrenamos un modelo **solo con cafeterías de 2010 a 2014** y le pedimos calificar a las que abrieron después y vivieron la pandemia. Dio {{ backtest.auc }}, y ahí el margen sí es claro. Las tres apuntan a lo mismo.

**¿Qué es el margen de error?** Si hubiéramos apartado otras zonas, el resultado habría salido un poco distinto. Para saber cuánto, la computadora sortea muchas veces las zonas de la prueba y repite el cálculo. Si casi todos los sorteos dan un resultado mejor que el azar, le creemos. Sorteamos zonas completas y no cafeterías sueltas, por la misma razón de antes: las vecinas se parecen.

**¿Cuánto vale? {{ test.dve10 }} por cafetería.** Es la diferencia entre abrir en el 10% de lugares mejor calificados y abrir al azar. La Figura {fig:curva} muestra qué pasa si se abre en más lugares: la ganancia sube con los primeros y después se pierde.

![Figura {fig:curva}. Ganancia acumulada al abrir en las ubicaciones mejor calificadas, una por una.](figuras/finanzas_curva_beneficio.png){.baja}

**¿Cómo se lee?** De las {{ particion.test }} ubicaciones, el modelo recomendó abrir en {{ confusion.abiertas }}. De esas, {{ confusion.tp }} sobrevivieron y {{ confusion.fp }} cerraron; en pesos, un saldo de {{ confusion.neto }} a favor. A cambio, dejó pasar {{ confusion.fn }} que sí habrían durado. Es un modelo cauto, y eso conviene cuando equivocarse cuesta medio millón.

**¿Le gana a las otras reglas?** En pesos, sí: es el único método con ganancia esperada. Al ordenar toda la ciudad, no: empata con la regla de "donde hay más gente". El modelo se distingue en la punta de la lista, que es la que le importa a quien va a abrir un solo local.

## 10. En qué se fija el modelo

**¿Cómo se sabe en qué se fija?** Se toma una característica, por ejemplo la distancia al Metro, y se revuelven sus valores entre las cafeterías. Si el modelo empeora mucho, es que dependía de ella. Si no cambia, no le hacía falta.

**Lo que más pesa es tener otra cafetería en el mismo punto.** Suena raro, porque sería competencia. Al revisarlo entendimos que es una pista de otra cosa: dos de cada tres de esas cafeterías están en un **mercado, una plaza o un centro comercial**. Sobreviven {{ punto.comparte_superv }}, contra {{ punto.resto_superv }} de las demás.

**¿Y las cadenas?** Para saber si una cadena al lado *provoca* cierres no basta comparar, porque las cadenas eligen zonas que ya son distintas. Usamos una técnica llamada Double Machine Learning [@chernozhukov2018dml], que primero descuenta todo lo demás que hace diferente a un lugar y compara lo que queda. Salió que una cadena a menos de 250 metros va con unos 10 puntos menos de supervivencia. Es una señal, no una prueba: nos falta la renta, que suele ser más alta donde hay cadenas y también podría cerrar negocios.

**No hay un ingrediente secreto.** Las demás características aportan poco cada una.

## 11. Para qué sirve y cómo se mantiene

**El mapa** divide la ciudad en hexágonos y muestra la probabilidad, el valor en pesos y las razones de cada uno. Lo gris significa "no sabemos": son zonas que no se parecen a las que el modelo conoció. **La ficha** evalúa un local exacto y acepta la inversión y la utilidad de cada persona, porque esos números cambian la respuesta más que la ubicación.

**¿Cómo se mantiene?** Cada semestre sale un directorio nuevo: se recalcula el mapa y se revisa si la ciudad cambió. Saber si el modelo *acertó* tarda cinco años, porque hay que esperar a ver quién cierra. Por eso se volverá a entrenar con el Censo Económico de 2029.

**¿A quién podría perjudicar?** Las zonas de menor escolaridad son las que menos recomienda. No parece un error, porque ahí también se cerró más, pero el mapa no debe usarse para negar un crédito o un permiso. Y si todos siguieran el mismo mapa, abrirían en las mismas calles y podrían subir las rentas. Es un apoyo para una persona, no una política para la ciudad.

## 12. Por qué así y no de otra forma

| Decisión | Por qué | Qué habría pasado si no |
|---|---|---|
| Medir supervivencia real, no parecido con las cadenas | Es lo que le importa a quien invierte | Recomendar lugares parecidos a los de una cadena, duren o no |
| Revisar 200 casos a mano | Saber cuánto se equivoca el directorio | Aprender de errores sin enterarnos |
| Separar por zonas y no al azar | Las cafeterías vecinas se parecen | Un resultado inflado |
| Escribir las reglas antes | Evita acomodar los criterios al resultado | Siempre habríamos "ganado" |
| Abrir el examen una sola vez | Repetirlo hasta que salga bien es trampa | Un número en el que nadie debería confiar |
| Empatar a favor del modelo simple | Es más fácil de explicar y falla menos con datos nuevos | Más complejidad sin ganancia |
| Medir en pesos | Los errores no cuestan lo mismo | Un modelo con más aciertos y menos dinero |
| Probar con otra época | La pandemia pudo ser un caso raro | No sabríamos si la señal dura |
| Dejar zonas en gris | Es mejor decir "no sabemos" que inventar | Recomendaciones sin sustento |

## 13. Lo que no salió y lo que no se puede decir

Dos de los criterios que nos pusimos **no se cumplieron**. El modelo no ordena mejor que la regla de "donde hay más gente", y sus probabilidades no son exactas: sirven para comparar lugares, no para creerles el número.

- **No decimos que predice quién cierra.** Ordena lugares, con una ventaja pequeña.
- **No decimos que abrir donde recomienda sea rentable.** Es mejor apuesta que el azar, y aun así se puede perder.
- **No decimos que un mercado cause que dures.** Van juntos; no sabemos si uno provoca lo otro.
- **No vemos todo.** Faltan la renta, el producto, el servicio y la experiencia del dueño, que probablemente pesan más que el lugar.

Un resultado modesto y bien medido vale más que uno espectacular que nadie puede repetir. Si nuestro AUC hubiera sido de 0.95, lo primero habría sido buscar el error.

**La idea para llevarse:** no encontramos una fórmula. Encontramos un filtro, y sabemos cuánto se le puede creer.

## 14. Diccionario rápido

| Palabra | Qué quiere decir |
|---|---|
| AUC | De cada 100 parejas formadas por una que duró y una que cerró, en cuántas el modelo acierta cuál es cuál. 50 es el azar |
| Backtest | Probar el modelo en otra época, como si lo hubiéramos usado en el pasado |
| Bootstrap | Repetir el cálculo con muchos sorteos para saber cuánto podría variar |
| Calibración | Que de los lugares con 60% de probabilidad duren 60 de cada 100. La nuestra no pasó la prueba |
| Fuga | Usar información que nadie tenía al momento de decidir |
| Log-loss | Error de las probabilidades; castiga más al que falla muy seguro |
| Optuna | Programa que busca la mejor combinación de perillas sin probarlas todas |
| *Precision* y *recall* | Cuando dice "cierra", ¿acierta? De todas las que cerraron, ¿cuántas encontró? |
| Preregistro | Las reglas escritas y fechadas antes de ver el resultado |
| PSI | Mide cuánto cambió una característica de la ciudad entre dos fechas |
| SHAP | Reparte cada calificación entre las razones que la movieron. Es lo que muestra el mapa |
| Validación cruzada | Estudiar con cuatro partes, examinarse en la quinta y rotar |

## Referencias

::: {#refs}
:::
