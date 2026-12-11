<div class="membrete"><img src="recursos/logo_itam.svg" alt="ITAM"><p>Minería de Datos · Presentación final · 11 de diciembre de 2026</p></div>

# Guion de la presentación

**¿Dónde sobrevive una cafetería nueva en la Ciudad de México?** 15 diapositivas, unos 10 minutos 25 segundos. **El límite es de 10 minutos y pasarse se penaliza: así como está, el guion se pasa unos 25 segundos.** El equipo decidió no recortar ninguna diapositiva; para no pasarse hay que hablar un poco más rápido que en los ensayos.

## Antes de empezar

1. Abrir <https://maip-fred.github.io/Proyecto_CafeteriasML/presentacion.html> en Chrome o Edge y presionar **F** para pantalla completa.
2. Avanzar hasta la diapositiva 13, comprobar que el mapa cargó y regresar a la portada con la tecla **Inicio**.
3. Para ensayar, la tecla **T** muestra un cronómetro que arranca con el primer avance y se pone rojo a los 10:00, el límite; **R** lo regresa a cero.
4. Tener a la mano el respaldo: `reports/diapositivas.pdf`. Si falla el internet, la presentación sigue funcionando y en la diapositiva 13 queda una imagen fija del mapa.

Se avanza con la flecha derecha o la barra espaciadora. La marca [clic]{.clic} indica cuándo. Si una parte se alarga, se recorta la siguiente; nunca la 11 ni la 15.

## Quién dice qué

| Quién | Diapositivas | Tiempo | Tema | Preguntas que contesta |
|---|---|---|---|---|
| **Valentina** | 1 a 5 | 0:00 a 2:55 | El problema y los datos | 1, 2, 6, 11, 12, 13, 14, 17 |
| **Alfredo** | 6 a 11 | 2:55 a 7:10 | El modelo y cuánto vale | 3, 4, 5, 8, 9, 10, 23, 24, 27 |
| **Jorge** | 12 a 15 | 7:10 a 10:25 | Los hallazgos, el mapa y la recomendación | 7, 15, 16, 19, 20, 21, 22, 25, 26 |

La 18, sobre el uso de inteligencia artificial, la deben poder contestar los tres.

## Qué decir en cada diapositiva

### 1. Portada · Valentina · 0:00 a 0:15

> Buenas tardes. Somos Alfredo, Jorge y Valentina. Les vamos a contar dónde conviene abrir una cafetería en la Ciudad de México, cuánto vale elegir bien el lugar y hasta dónde se les puede creer a los datos. [clic]{.clic}

### 2. Más de la mitad no dura cinco años · Valentina · 0:15 a 0:50

> Imaginen que juntan sus ahorros y abren una cafetería. Aquí hay cien como la suya. *(Pausa: los círculos se vacían.)* Cinco años después quedan cuarenta y cinco. No es un ejemplo: seguimos a más de tres mil cafeterías independientes que abrieron entre 2016 y 2019, y eso fue lo que pasó. [clic]{.clic} Abrir una cuesta cerca de medio millón de pesos. El menú se puede cambiar en una semana; el local, no. [clic]{.clic}

### 3. Elegir al azar pierde dinero · Valentina · 0:50 a 1:35

> ¿Cuándo vale la pena el riesgo? Hicimos las cuentas con los Censos Económicos. [clic]{.clic} Si la cafetería dura cinco años, lo que gana vale hoy unos 930 mil pesos. Si cierra, se pierde la inversión. El punto de equilibrio está en 52.8 por ciento: solo conviene abrir donde la probabilidad de durar sea mayor. El promedio de la ciudad es de 45. Es decir, quien elige al azar pierde dinero en promedio. Pero la distancia es corta. Unos puntos más cambian la decisión, y eso fue lo que salimos a buscar. [clic]{.clic}

### 4. Reglas que nadie comprobó · Valentina · 1:35 a 2:10

> ¿Cómo se elige hoy? Con intuición: donde hay más gente. Con imitación: donde ya hay una cadena. O con métodos publicados, como un artículo de 2025 que busca lugares parecidos a los de las cadenas y se califica a sí mismo casi perfecto. No encontramos que alguna se hubiera comprobado con cafeterías que cerraron. [clic]{.clic} Nuestra pregunta es más directa: si abro aquí, ¿qué probabilidad tengo de seguir abierto en cinco años, y cuánto vale eso? [clic]{.clic}

