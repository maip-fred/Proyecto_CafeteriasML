# Guion de la exposición (10 minutos)

Audiencia ejecutiva: hallazgos, valor generado y recomendaciones de despliegue. Una idea por diapositiva y unas 12 diapositivas (PLAN.md §15.3). Las cifras usan los mismos marcadores que el reporte (`{{ … }}`, `cafes.reporte.CIFRAS`): se llenan con las tablas, nunca a mano. **Tres ensayos cronometrados**; si alguno pasa de 9:45, se recorta.

| # | Minuto | Idea de la diapositiva | Qué se muestra | Cifras |
|---|---|---|---|---|
| 1 | 0:00–0:45 | **El gancho:** de cada 100 cafeterías independientes que abrieron de 2016 a 2019, unas {{ etiqueta.cierre_y_id }} ya no estaban cinco años después (con la etiqueta congelada, `y_id`). Abrir una cuesta unos {{ negocio.inversion }} | Una cifra grande | `etiqueta.*`, `negocio.inversion` |
| 2 | 0:45–1:30 | **La pregunta del cliente:** ¿dónde abro para seguir abierto en cinco años, y cuánto vale saberlo? | El cliente y su decisión | — |
| 3 | 1:30–2:15 | **Elegir bien vale dinero:** solo conviene abrir donde la probabilidad de sobrevivir pasa de t\* = {{ negocio.t_estrella }} | `negocio_ve_umbral.png` | `negocio.t_estrella`, `negocio.dve_meta` |
| 4 | 2:15–3:00 | **El método publicado aprende otra cosa:** dónde se ponen las cadenas, con R² de 0.99 y sin validación espacial [@nguyen2025] | La tabla del paper contra nosotros, resumida | — |
| 5 | 3:00–4:00 | **Una etiqueta real, auditada:** {{ cohorte.n }} cafeterías nuevas seguidas en el DENUE; 200 revisadas a mano en Street View, a ciegas. Cuando el directorio dice "cerró" acierta con precision {{ auditoria.precision_cerro }}, y cuando dice "sobrevivió", {{ auditoria.precision_sobrevivio }} | `gate0_embudo.png` y la tabla de la auditoría | `cohorte.n`, `auditoria.*` |
| 6 | 4:00–4:45 | **No hay regla de dedo:** ninguna idea simple separa a las que cierran (cadenas, oficinas, teléfono o web, historia de la zona). Con una cadena a 250 m o menos cierra {{ eda.h1_250 }}, pero lejos de toda cadena también {{ eda.h1_lejos }}: la relación tiene forma de U | `eda_h1.png` | `eda.h1_250`, `eda.h1_lejos` |
| 7 | 4:45–5:45 | **¿El modelo sirve?** Lectura preregistrada: AUC {{ test.auc }}; T0 {{ criterio.t0 }}, N1 {{ criterio.n1 }}. Antes del test, la CV anidada ya decía AUC {{ cv.auc }} y ΔVE₁₀ {{ cv.dve10 }}: ordena mejor que el azar, con poca ventaja | Lift por deciles | `test.*`, `criterio.*`, `cv.*` |
| 8 | 5:45–6:30 | **¿Cuánto vale?** ΔVE del top 10%: {{ test.dve10 }} por inversionista | Curva de beneficio en pesos | `test.dve10` |
| 9 | 6:30–7:00 | **Contra la intuición y el paper:** N3 {{ criterio.n3 }}, T2 {{ criterio.t2 }}, H5 {{ criterio.h5 }} | Barras de VE por método | `criterio.*` |
| 10 | 7:00–8:15 | **Demo:** el mapa y la ficha de una ubicación (con video de respaldo) | `docs/index.html` | — |
| 11 | 8:15–9:15 | **Cómo se mantiene:** dominio de aplicabilidad, monitoreo con PSI y reentrenamiento con cada edición del DENUE | Esquema del ciclo | — |
| 12 | 9:15–10:00 | **Recomendación y siguiente paso** | Tres viñetas | — |

## Quién expone y explica cada parte