### 5. Seguimos 3,345 cafeterías · Valentina · 2:10 a 2:55

> Para contestarla había que saber quién cerró, y ese dato no lo encontramos publicado. Lo construimos. Del directorio del INEGI tomamos las cafeterías independientes que acababan de abrir, unas 3,300, y las buscamos en el directorio de 2025. [clic]{.clic} Como un directorio se puede equivocar, revisamos doscientas a mano, en Street View, sin saber qué decía el directorio. Acierta en diecinueve de cada veinte. Con ese dato firme, Alfredo les cuenta qué encontramos. [clic]{.clic}

### 6. Ninguna idea simple basta · Alfredo · 2:55 a 3:35

> Primero probamos las ideas de sentido común. Aquí está cuántas cerraron según la distancia a la cadena más cercana. Pegadas a una cadena cierran más. Pero muy lejos de todas, también. [clic]{.clic} Revisamos oficinas, página web, historia de la zona y competencia, y ninguna diferencia supera su margen de error. No hay regla de dedo. Si hay una señal, está en la combinación de muchas cosas, y para eso sirve un modelo. [clic]{.clic}

### 7. Así armamos los datos · Alfredo · 3:35 a 4:05

> Para entrenar el modelo armamos una tabla. Partimos del directorio de negocios del INEGI, el Censo y las estaciones de transporte. [clic]{.clic} Filtramos las cafeterías nuevas e independientes, calculamos sus variables con las coordenadas y nos quedamos con {{ modelo.n_variables }}, más la etiqueta: si sobrevivió. [clic]{.clic} Luego la partimos por zonas: con {{ particion.train }} aprende y {{ particion.test }} se apartan para la prueba final. [clic]{.clic}

### 8. Cómo lo probamos · Alfredo · 4:05 a 4:55

> Lo hicimos en cuatro pasos. Describimos cada lugar con {{ modelo.n_variables }} características, como se veían a finales de 2019, para no usar información del futuro. [clic]{.clic} Pusimos a competir cinco modelos. Ganó un random forest, que empató con el mejor y es más sencillo. [clic]{.clic} Lo congelamos junto con los criterios de éxito, para no poder acomodarlos después. [clic]{.clic} Y lo probamos una sola vez, con {{ particion.test }} cafeterías de zonas que nunca vio. Usamos zonas completas porque dos cafeterías de la misma cuadra se parecen, y el modelo podría copiar al vecino. [clic]{.clic}

### 9. Por qué el random forest · Alfredo · 4:55 a 5:20

> Estos son los cinco modelos, medidos en zonas que no vieron. En el error, menos es mejor; en el AUC, más. [clic]{.clic} XGBoost tuvo el menor error, pero el random forest quedó dentro de su margen: empatan. Y nuestra regla, escrita antes, dice que en un empate gana el más sencillo. [clic]{.clic}

### 10. ¿Funcionó? · Alfredo · 5:20 a 6:15

> La línea negra es el azar, y los tres puntos son tres pruebas. Las tres quedan a la derecha. En la prueba final, si comparamos una cafetería que sobrevivió con una que cerró, el modelo acierta cuál es cuál 54 de cada cien veces. Es poco, y lo decimos. [clic]{.clic} Además, esa prueba pasó en el filo. Lo que nos da confianza es la de abajo: un modelo que solo conoció cafeterías de 2010 a 2014 también ordenó bien a las que vivieron la pandemia. Dos criterios no se cumplieron: no ordena mejor que la regla de la gente, y sus probabilidades no son exactas. Sirve para comparar lugares, no para adivinar el futuro. [clic]{.clic}

### 11. Cuánto vale · Alfredo · 6:15 a 7:10

> ¿Una ventaja tan pequeña vale algo? En pesos, sí. Cada barra es lo que se espera ganar o perder por cafetería, si se abre en los mejores lugares según cada regla. La intuición, el método publicado, el azar y las cadenas pierden. El modelo es el único que gana: unos 163 mil pesos más que elegir al azar. [clic]{.clic} En esos lugares sobrevive 65 por ciento, contra 48 en general. Con una advertencia: son pocas cafeterías y el margen de error es amplio. El modelo mejora la apuesta, no la garantiza. Jorge les cuenta qué tienen esos lugares y cómo se usa. [clic]{.clic}

### 12. Qué tienen los lugares que duran · Jorge · 7:10 a 7:50

> ¿En qué se fija el modelo? Sobre todo, en si hay otra cafetería en el mismo punto. Suena a mala noticia, pero dos de cada tres de esas están en un mercado, una plaza o un centro comercial. Y sobreviven más: 55 por ciento, contra 41 del resto. [clic]{.clic} Con las cadenas parece pasar lo contrario. Tener una a menos de 250 metros va con unos diez puntos menos, ya descontadas las demás diferencias del lugar. Es una señal, no una demostración, porque nos falta el dato de la renta. [clic]{.clic}

### 13. El mapa en vivo · Jorge · 7:50 a 9:05

> Todo esto ya se puede usar. Este es el mapa, en vivo. Más oscuro es más probabilidad de durar. *(Poner el cursor en un hexágono oscuro del centro.)* Me dice la probabilidad, el valor esperado en pesos, si conviene y las tres razones que más pesan. *(Mover el cursor a uno claro.)* Aquí la respuesta es otra. *(Señalar una zona gris.)* Lo gris es a propósito: son lugares distintos a los que el modelo conoció, y preferimos decir "no sabemos". Con el mapa se descartan zonas. Para un local exacto está la ficha, que acepta la inversión y la utilidad de cada quien. Pueden abrirlo en su teléfono con este código. *(Sacar el cursor del mapa antes de avanzar.)* [clic]{.clic}

### 14. Cómo se mantiene · Jorge · 9:05 a 9:45

> ¿Y después? El mapa ya está en línea, sin servidor y sin costo. [clic]{.clic} Cada semestre sale un directorio nuevo: se recalcula el mapa y se mide si la ciudad cambió. En la primera revisión, lo que más pesa sigue estable. [clic]{.clic} En 2029, con el próximo Censo Económico, sabremos quién sobrevivió y el modelo se entrena otra vez. [clic]{.clic} Lo que sigue es poner la ficha en una página web, agregar los mercados como variable y conseguir datos de rentas. [clic]{.clic}

### 15. La recomendación · Jorge · 9:45 a 10:25

> Si alguien quiere abrir una cafetería, le diríamos cuatro cosas. Haga sus números. Use el mapa para descartar. Evalúe cada local con la ficha. Y vaya al lugar, porque el modelo no ve la renta ni prueba el café. [clic]{.clic} No encontramos una fórmula. Encontramos un filtro, y sabemos cuánto se le puede creer. Muchas gracias.

## Tres cuidados al hablar

- **No decir** "el modelo predice quién cierra", "es rentable" ni "las cadenas causan cierres". Decir "ordena", "vale más que elegir al azar" y "va con menos supervivencia".
- **No esconder el 0.544.** Si lo preguntan, es una fortaleza decirlo primero: un número modesto, comprobado tres veces y traducido a pesos.
- **Si no saben una respuesta,** digan dónde está ("viene en la sección 5.8 del reporte") y sigan.

## Preguntas probables y sus respuestas

Cada respuesta está pensada para decirse en unos 20 segundos. Entre paréntesis va dónde está el sustento. Primero contesta quien tiene la pregunta asignada; si otro completa, que sea en una frase.