| Responsable | Diapositivas | Tiempo | Tema que debe dominar | Preguntas |
|---|---|---|---|---|
| Valentina Covarrubias | 1 a 4 | 3:00 | El negocio: cuánto cuesta abrir, el umbral y qué hace distinto al paper | 1, 6, 11, 12, 13, 14, 17 |
| Alfredo S. Ibáñez Vargas | 5 a 8 | 3:30 | Los datos y el modelo: la auditoría, las fugas, el AUC "en el filo" y cuánto vale | 2, 3, 4, 5, 8, 9, 10 |
| Jorge D. Lafarga Axotla | 9 a 12 | 3:30 | El uso: la comparación, el mapa, la ficha, el monitoreo, las cadenas y la recomendación | 7, 15, 16, 19, 20, 21, 22 |

La 18, sobre el uso de IA, la deben poder responder los tres.

## Preguntas probables y sus respuestas

Cada respuesta está pensada para decirse en unos 20 segundos. Entre paréntesis va dónde está el sustento.

1. **¿Por qué no usar Google Maps?** Sus términos prohíben las descargas masivas [@google_terminos_maps], y no dice desde cuándo existe cada negocio ni cuándo cerró. El directorio del INEGI sí permite seguir el mismo negocio entre levantamientos. Street View solo lo usamos para la auditoría, a mano.
2. **¿Y si la etiqueta está mal?** La revisamos: 200 casos en Street View, sin ver qué decía el algoritmo. La precision y el recall van de {{ auditoria.recall_sobrevivio }} a {{ auditoria.recall_cerro }}. Queda cerca de 1 error en 20, lo declaramos, y eso limita a cualquier modelo (reporte §2.4).
3. **¿Qué tan bueno es ese AUC?** Modesto. {{ cv.auc }} en la CV anidada quiere decir que de 100 parejas, una que sobrevivió y una que cerró, acierta unas 58. Sirve para descartar malos lugares, no para garantizar uno bueno. Un AUC de 0.9 aquí nos habría hecho sospechar de una fuga.
4. **¿Por qué no redes neuronales?** Son {{ particion.train }} cafeterías de entrenamiento en una tabla. Con tan pocos datos tabulares, el curso recomienda árboles y boosting [@caballero2026]. Además, el random forest quedó empatado con modelos más complejos: el límite está en la señal, no en el algoritmo.
5. **¿Qué pasó con el COVID?** Está dentro del periodo de la cohorte, así que el modelo aprendió de años atípicos. Antes del COVID sobrevivía {{ eda.sup_b }} y después {{ eda.sup_a }}. Aun así, un modelo entrenado solo con cafeterías anteriores ordenó bien a las que vivieron la pandemia (AUC {{ backtest.auc }}).
6. **¿Por qué t\* sale apenas arriba de la tasa base?** Solo conviene abrir si la probabilidad pasa de {{ negocio.t_estrella }}, y en promedio sobrevive {{ eda.sup_a }}. Abrir al azar pierde dinero en promedio, y unos puntos más de probabilidad cambian la decisión. Por eso sirve ordenar lugares aunque el modelo sea modesto.
7. **¿Por qué la ubicación explica tan poco?** Porque no vemos lo que más depende del dueño: el producto, la renta, el servicio o su experiencia. Lo que más pesa de la ubicación es compartir el punto con otra independiente, casi siempre en un mercado o plaza: sobreviven {{ punto.comparte_superv }} contra {{ punto.resto_superv }} (`06` §6.1). Es asociación, no causa.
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
20. **¿Una cadena cerca causa más cierres?** Todo apunta a que sí en las zonas comerciales, pero no lo demostramos. Con Double ML [@chernozhukov2018dml], una cadena a 250 m o menos va con {{ dml.principal }} de supervivencia (IC de {{ dml.principal_inf }} a {{ dml.principal_sup }}), y el placebo sale en cero. Falta la renta: las cadenas van donde la renta es alta, y eso también cierra cafeterías (`10`).
21. **¿Qué harían con más tiempo?** Agregar "está en un mercado o plaza" como variable, auditar la etiqueta del modelo de 2014, conseguir rentas comerciales y buscar algo que mueva la ubicación de las cadenas sin afectar a las independientes, para medir mejor la causa.
22. **¿Qué tan reproducible es?** Un comando, `just reproducir`, baja los datos, verifica que sean los mismos y rehace los resultados. Las reglas, las variables y el modelo quedaron fijados en el preregistro antes de abrir el test.