1. **¿Por qué no usar Google Maps?** Sus términos prohíben las descargas masivas [@google_terminos_maps], y no dice desde cuándo existe cada negocio ni cuándo cerró. El directorio del INEGI sí permite seguir el mismo negocio entre levantamientos. Street View solo lo usamos para la auditoría, a mano.
2. **¿Y si la etiqueta está mal?** La revisamos: 200 casos en Street View, sin ver qué decía el algoritmo. La precision y el recall van de {{ auditoria.recall_sobrevivio }} a {{ auditoria.recall_cerro }}. Queda cerca de 1 error en 20, lo declaramos, y eso limita a cualquier modelo (reporte §2.4).
3. **¿Qué tan bueno es ese AUC?** Modesto: {{ test.auc }} en el test y {{ cv.auc }} en la CV anidada. Quiere decir que de 100 parejas, una que sobrevivió y una que cerró, acierta entre 54 y 58; al azar serían 50. Sirve para descartar malos lugares, no para garantizar uno bueno. Un AUC de 0.9 aquí nos habría hecho sospechar de una fuga.
4. **¿Por qué no redes neuronales?** Son {{ particion.train }} cafeterías de entrenamiento en una tabla. Con tan pocos datos tabulares, el curso recomienda árboles y boosting [@caballero2026]. Además, el random forest quedó empatado con modelos más complejos: el límite está en la señal, no en el algoritmo.
5. **¿Qué pasó con el COVID?** Está dentro del periodo de la cohorte, así que el modelo aprendió de años atípicos. De las que abrieron antes sobrevivió {{ eda.sup_b }}; de las que lo vivieron, {{ eda.sup_a }} (en el entrenamiento). Aun así, un modelo entrenado solo con cafeterías anteriores ordenó bien a las que vivieron la pandemia (AUC {{ backtest.auc }}).
6. **¿Por qué t\* sale apenas arriba de la tasa base?** Solo conviene abrir si la probabilidad pasa de {{ negocio.t_estrella }}, y de las {{ cohorte.n }} cafeterías cerró {{ etiqueta.cierre_y_id }}: sobrevive menos de la mitad. Abrir al azar pierde dinero en promedio, y unos puntos más de probabilidad cambian la decisión. Por eso sirve ordenar lugares aunque el modelo sea modesto.
7. **¿Por qué la ubicación explica tan poco?** Porque no vemos lo que más depende del dueño: el producto, la renta, el servicio o su experiencia. Lo que más pesa de la ubicación es compartir el punto con otra independiente, en dos de cada tres casos dentro de un mercado, plaza o centro comercial: sobreviven {{ punto.comparte_superv }} contra {{ punto.resto_superv }} (`06` §6.1). Es asociación, no causa.
8. **¿Por qué bloques espaciales y no una partición al azar?** Dos cafeterías de la misma cuadra se parecen. Si una entrena y la otra evalúa, el modelo parece mejor de lo que es [@roberts2017cv]. Evaluamos en zonas que no vio, con una banda de {{ particion.banda_m }} de separación.
9. **¿Cómo saben que no hay fuga de información?** Por tres vías: una tabla que revisa variable por variable si existía en 2019, una alarma si el AUC pasaba de 0.85, y el proceso completo corrido con etiquetas al azar, donde todos los AUC salieron alrededor de 0.5. Declaramos lo que queda: faltan los negocios que cerraron en 2020.
10. **¿Por qué el intervalo t y no el bootstrap percentil?** El test solo tiene 12 bloques. Simulamos casos sin señal y el percentil decía "hay señal" hasta {{ calibracion.percentil_max }} de las veces, en lugar de 5%. La regla para cambiar de método se escribió antes de correr la simulación.
11. **¿Qué hace distinto a su modelo del paper?** El paper aprende dónde se ponen las cadenas y se califica con su propio score [@nguyen2025]. Nosotros usamos cierres reales, evaluamos en zonas no vistas y medimos en pesos. En la CV, su score tiene un AUC de {{ seleccion.b2a.auc }}: casi lo mismo que el azar.
12. **¿De dónde salen la inversión y la utilidad?** De los Censos Económicos 2019, para cafeterías de hasta 10 personas en la CDMX, en pesos de 2024 [@inegi_ce2019]. A la utilidad le restamos el trabajo del dueño y su familia que no cobra sueldo. Son promedios, no un local concreto.
13. **¿Qué pasa si cambian los supuestos financieros?** El umbral cambia mucho con la inversión: de {{ negocio.t_i_bajo }} si cuesta la mitad a {{ negocio.t_i_alto }} si cuesta el doble, es decir, nunca conviene. Con la tasa de descuento cambia menos, de {{ negocio.t_r_bajo }} a {{ negocio.t_r_alto }}. El orden de los lugares no cambia, y la ficha acepta los números de cada quien.
14. **¿Sirve para una cadena?** No. Solo aprendió de independientes. Una cadena tiene marca, capital y otros costos, y habría que entrenar otro modelo.
15. **¿Qué tan seguido hay que reentrenar?** Con cada Censo Económico, cada cinco años, porque solo entonces el directorio da de baja bien a los negocios chicos que cerraron. Entre censos se actualizan las variables y se vigila si cambiaron (PSI).
16. **¿Qué pasa en una zona sin cafeterías cerca?** El mapa la pinta en gris y no da calificación. Pasa si no hay ninguna cafetería de la cohorte a 1 km, o si alguna variable principal se sale de lo que el modelo vio.
17. **¿Por qué cinco años?** Es el tiempo entre dos Censos Económicos, que es cuando el directorio se depura de verdad. El seguimiento exacto es de unos 4.5 años.
18. **¿Cómo usaron la IA?** Claude programó, revisó y redactó. El equipo revisó y aprobó las decisiones, e hizo la auditoría a mano con una persona externa. Está registrado qué se pidió, qué se aceptó y dónde se equivocó (`bitacora/uso_ia.md`).
19. **¿Un modelo anterior a la pandemia habría servido?** Sí. Entrenamos otro modelo solo con cafeterías de 2010 a 2014, lo congelamos y lo evaluamos en las {{ cohorte.n }} que abrieron de 2016 a 2019: AUC de {{ backtest.auc }}, con un límite de {{ backtest.auc_limite_t }}, y {{ backtest.dve10 }} más en el 10% mejor. La prueba quedó escrita antes de ver el resultado. Su límite: esa etiqueta no está auditada (`06` §10).
20. **¿Una cadena cerca causa más cierres?** Todo apunta a que sí en las zonas comerciales, pero no lo demostramos. Con Double ML [@chernozhukov2018dml], una cadena a 250 m o menos va con {{ dml.principal }} de supervivencia (IC de {{ dml.principal_inf }} a {{ dml.principal_sup }}), y el placebo sale en cero. Falta la renta: las cadenas suelen ir a zonas de renta alta, y una renta alta también podría cerrar cafeterías (reporte §5.8).
21. **¿Qué harían con más tiempo?** Agregar "está en un mercado o plaza" como variable, auditar la etiqueta del modelo de 2014, conseguir rentas comerciales y buscar algo que mueva la ubicación de las cadenas sin afectar a las independientes, para medir mejor la causa.
22. **¿Qué tan reproducible es?** Un comando, `just reproducir`, baja los datos, verifica que sean los mismos y rehace los resultados. Lo hicimos desde cero, en una carpeta vacía: 4 h 20 min y las mismas tablas. Las reglas, las variables y el modelo quedaron fijados en el preregistro antes de abrir el test.
23. **Entonces, ¿el resultado es concluyente o no?** Con la regla que escribimos antes, sí: el límite del AUC es {{ test.auc_limite_t4 }} y tenía que pasar de 0.5. Pero está en el filo, y lo decimos: al repetir el cálculo con otras semillas pasa en {{ estabilidad.t0_pasa }} de los casos. La ganancia en pesos pasa en {{ estabilidad.n1_pasa }}, y el modelo de otra época pasa con claridad. Nuestra confianza viene del conjunto (reporte §5.1).
24. **¿Y la matriz de confusión?** Con la regla de abrir si la probabilidad pasa del umbral, el modelo aprueba {{ confusion.abiertas }} de {{ particion.test }} lugares: {{ confusion.tp }} sobrevivieron y {{ confusion.fp }} cerraron. En pesos, {{ confusion.neto }} a favor. Descarta bien a las que cierran (recall de {{ clasificacion.cierra_recall }}), pero deja pasar a muchas buenas (recall de {{ clasificacion.sobrevive_recall }}). El F1 de "cierra" es {{ clasificacion.cierra_f1 }} y el de "sobrevive", {{ clasificacion.sobrevive_f1 }} (reporte §5.2 y §5.3).
25. **¿Cómo lo pondrían en producción?** Ya funciona por lotes: sale una edición del DENUE, se recalculan las variables con el mismo código, se califica la ciudad y se publica el mapa. Es un sitio estático, sin servidor ni costo. No hace falta tiempo real, porque el directorio cambia dos veces al año. Lo que sigue es poner la ficha en un formulario web (reporte §6.3).
26. **¿Cómo sabrían que el modelo ya no sirve?** Ver si acierta tarda cinco años, porque hay que esperar a ver quién cerró. Mientras tanto vigilamos si la ciudad cambió (PSI): hoy, las diez variables que más pesan están estables. Con el censo de 2029 se mide el AUC otra vez y se reentrena (reporte §6.4).
27. **¿Por qué el random forest y no XGBoost, si tuvo mejor AUC?** La regla, escrita antes de ver resultados, elige por el error de las probabilidades, y en un empate gana el más sencillo. El random forest queda dentro del margen de error de XGBoost (± {{ seleccion.m4b.ee }}), y solo tiene dos perillas que ajustar. Además, al repetir todo el proceso cinco veces, el random forest salió elegido en tres (reporte §4.4 y §4.5).

## Referencias

::: {#refs}
:::
