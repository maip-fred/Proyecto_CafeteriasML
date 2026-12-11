# Uso de IA en el proyecto

Política del curso: la IA es tutora, no chofer. Aquí registramos qué le pedimos, qué propuso, qué aceptamos, qué rechazamos, **dónde se equivocó** y cómo lo verificamos. Va como anexo del reporte (PLAN.md §1.2, paso 5).

**Herramienta:** Claude (Anthropic), modelo Opus 5.5, en Claude Code (`anthropic2026claude` en `referencias.bib`).

---

## 2026-12-07 a 2026-12-08: revisión de la propuesta y verificación de los datos

- **Qué pedimos:** revisar el borrador v1 de la propuesta y verificar que los datos existieran.
- **Qué propuso la IA:**
    - el rediseño de la propuesta (v2): cafeterías independientes nuevas, etiqueta por enlace entre censos, CV espacial, evaluación en pesos y crítica del paper;
    - descargar y revisar las ediciones del DENUE.
- **Qué aceptamos:**
    - la propuesta v2;
    - las hipótesis H1–H6, que no estaban en el v1 (ver `hipotesis.md`).
- **Qué decidimos nosotros:**
    - el cliente: inversionista independiente de 0 a 10 personas;
    - conservar los tres niveles;
    - un horizonte de 5 años;
    - el repositorio lo crea el equipo.
- **Dónde se equivocó y cómo lo vimos:** la ubicación de las ediciones 2010 y 2015 en el portal no era la que suponía. Se resolvió consultando la lista oficial de archivos del INEGI.
- **Cómo lo verificamos:** cada cifra de `PLAN.md` §4 sale de archivos descargados del INEGI, no de memoria.

## 2026-12-08: plan del proyecto y revisión independiente

- **Qué pedimos:** un plan fase por fase (`PLAN.md`) y una revisión independiente del plan.
- **Qué propuso la IA:** el plan, y una segunda instancia de IA lo revisó.
- **Qué aceptamos:** los 43 hallazgos de la revisión, entre ellos cuatro graves; todos se corrigieron (`PLAN.md` §19).
- **Dónde se equivocó:** el plan original tenía errores que la revisión encontró. El detalle está en la tabla de cambios de la §19.

## 2026-12-08: fuentes y citas

- **Qué pedimos:** que toda cifra, dato o porcentaje externo tuviera su cita correcta.
- **Qué propuso la IA:** el sistema de citas (APA 7 con pandoc y `referencias.bib`), el registro de cifras de `FUENTES.md` y una tasa de descuento con fuentes.
- **Qué decidimos nosotros:** la tasa base de 10% real (P5).
- **Dónde se equivocó la IA** (lo encontró ella misma al verificar):
    1. Había escrito que la Línea 7 del Metrobús abrió en 2021; abrió el 28 de febrero de 2018.
    2. Había escrito mal el nombre de la norma de la CLEE.
    3. La prima de "unos 5 puntos" de la tasa del 8% no tenía fuente.
- **Cómo lo verificamos:** cada referencia se verificó con su DOI, los metadatos del archivo o la página consultada, con su fecha.

## 2026-12-08: Fase 0, entorno y datos

- **Qué pedimos:** preparar el entorno, la descarga de datos y las plantillas.
- **Qué propuso la IA:**
    - `pyproject.toml`, `uv.lock` y el `justfile`;
    - los módulos `descarga.py` y `denue.py`, con sus pruebas;
    - `data/README.md` y las plantillas;
    - la licencia MIT.
- **Qué decidimos nosotros:**
    - repositorio público;
    - licencia MIT;
    - los commits los hace siempre un integrante del equipo, no la IA.
- **Dónde se equivocó la IA:**
    - En la primera versión de la receta `just test`, un argumento con espacios (`-m "not datos"`) se rompía. Se detectó al correrla y se agregó la receta `just test-rapido`.
    - Un aviso de pandas sobre las categorías se detectó al correr las pruebas, y se corrigió.
- **Cómo lo verificamos:**
    - 20 pruebas en verde;
    - los conteos de las nueve ediciones del DENUE coinciden con el inventario de `PLAN.md` §4.1, por ejemplo 9,226 cafeterías de la clase 722515 en 11/2020.

## 2026-12-08: Gate 0, enlace y muestra de auditoría

- **Qué pedimos:** el código del Gate 0 y los commits.
- **Qué propuso la IA:**
    - los módulos `nombres.py`, `geo.py`, `enlace.py`, `auditoria.py`, `cohortes.py`, `finanzas.py` y `graficas.py`, con sus pruebas (41);
    - el notebook `02_enlace_etiqueta.ipynb`;
    - cuatro desviaciones del plan: genéricos por vocabulario, auditoría ciega con dos archivos, equivalencias de `estado_real` e `id_cifrado` corto (`PLAN.md` §7).
- **Qué decidimos nosotros:** la auditoría la hicimos nosotros, a mano. Las cadenas dudosas y P4 las delegamos a la IA (entrada siguiente).
- **Dónde se equivocó la IA:**
    - La regla de cadenas, tal como estaba en el plan, contaba como "marca" nombres que solo describen el giro ("jugos y licuados sin nombre", 168 unidades). Se vio al revisar la tabla de cadenas, y se agregó la regla de vocabulario.
    - Las primeras figuras tenían el pie de fuente encimado y un título que chocaba con otro; se corrigieron al revisarlas.
- **Cómo lo verificamos:**
    - las pruebas con datos de juguete;
    - la robustez contra 11/2024 y 11/2026;
    - la revisión de que ninguna salida del notebook muestre razón social ni datos de contacto.

## 2026-12-08: decisiones que el equipo delegó a la IA

El equipo pidió a la IA decidir "lo que más beneficie al análisis" en tres temas. Las decisiones quedan aquí con su justificación, para que el equipo pueda revisarlas.

1. **Cadenas dudosas** (13 marcas): ninguna se cuenta como cadena (`cadenas_revisadas.csv`). Son nombres que comparten dueños independientes, sin un franquiciante común, como "La Michoacana" o "Jugos y licuados" más un nombre de pila. Son el tipo de negocio de nuestro cliente. Efecto: la cohorte pasa de 3,308 a 3,345.
2. **P4** (D17): el Gate 0 se decide con la estimación puntual ≥ 0.90, y siempre se reportan el IC y las cotas. Exigir el límite inferior del IC, con 200 casos, podría mandar el proyecto al Plan B por falta de muestra, y el Plan B (`y_sitio`) resultó medir densidad.
3. **Configuración del repositorio:** solo *squash merge*, borrado automático de las ramas fusionadas y GitHub Pages desde `main/docs`.

- **Qué hizo además la IA:** cambió la hoja de auditoría para que se comparta como hoja de cálculo privada, sin que los compañeros necesiten la sal ni el repositorio. También creó `PENDIENTES.md`, a pedido del equipo.
- **Dónde se equivocó la IA:** la plantilla de respuestas no se regeneró al cambiar la muestra y quedó con identificadores viejos. Estaba vacía; se detectó al comparar sus `id_cifrado` con la hoja y se regeneró.

## 2026-12-08: Fase 1, entendimiento del negocio

- **Qué pedimos:** arrancar la Fase 1 en paralelo a la auditoría.
- **Qué propuso la IA:**
    - `finanzas.py` lee el CE 2019 y calcula π, I, G, t\*, la sensibilidad, la malla de N2, el deflactor del INPC y el efecto mínimo detectable, con sus pruebas;
    - el notebook `01_negocio.ipynb`, la tabla `supuestos_financieros.csv` y las secciones 1, 2, 9 y 10 de `preregistro.md`;
    - dos decisiones para que el equipo las revise en el PR: D18 (malla de N2 en escala logarítmica) y D19 (el CE 2019 como base, porque el CE 2024 no tiene archivo descargable);
    - mostrar π, I y t\* por alcaldía. Así se ve que π e I se mueven juntos y que t\* es más estable de lo que sugiere la sensibilidad de un supuesto a la vez.
- **Qué decidimos nosotros:** aprobar D18 y D19, y pedir la clave de la API del INEGI para bajar el INPC en lugar de exportarlo a mano (entradas de más abajo).
- **Dónde se equivocó la IA:**
    - La primera versión del texto del notebook decía que el rango de 0.5 a 2 veces cubría a casi todas las alcaldías. No era así: en 5 de 10, π es menos de la mitad del de la ciudad.
    - También decía que I caía dentro de los dos rangos comerciales, y queda algo por debajo de uno de ellos. Las dos afirmaciones se corrigieron al cotejar el texto con las tablas.
    - Varias entradas del proyecto estaban fechadas el 2026-12-09, porque se tomó la fecha UTC. Se corrigieron a la fecha local.
- **Qué no hizo la IA, a propósito:** no usó la API interna de la calculadora de inflación del INEGI. Funciona con un token incrustado en la página y no es una vía pública documentada, así que el INPC se exporta a mano.
- **Cómo lo verificamos:**
    - `finanzas.supuestos()` reproduce desde el archivo del censo las cifras de la propuesta (π = $182,103, I = $364,787, t\* = 0.528);
    - el efecto mínimo detectable y las cifras por unidad se comprobaron contra cálculos a mano;
    - las citas nuevas (boletín 087/15 del INEGI y dos sitios comerciales) se leyeron en la fuente antes de agregarlas al `.bib`.

## 2026-12-08: documentación y reproducibilidad

- **Qué pedimos:** que todo el código esté documentado y que el proyecto se pueda replicar completo, como pide el profesor. También preguntamos si se puede ganar poder en la evaluación.
- **Qué hizo la IA:**
    - Corrigió un riesgo que encontró: sin la sal privada, el notebook `02` inventaba una sal nueva y sobrescribía `auditoria_enlace.csv`, y con eso rompía la unión con las respuestas. Ahora usa los archivos publicados y nunca los sobrescribe. Propuso publicar la sal al cerrar el Gate 0 (D20).
    - Cambió las tablas del notebook `01`, que usaban el `Styler` de pandas (su salida cambiaba en cada corrida), por una salida determinista.
    - Agregó `just notebooks`, `just reproducir` y la sección "Reproducir todo" del README.
    - Documentó las funciones privadas y los módulos de prueba; ruff ahora lo exige.
    - Simuló el poder de varias pruebas posibles para N1 y propuso P6, que decide el equipo.
- **Dónde se equivocó la IA:**
    - El diseño de la sal de la auditoría (Gate 0) no había previsto que alguien sin la sal corriera el notebook.
    - Los PR quedaron en borrador y apilados, y eso confundió al fusionar. El PR #4 llevó todo a `main` con el correo personal como autor.
- **Cómo lo verificamos:** clonamos la rama en una carpeta limpia, sin `.env`, y corrimos datos, `interim`, pruebas y notebooks. Las tablas de `reports/tablas/` y `data/manual/` quedaron idénticas, la cohorte tiene el mismo SHA-256 y el notebook `01` da las mismas salidas en dos corridas.

## 2026-12-08: criterios de éxito (D18, D19 y D21)

- **Qué pedimos:** revisar si D18 y D19 eran lo mejor para el proyecto, y decidir P6, el poder de la evaluación.
- **Qué propuso la IA:**
    - Confirmar D19.
    - Cambiar N2. Al revisar D18 encontró que N2, tal como estaba en el plan, era imposible de cumplir: ni con supervivencia de 100% en el top 10% pasaba de 79.6% de la malla. Propuso medirlo con los escenarios desfavorables de la tasa y el horizonte (0.598 y 0.697) y dejar la malla como figura.
    - Para P6: T0, N1 unilateral y CV espacial anidada, con una tabla de lectura fijada de antemano, y el backtest B → A como primera prioridad del nivel 2. Lo respaldó con una simulación de poder que quedó en `finanzas.simular_poder` y en el notebook `01`.
- **Qué decidimos nosotros:** aprobamos las tres propuestas, (b) en el caso de P6.
- **Dónde se equivocó la IA:**
    - El criterio N2 imposible lo escribió la IA en el plan, y no comprobó en la Fase 1 que se pudiera cumplir.
    - En el chat dijo que la etiqueta de la cohorte B incluía el COVID. Es al revés: B mide de 2014 a 2019 y A, de 2019 a 2024. El plan ya lo decía bien.
- **Cómo lo verificamos:**
    - el porcentaje de la malla se calculó con `finanzas.malla_ve` y quedó como prueba;
    - la simulación da un nivel de 5% cuando el modelo no ordena nada (AUC 0.5), como debe ser, y es reproducible con la semilla.

## 2026-12-08: revisión de coherencia

- **Qué pedimos:** que todos los cambios sean coherentes con `PLAN.md` y con los archivos que ya existían.
- **Qué encontró y corrigió la IA:**
    - **La propuesta.** El plan dice que se actualiza cuando cambian los criterios, y tenía los de antes. Pasó a la v2.3 con los mismos criterios del plan, y el PDF se regeneró.
    - **Menciones viejas.** Se cambiaron las referencias a `just todo`, que ya no existe, por `just reproducir`, y se corrigió la descripción de `CAFES_NIVEL`.
    - **Avances que citaban ramas y PR cerrados.**
    - **Tres descripciones distintas de la sal.** Ahora son una sola, la de D20.
    - **La regla de dónde se anotan las decisiones de la IA** (§1.4.5), que no coincidía con lo que hacíamos.
    - **Tablas del plan.** Se pusieron al día las de módulos y pruebas y el checklist de la §16.
- **Cómo lo verificamos:** con búsquedas de cada cifra, nombre o regla que cambió, en todos los archivos del repositorio. Las pruebas y el lint pasan, y el PDF de la propuesta se generó sin advertencias de citas.

## 2026-12-08: cierre de la Fase 1 (INPC)

- **Qué pedimos:** pasar las cifras a pesos de 2024 y cerrar la Fase 1.
- **Qué hizo la IA:**
    - Buscó una vía oficial para el INPC. La página de índices de precios del INEGI se quedó en julio de 2024, y el Banco de Indicadores no tiene el INPC. Con la clave gratuita que pidió el equipo, lo bajó de la API oficial.
    - Agregó el módulo `inpc.py` y la receta `just inpc`. La clave vive en `.env` y nunca se imprime.
    - Pasó el notebook `01` a pesos de 2024 (deflactor 1.3504) y escribió la entrada de la bitácora.
- **Qué decidimos nosotros:** pedir la clave de la API en lugar de exportar a mano.
- **Qué no hizo la IA, a propósito:** no usó la API interna de la calculadora del INEGI, que trae una clave incrustada en la página.
- **Dónde se equivocó la IA:**
    - Primero mandó al equipo a la página de índices de precios, que estaba desactualizada, y luego al Banco de Indicadores, que no tiene el INPC.
    - Al pasar a pesos de 2024, la figura del valor esperado quedaba cortada, porque su eje estaba fijo. Ahora se ajusta a los datos.
- **Cómo lo verificamos:**
    - en el catálogo de la API, la serie 910392 es mensual y tiene base 2018 = 100;
    - sus valores coinciden con los boletines del INEGI: diciembre de 2024 = 137.949, con 0.38% mensual y 4.21% anual; diciembre de 2018, con 0.70% mensual y 4.83% anual. Quedó como prueba con datos;
    - volver a bajarla da exactamente el mismo archivo.

## 2026-12-09: preparación de la auditoría

- **Qué pedimos:** todo lo necesario para hacer la auditoría.
- **Qué hizo la IA:**
    - Armó dos Excel, uno por revisión, con una pestaña de instrucciones, listas desplegables, validación de años y enlaces a Google Maps y Street View. Están en el módulo `hoja_auditoria.py` y las recetas `auditoria-excel` y `auditoria-importar`.
    - El importador solo llena respuestas vacías y nunca borra las capturadas.
- **Dónde se equivocó la IA:**
    - En la hoja del Gate 0, la segunda revisión de cada caso quedaba en la fila de junto a la primera, así que quien revisaba la segunda veía la primera. Por eso ahora hay dos archivos.
    - La tabla de columnas de la §7.4 del plan seguía poniendo el estrato y las etiquetas en el archivo de respuestas, contra la auditoría ciega. Ya se corrigió.
    - Al cerrar la Fase 1 movió `escribir_o_verificar` de módulo y no actualizó el notebook `02`: con la sal, el notebook fallaba. Las pruebas no lo vieron porque el clon limpio corre sin la sal. Lo encontró al preparar el ensayo del Gate 0.
    - La primera hoja no traía la dirección. Cuando Alfredo preguntó de dónde salían los datos, la IA comparó la hoja contra el DENUE original: nombres y coordenadas idénticos, pero 55 de los 200 puntos comparten coordenadas exactas con 3 o más negocios (puntos aproximados, muchos en mercados o plazas). Se agregaron la dirección del INEGI, con su enlace de búsqueda, y la marca de mercado o plaza.
- **Cómo lo verificamos:** con pruebas automáticas que llenan un Excel como lo haría una persona, lo importan dos veces y comprueban que una respuesta ya capturada no se puede cambiar sin `--forzar`.

## 2026-12-09: la decisión del Gate 0, programada antes de ver respuestas

- **Qué pedimos:** avanzar en todo lo que no necesite la auditoría.
- **Qué hizo la IA:**
    - Programó todo el cálculo de la condición 1 del Gate 0 (`auditoria.decidir_gate0`): kappa, desacuerdos y resoluciones, regla de posible reemplazo, métricas, etiqueta principal y condición 1. Lo conectó al notebook `02`.
    - Lo ensayó con 240 respuestas inventadas sobre la muestra real; ese ensayo no se guarda en el proyecto. Corre en unos 20 segundos.
- **Qué fijó antes de ver respuestas, y por qué:**
    - En empate, la regla de posible reemplazo es "cierre".
    - La regla se aplica a toda la cohorte, auditados incluidos.
    - Desacuerdo quiere decir que las revisiones no coinciden en sobrevivió/cerró; también cuenta que solo una diga no verificable.
    - El plan no decía qué hacer en estos casos, y con unos 10 casos para decidir, el empate es posible.
- **Qué encontró:** en el ensayo, una etiqueta que acierta 92% de las veces deja la condición 1 justo en el límite del 90%. El umbral es exigente para el tamaño de la muestra; la D17 ya lo anticipaba.
- **Cómo lo verificamos:** con `tests/test_gate0.py`, auditorías de juguete en las que se sabe qué debe salir, incluidos los dos empates.
- **2026-12-09, sellado del test:** la IA programó `particion.py` y sus pruebas, pero **no lo corrió con datos reales**. La elección de los bloques de test usa la etiqueta, y correrla con la provisional sería escoger el test dos veces. Se corre una sola vez, con la etiqueta congelada.

## 2026-12-09: D22 y sellado del test

- **Qué pedimos:** seguir avanzando con respuestas inventadas de la auditoría, porque esperamos que la etiqueta acierte al menos 90%.
- **Qué hizo la IA:**
    - No usó las respuestas inventadas. Habrían sido resultados falsos en el proyecto, y como salieron de una de las etiquetas, la habrían elegido por construcción.
    - En su lugar propuso D22: elegir el test con la regla del plan cumplida con las cuatro etiquetas candidatas a la vez, para que el test no dependa de la auditoría.
    - Con la aprobación del equipo, selló el test con `just sellar`.
- **Qué decidimos nosotros:** aprobar D22 y sellar el test antes de terminar la auditoría.
- **Dónde se equivocó la IA:** al comprobar que volver a sellar da el mismo test, usó `hash()` de Python, que cambia en cada proceso, y la comprobación falló sin que el test hubiera cambiado. Se repitió con SHA-256.
- **Cómo lo verificamos:**
    - Por fuerza bruta con los datos reales: no hay cafeterías repetidas, ningún bloque de test está en el entrenamiento y la distancia mínima entre entrenamiento y test es de 1,001 m.
    - Dos corridas más de `just sellar` dan el mismo test y el mismo entrenamiento (SHA-256 de los `id`), y no cambian `bloques.csv`.

## 2026-12-09: fuentes y calidad de los datos (Fase 2)

- **Qué pedimos:** avanzar en la Fase 2 con lo que no usa la etiqueta.
- **Qué hizo la IA:** `calidad.py`, los notebooks `00_datos` (tabla de fuentes) y `03_eda_calidad` (calidad por edición, vacíos, coordenadas, `fecha_alta`, puntos aproximados, enlace y decisiones de limpieza), con pruebas.
- **Qué encontró:**
    - 550 negocios de 11/2020 con una coordenada en el océano Pacífico; no afectan la cohorte ni la etiqueta.
    - Una de cada cuatro cafeterías del entrenamiento está en un punto compartido.
    - 05/2025 ya usa el SCIAN 2023 en algunos sectores, aunque su diccionario diga 2018.
- **Dónde se equivocó la IA:**
    - Escribió que los "duplicados" por nombre y coordenadas eran negocios distintos sin comprobarlo. Al comprobarlo, resultó cierto en 90% de los grupos, y el 10% restante quedó como limitación.
    - Por el diccionario de datos, concluyó que la clasificación no cambió entre 11/2020 y 05/2025. Los códigos mostraron cambios del SCIAN 2023 en otros sectores, y se corrigió: la clase 7225 no cambia, pero el mapa de despliegue necesita una equivalencia.
    - Un primer texto decía que el punto del Pacífico solo estaba en 11/2020, pero también aparece en 11/2024.
- **Cómo lo verificamos:** cada afirmación del notebook tiene una celda que la calcula, y los conteos del DENUE se comparan contra el inventario de la verificación de datos (`assert` en `00_datos`).

## 2026-12-09: variables del DENUE (primera versión)

- **Qué pedimos:** seguir con las variables mientras se termina la auditoría.
- **Qué hizo la IA:** `variables.py` y el notebook `04_variables`: competencia, cadenas, demanda, población diurna, historia de la zona y las del establecimiento para las 2,261 cafeterías del entrenamiento (45 variables), con el diccionario de datos y 8 pruebas en un barrio de juguete.
- **Dónde se equivocó la IA:**
    - **Una fuga.** La primera versión contaba como competencia y demanda los 6,816 negocios de la edición 11/2020 que entraron al directorio en 2020, después de la fecha t0 (2019-12-31). Lo encontró al revisar la prueba que pedía el plan ("la X no cambia si se agregan establecimientos posteriores a t0"). Ahora se quitan antes de calcular, y la prueba comprueba que, sin el filtro, el resultado sí cambiaría.
    - Las cadenas se marcaban antes de ese filtro, así que una marca podía contar unidades posteriores a t0. Se invirtió el orden.
    - Con `np.histogram`, un negocio a exactamente 250 m caía en el segundo anillo, y la regla dice "a 250 m o menos". Se cambió a `searchsorted`.
- **Cómo lo verificamos:** pruebas con distancias conocidas (0.001° de latitud son unos 111 m), cada cifra del texto del notebook contra su salida, y dos corridas idénticas.

## 2026-12-09: variables del Censo y de movilidad (Fase 3)

- **Qué pedimos:** seguir con el Censo y el Metro.
- **Qué hizo la IA:**
    - `censo.py`: interpolación por área en círculos de 500 m, con las reglas de la §10.2.
    - `movilidad.py`: estaciones abiertas en t0.
    - Las dos secciones nuevas de `04_variables`, con 7 pruebas.
- **Qué encontró:**
    - El archivo oficial de SEMOVI trae el año de apertura de cada estación, y eso resolvió casi todo el pendiente de estaciones.
    - 20 estaciones de Metrobús venían sin año. Casi todas fueron renombradas después de 2019, y se resolvieron con fuentes que un subagente leyó página por página.
    - 2 AGEB del Censo no tienen polígono (0.08% de la población).
- **Dónde se equivocó la IA:**
    - En un cálculo de sensibilidad contó La Merced como verificada, y concluyó que las estaciones dudosas cambiaban una sola cafetería. Con La Merced como dudosa eran 42. Se corrigió el texto, y La Merced quedó como inferencia explícita, con su sensibilidad.
    - Escribió la nota de La Merced en el CSV con comas y sin comillas, y la prueba lo detectó. Se reescribió con el módulo `csv`.
    - Una prueba comparaba índices después de reiniciarlos. Se corrigió para comparar los años.
- **Qué no hizo, a propósito:** no tomó como verificado lo que solo venía en el resumen del buscador o del lector de páginas. Solo citó lo que estaba en el texto literal.
- **Cómo lo verificamos:** pruebas con geometrías cuyo resultado se conoce, la sensibilidad de cada decisión sobre estaciones, cada cifra del notebook contra su salida y dos corridas idénticas.

## 2026-12-09: auditoría de fugas y X del test sellada (Fase 3)

- **Qué pedimos:** seguir con la tabla de fugas.
- **Qué hizo la IA:**
    - `fugas.py`: la tabla de la §10.3 (una fila por variable, con la fecha del dato, si existía en t0, si un inversionista la tiene hoy, el riesgo que queda y las pruebas que lo garantizan), tres comprobaciones con datos y una alarma de AUC por variable.
    - `matriz.py`: una sola función (`construir`) arma la X completa, y el notebook comprueba que da lo mismo que sus partes.
    - `particion.sellar_variables()` (`just sellar-variables`): escribe la X del test con esa misma función, sin mostrarla. `cargar_x_test()` la abre solo con el modelo congelado, y la prueba de los notebooks ahora también la vigila.
    - La §9 de `04_variables` y 9 pruebas nuevas.
- **Qué encontró:**
    - La edición 11/2019 se publicó antes de t0. 11,097 negocios que estaban en ella ya no están en 11/2020: su salida es información posterior a t0, la única fuga que quedaba. Devolverlos cambia el AUC de cada variable en 0.005 como mucho, así que se conserva el diseño.
    - En 11/2019 la clase 722515 traía cientos de clubes de nutrición, que el INEGI corrigió en 2020: 378 de las 720 "cafeterías de cadena" de 11/2019 son clubes. Es un hallazgo de calidad, no una fuga.
- **Dónde se equivocó la IA:**
    - Su primera comparación contra 11/2019 mezcló dos cosas: las variables de cadenas cambiaban mucho (correlación de 0.31 a 0.55), y parecía una fuga grande. Al revisar qué cadenas cambiaban, la causa resultó ser la reclasificación de los clubes. Por eso la comprobación final aísla las bajas (`universo_con_bajas`) y deja la clasificación de 11/2020.
    - Dos cifras del plan salieron primero de corridas exploratorias y no de un notebook: la correlación de las cadenas contra 11/2019 y los clubes que quedan en 05/2025. La primera ya se calcula en `04_variables` §9.1. La segunda quedó en `PENDIENTES.md` #36 como "conteo exploratorio por verificar".
- **Qué no hizo, a propósito:**
    - **No eligió nada con la etiqueta.** Los AUC de cada variable sola se vieron primero en una corrida exploratoria, antes de escribir el notebook. El umbral de la alarma no se fijó después de verlos: es el aviso de fuga de la §11 (AUC > 0.85), escrito antes, y se usa solo como alarma. La selección de variables es la §10.4, dentro de la validación cruzada.
    - No mostró ni un valor del test: `sellar_variables()` devuelve solo sus filas, sus columnas y el SHA-256 del archivo.
- **Cómo lo verificamos:**
    - Pruebas con datos de juguete para cada función.
    - Una prueba que comprueba que cada prueba citada en la tabla existe.
    - Cada cifra del texto del notebook contra su salida.
    - Dos corridas idénticas del notebook y de la X del test (mismo SHA-256).

## 2026-12-09: variables casi repetidas, atípicos y `Pipeline` (Fase 3)

- **Qué pedimos:** seguir con lo de la Fase 3 que no necesita la auditoría.
- **Qué hizo la IA:**
    - `seleccion.py`: primer paso de la selección (§10.4), los pares con \|r\| > 0.9.
    - `pipeline.py`: el preprocesamiento de la §10.5 y el reporte de atípicos de la §10.1.
    - El mapa de calor de correlaciones y las secciones 10 a 12 de `04_variables`.
    - 9 pruebas nuevas, entre ellas una que comprueba, con la CV espacial del proyecto, que cada fold aprende sus propios percentiles.
- **Qué decidió y por qué** (el plan no lo fijaba):
    - **El r de Spearman**, porque no cambia con log(1 + x) y no lo dominan los atípicos. Antes de decidir comparó tres medidas. Con el Pearson sin transformar, la competencia, el comercio y los restaurantes a 250 m parecían repetidos. La IA comprobó que eso lo producen las cafeterías que comparten el punto con un mercado entero: sin ellas, la correlación baja a 0.47–0.72.
    - **"La más interpretable"** se volvió una regla escrita antes de aplicarla: la que usa una hipótesis o un baseline y, si no, la primera del diccionario.
    - **`auto_500` sale en el límite** (0.903 con Spearman, 0.86 con Pearson). Se dejó la regla como estaba, en lugar de ajustar el umbral a mano.
    - **El indicador de faltante va en una rama aparte**, y las binarias no se winsorizan. Si no, el recorte en p1–p99 borraría una binaria con menos de 1% de unos.
- **Dónde se equivocó la IA:**
    - El primer `Winsorizador` no guardaba los nombres de las columnas, y el `ColumnTransformer` falló al pedir la salida en pandas. Se arregló con las herramientas de scikit-learn (`validate_data`, `OneToOneFeatureMixin`).
    - Escribió una prueba de atípicos que no comprobaba nada, y la reescribió antes del commit.
    - Una prueba esperaba los percentiles sin imputar, y el `Pipeline` imputa primero. Se corrigió la prueba, y el orden quedó explicado en el módulo.
    - En el notebook decía que los atípicos "son reales", sin haberlo verificado. Se cambió por lo que sí se sabe: cerca de 1% por variable, y no hay forma de distinguir un valor extremo real de un error.
- **Cómo lo verificamos:** pruebas con resultados conocidos, cada cifra del notebook contra su salida, la figura revisada a ojo y dos corridas idénticas (notebook y figura).

## 2026-12-09: código de la Fase 4 y pasos 2 y 3 de la selección, sin la etiqueta real

- **Qué pedimos:** avanzar en todo lo que no necesita la auditoría, mientras Alfredo termina los 200 casos.
- **Qué hizo la IA:**
    - `baselines.py` (B0, B1, B2a y B2b), `modelos.py` (folds, M1–M4, Optuna, calibración, regla de un error estándar, modelo final y CV anidada), `evaluacion.py` (métricas y ECE) y `etiqueta.py`.
    - Los pasos 2 y 3 de la selección en `seleccion.py`.
    - 25 pruebas nuevas con datos de juguete.
- **Cómo evitó ver resultados antes de tiempo:**
    - Nada corre con la etiqueta real hasta que el Gate 0 la escriba en `preregistro.md` §3 (`etiqueta.congelada()`).
    - Las pruebas usan datos de juguete con una señal conocida, para comprobar que los modelos aprenden, y con una etiqueta al azar, para comprobar que la alarma de fuga no se dispara sin motivo.
    - El ensayo con la X real usó una **etiqueta al azar**: solo midió que todo funcione y cuánto tarda, y no se guardó nada.
    - Las reglas que el plan no fijaba quedaron escritas en `preregistro.md` §7 y §8 **antes** de entrenar. Son tres: cómo se combinan la L1 y la permutación, el preprocesamiento de B1 y la rejilla de poda de M2.
- **Dónde se equivocó la IA:**
    - Calculó mal a mano la PR-AUC de un caso de prueba (0.5 en lugar de 0.417), y la prueba lo detectó.
    - Las pruebas de modelos tardaban más de 3 minutos, por la rejilla completa de M2 y de M3. Se hicieron configurables: los valores del plan siguen siendo los de `Ajustes()`, y una prueba lo verifica.
    - **Corrió un comando desde la carpeta equivocada:** `ruff check ..` revisó la carpeta personal del usuario en lugar del proyecto. Solo leyó, porque `check` sin `--fix` no modifica nada, y el `ruff format` del mismo comando apuntaba a carpetas que no existen. Se comprobó que no se tocó nada fuera del proyecto. Desde entonces usa rutas absolutas.
    - Primero escribió el código de la Fase 4 en la rama del PR #16. Lo pasó a una rama local nueva, sin subirla, para no abrir un PR encadenado.
- **Sesgos que declaró en lugar de esconder:** en M1 y M2, la elección de C y de `ccp_alpha` usa el preprocesamiento del fold externo completo. No afecta la evaluación fuera de fold.

## 2026-12-09: D23 y la revisión 2 de la auditoría

- **Qué pedimos:** entender para qué sirve combinar la L1 con la permutación antes de aprobar la regla.
- **Qué hizo la IA:** explicó el punto ciego de cada método y comparó tres opciones (no quitar nada más, quitar con una sola señal, quitar solo si las dos coinciden). Recomendó la tercera y dijo con franqueza que la ganancia en AUC será pequeña: el beneficio es la justificación y la interpretación. También declaró el sesgo que deja hacer la selección una sola vez.
- **Qué decidimos:**
    - Alfredo aprobó la regla como **D23**.
    - La revisión 2 de la auditoría la hará una persona fuera del equipo. La IA la registró como precisión del protocolo, no como decisión nueva, porque lo que exige la §7.4 es independencia, no pertenecer al equipo. Señaló que falta la tercera persona para los desacuerdos (`PENDIENTES.md` #38).
- **Qué corrigió de lo que ya estaba escrito:** la D22 permitía entrenar con la etiqueta provisional, pero en la práctica no se hizo. El código se probó solo con etiquetas al azar, y quedó anotado en el registro de cambios del plan.

## 2026-12-09: malla H3 del despliegue (Fase 3)

- **Qué pedimos:** seguir con la malla del mapa.
- **Qué hizo la IA:**
    - `malla.py`, `matriz.contexto_despliegue()`, `movilidad.abiertas_en()` y `data/manual/cierres_temporales.csv`.
    - La §13 de `04_variables`: 8,828 celdas con la información al 2025-05-31, el mismo código del entrenamiento y el perfil típico.
    - 6 pruebas nuevas.
- **Cómo verificó las estaciones cerradas en 2025:**
    - Un subagente leyó completas las páginas de las Líneas 1 y 12 en Wikipedia, y luego las dos notas de prensa que esas páginas citan.
    - La IA solo usó lo que dicen literalmente: Proceso, el 23 de abril de 2025, dice que Juanacatlán, Tacubaya y Observatorio «permanecen sin servicio», y Por Esto, el 16 de noviembre de 2025, dice que ese tramo reabrió.
    - En Tacubaya solo quitó el andén de la Línea 1, porque ninguna fuente dice que cerraran las Líneas 7 y 9.
- **Qué encontró:**
    - En 05/2025, cinco nombres que no son marcas contaban como cadena. Dos de ellos ya estaban mal marcados en 2015, con 11 unidades.
    - El archivo de SEMOVI llega hasta estaciones de 2023.
    - La malla tiene zonas mucho más vacías que las que vio el modelo.
- **Dónde se equivocó la IA:**
    - **Primero puso los nombres genéricos en `cadenas_revisadas.csv`, y eso cambió el SHA-256 del archivo de la cohorte sellada.** Solo cambiaba una columna informativa (`motivo_cadena` de una cafetería); la marca de cadena, las filas y las etiquetas eran las mismas. Lo detectó al volver a correr el notebook 02, deshizo el cambio y puso los nombres en `nombres_genericos.csv`, que da la misma marca sin tocar ese archivo. Comprobó que la cohorte y el notebook 02 quedaran idénticos byte por byte.
    - Escribió que en Xochimilco quedaban celdas fuera del mapa leyendo la figura a ojo. Al contarlas, solo eran 58 (6%): las que quedan fuera están sobre todo en Milpa Alta y Tlalpan. La tabla quedó en el notebook y el texto se corrigió.
    - El texto del notebook nombraba el archivo de la cohorte sellada, y la prueba que lo prohíbe lo detectó. Se cambió la frase.
    - **Un descuido anterior:** al agregar `estaciones_sin_anio.csv` hace dos PR no volvió a correr el notebook `00`, así que la tabla de fuentes no la incluía. Ya se corrigió.
    - Estimó mal el tamaño de una celda H3 (0.1 km²): en la latitud de la CDMX mide 0.12 km² en promedio. Lo comprobó contra la superficie de la ciudad.
- **Qué cuidó a propósito:** la historia 11/2020 → 05/2025 del mapa incluye el desenlace de cafeterías del test. No es una fuga, porque el mapa no evalúa, pero no muestra ese dato por zona ni como tasa antes de congelar el modelo.

## 2026-12-09: Fases 4 a 6 listas para correr al congelar la etiqueta

- **Qué pedimos:** dejar listos el modelado, la evaluación y el mapa, para que después del Gate 0 todo sea correr y escribir. Al terminar, que un subagente revise que todo se hizo bien.
- **Qué hizo la IA:**
    - **Código:**
        - los pasos 2 y 3 de la selección (`04` §14);
        - los notebooks `05_modelado`, `06_evaluacion`, `08_despliegue` y `09_monitoreo`;
        - siete módulos: `preregistro`, `modelado`, `criterios`, `mapa`, `ficha`, `monitoreo` y `ensayo`;
        - las recetas `just congelar`, `just evaluar-test` y `just ensayo`;
        - 43 pruebas nuevas (201 en total).
    - **Ensayo de punta a punta** con etiquetas al azar en una copia aislada del repositorio.
- **Qué cuidó a propósito:**
    - Los criterios se calculan con las reglas exactas del preregistro (§1), escritas antes de ver el test.
    - El test real nunca se copia al ensayo: el "test" del ensayo son bloques del entrenamiento.
    - El modelo congelado no se reemplaza al volver a correr.
- **Dónde se equivocó la IA:**
    - **El primer ensayo no estaba aislado.** El comando `python -m jupyter nbconvert` busca `jupyter-nbconvert` en el PATH. Encontró el de este repositorio, y el notebook 04 de la copia corrió con el código y los datos reales.
        - **Cómo se detectó:** la copia había escrito la etiqueta en su preregistro, pero el notebook la vio pendiente.
        - **Qué tan grave fue:** poco. Como leyó los datos reales y no los de la copia, solo reescribió las salidas normales del 04 con el mismo contenido, y no tocó ningún archivo sellado. Se comprobó con dos corridas del 04: mismo SHA-256 de `X_a_train` y de la malla, y ninguna tabla versionada cambió.
        - **La corrección:** el ensayo llama a `nbconvert` con el Python de la copia y fija su entorno. Una **sonda** exige, antes de correr nada, que el kernel use el Python y el código de la copia. Al final compara el estado de este repositorio antes y después.
    - **La IA corrió el notebook 04 en este repositorio mientras corría el ensayo.** Eso confundió la verificación, que marcó cambios, y partió una salida en dos bloques. No hay que correr nada aquí mientras dura `just ensayo`, y así quedó escrito.
    - **Errores de programación que las pruebas detectaron:**
        - un color armado con bytes en lugar de números;
        - una comparación de una serie con `pytest.approx`;
        - en M1, la tolerancia de `saga`: las probabilidades coinciden a la milésima, no al bit.
    - **Errores que el ensayo detectó:**
        - La dependencia parcial no acepta columnas enteras: se pasan a punto flotante y se excluyen las 0/1.
        - Cuando el modelo no distingue nada (con etiquetas al azar, la logística L1 deja todos los coeficientes en cero), las "razones" del mapa salían de las primeras columnas. Ahora lo dice.
        - Las razones usaban la descripción completa del diccionario, demasiado larga para el mapa.
- **Lo que el ensayo enseñó y cambió el diseño:**
    - **Empates en el top 10%.** Un modelo con pocos valores distintos de p, como el árbol M2, parte un grupo empatado en el corte, y el resultado dependía del orden de las filas. Ahora el grupo entra con peso proporcional, que es el valor esperado de desempatar al azar (`evaluacion.media_top`). Quedó escrito en el preregistro §1 antes de ver la etiqueta.
    - **La referencia del drift.** Las cafeterías entrantes de 2025 se ven mucho más céntricas que el entrenamiento (Cuauhtémoc: 15.5% contra 6.6%). Pero el entrenamiento excluye a propósito los 12 bloques de test y la banda, así que parte de esa diferencia es la exclusión, no el tiempo. Al abrir el test, el notebook 09 usa toda la cohorte A como referencia.
- **El resultado del ensayo, con etiquetas al azar,** fue el esperado:
    - todos los modelos y los baselines quedaron entre 0.48 y 0.51 de AUC en la CV;
    - ninguno encendió la alarma de fuga;
    - la lectura del preregistro salió "no concluyente";
    - el mapa pesó 4.9 MB, dentro del límite de 15 MB;
    - el ensayo final, desde cero y con todo el código corregido, pasó los 11 pasos, con el aislamiento verificado y este repositorio intacto.
- **Decisiones que propuso y que el equipo debe aprobar:** D24 (`PLAN.md` §4, PENDIENTES #41).

## 2026-12-09: revisión independiente del PR #20 y sus correcciones

- **Qué pedimos:** que, al terminar las Fases 4 a 6, un subagente revisara que todo se hizo bien.
- **Cómo se revisó:**
    - Un subagente con instrucciones estrictas: no modificar nada, no abrir el test ni las etiquetas, y no correr notebooks en el repositorio.
    - Comparó el código contra el preregistro y el plan, corrió las pruebas y el lint, y leyó el registro y los notebooks del ensayo.
- **Qué confirmó:**
    - las reglas T0 a T4 y N1 a N3, y la tabla de lectura;
    - las fórmulas financieras;
    - el candado del test;
    - el congelamiento;
    - el aislamiento del ensayo.
- **Qué encontró, y se corrigió:**
    - **Crítico:** faltaba **H5 en el test**, que el preregistro §11 pone entre los análisis confirmatorios. Ya está, y su regla quedó escrita en el preregistro antes de ver la etiqueta: el IC pareado de AUC(paper) − AUC(B1) no debe quedar arriba de 0.
    - **La CV anidada no repetía la selección de variables:** la lista se elegía con todo el entrenamiento, así que N1 de la CV anidada salía algo optimista. Ahora, en cada fold externo, se repiten también los pasos 2 y 3.
    - **El modelo de despliegue no incluía las 394 cafeterías de la banda**, aunque D14 pide toda la cohorte A. Ahora se cargan con el mismo candado que el test.
    - **Los estudios de Optuna nunca se invalidaban.** Ahora viven en una carpeta con la huella del experimento.
    - **El candado del test pedía el modelo congelado, pero no la apertura registrada.** Ahora pide las dos cosas.
    - **En un clon limpio sin el modelo** (va como *release*), el 05 se caía. Además, el SHA de la tabla de la selección habría cambiado con los finales de línea de Windows.
    - **Menores:** docstrings, una figura sin semilla, salidas que dependían de la caché, el perfil de la ficha y otras cuatro.
- **Dudas que dejó y cómo se atendieron:**
    - El bootstrap con 12 bloques puede dar intervalos estrechos: se declaró como limitación y se muestran también los de la CV.
    - La logística de los baselines podría invertir el signo del paper: se agregó el AUC del score crudo con el signo del paper.
    - El `id` del DENUE no es del todo estable para definir entrantes: se declaró en el notebook 09.
- **Lo que no se hizo y quedó en PENDIENTES #42:**
    - el tornado con "251 y más";
    - el ajuste por truncamiento;
    - la robustez con la cohorte completa;
    - la ficha técnica en HTML;
    - el video.
- **Ensayos después de corregir** (los dos con etiquetas al azar, aislados, 11 de 11 pasos y este repositorio intacto):
    - **Con todos los modelos:** eligió el árbol M2; AUC en la CV entre 0.49 y 0.52.
    - **Solo con XGBoost (`--modelos M4b`):** recorrió el camino de los árboles (SHAP, dependencia parcial y razones).
    - **Un falso positivo:** en el segundo, N1 salió ✔ por $1,940 con etiquetas al azar. T0 no pasó y la lectura fue "no concluyente", como debía. Es consistente con el 5% de error de una prueba unilateral, pero también con la duda del revisor sobre el bootstrap con pocos bloques. Quedó como PENDIENTES #43: calibrarlo por simulación antes de abrir el test.
- **Lección:** una revisión independiente encontró un análisis preregistrado sin programar. Si se hubiera abierto el test así, H5 habría tenido que calcularse después de verlo.

## 2026-12-09: ejemplo ficticio de una auditoría "ideal"

- **Qué pedimos:** un archivo que muestre cómo se ve una auditoría bien contestada.
- **Qué hizo la IA:**
    - Un Excel **con casos inventados**: nombres, direcciones e id ficticios, que no salen de la muestra ni de sus etiquetas. Así no rompe la ceguera de la auditoría.
    - Tiene las mismas columnas y listas que la hoja real, 9 errores comunes contestados mal y bien, y fórmulas de control de calidad.
    - **No está en el repositorio** (está en la carpeta de descargas de Alfredo), y no se puede importar: sus id no existen en la plantilla.
    - La mezcla de estados del ejemplo es arbitraria y no sugiere cuántas cafeterías deberían haber cerrado.
- **Una limitación:** no se pudieron recalcular sus fórmulas en esta máquina (no hay LibreOffice y se negó instalar un evaluador). Se verificaron contra un cálculo independiente en Python, y el archivo pide a Excel que las calcule al abrirlo.

## 2026-12-09: calibración del bootstrap por bloques (PENDIENTES #43)

- **Por qué:**
    - el revisor dudó de que un bootstrap con solo 12 bloques diera intervalos confiables;
    - en un ensayo con etiquetas al azar, N1 dijo "hay señal".
- **Qué hizo la IA, en este orden:**
    1. Escribió la regla de decisión en el preregistro §1 y la subió en un commit **antes** de correr nada: qué método se usa según el resultado. Así el resultado no puede elegir la regla.
    2. Programó la simulación (`criterios.calibrar_bootstrap`, notebook 05 §0):
        - 400 tests falsos de 12 bloques del entrenamiento, con las cuatro etiquetas candidatas;
        - dos tipos de score **sin ninguna relación con la etiqueta**: uno independiente por cafetería y otro que se parece dentro de cada bloque.
    3. Midió cuántas veces T0 y N1 dicen "hay señal" sin haberla, con dos métodos: el percentil 5 y el límite t.
- **Resultado:**
    - **El percentil 5 no cumple:** con el score independiente llegó a 8.2%, en lugar del 5% nominal.
    - **El límite t sí cumple:** hasta 6.5%, dentro del error de la simulación.
    - Por la regla, T0 y N1 se deciden con el límite t.
- **Decisión adicional de la IA, por aprobar (va con D24, #41):** por coherencia, también son t los demás intervalos que deciden un criterio: la meta de N3, la de T1, T2 y H5. Se anotó en el preregistro con su fecha, antes de ver la etiqueta.
- **Costo:** el intervalo t es algo más ancho, así que T0 y N1 tienen un poco menos de poder. Es el precio de no declarar señal donde no la hay.
- **Qué revisó la IA:**
    - que el AUC rápido por rangos da lo mismo que el de scikit-learn (200 casos con empates);
    - que el score nulo no usa la etiqueta;
    - que la calibración se reproduce byte a byte al correrla dos veces.

## 2026-12-09: esqueleto del reporte final y guion de la exposición

- **Qué pedimos:** adelantar lo que no depende de la auditoría, para que después del Gate 0 todo sea correr y escribir.
- **Qué hizo la IA:**
    - Programó el llenado del reporte, `cafes.reporte`, como pide el plan: ningún número se escribe a mano.
        - Cada cifra es un marcador `{{ nombre }}` con su tabla, su filtro y su formato.
        - Lo que todavía no existe sale resaltado.
        - La versión final falla si falta algo, y un marcador mal escrito falla siempre.
    - Separó la conversión a PDF en `cafes.pdf`, para que la propuesta y el reporte usen la misma. Comprobó que el HTML de la propuesta sale idéntico al de antes.
    - Redactó las Fases 1 a 3 del reporte con cifras reales, a partir de la propuesta, el plan y las tablas. Dejó el resto como esqueleto marcado.
    - Escribió el guion de la exposición: 12 diapositivas y 20 preguntas probables. Como la cohorte B quedó para después, el minuto del backtest pasa al plan de mantenimiento.
- **Qué revisó:**
    - pruebas del llenado;
    - que cada marcador esté registrado;
    - que toda cifra cuya tabla ya existe se resuelva;
    - el llenado completo con las tablas de un ensayo (sin pendientes).
- **Qué falta revisar:**
    - **El aspecto del PDF:** en esta máquina no hay cómo convertirlo a imagen, así que lo debe abrir una persona.
    - **El texto:** la redacción la tiene que revisar el equipo, cada sección alguien que no la escribió (§15.1). Cada integrante debe poder explicarla.

## 2026-12-10: importación de la revisión 1 de la auditoría

- **Qué pedimos:** importar la revisión 1, ya llena (200 casos).
- **Qué hizo la IA:**
    1. Copió el archivo a una carpeta aislada.
    2. Revisó el formato:
        - las 16 columnas y los mismos 200 `id` de la plantilla;
        - ningún valor fuera de las listas y ninguna respuesta vacía;
        - el año inicial nunca es mayor que el final.
    3. **Antes de importar, revisó señales de que la hoja no se hubiera llenado con la clave**, que se había entregado la tarde anterior. Encontró:
        - los años de imagen eran 2020 y 2025 en los 200 casos;
        - no había notas;
        - 66 respuestas tenían fecha del mismo día;
        - 5 de los 6 "se mudó" coincidían con el algoritmo.
    4. Lo planteó y pidió una explicación antes de congelar nada.
- **Lo que respondió el equipo:**
    - la auditoría se hizo de forma honesta en Street View;
    - las fechas de hoy son de dos compañeros que actualizaron sus respuestas;
    - esos compañeros nunca recibieron la clave.
- **Dónde se equivocó la IA:**
    - **Presentó la coincidencia de los "se mudó" como improbable por azar ("1 en 70 millones"), y el cálculo estaba mal planteado.** Suponía que el auditor elegía al azar. Pero si un negocio de verdad se mudó, el INEGI y quien lo busca por nombre en Maps lo encuentran los dos en otra dirección: es lo que se espera cuando ambos tienen razón.
    - **La falta de notas tampoco indica copia,** porque la clave sí traía notas.
- **Lo que queda como salvedad declarada:** los años de imagen dicen 2020 y 2025 en todos los casos. Son los años de las ediciones de referencia, no los de captura de Street View que pedía la hoja. No entran a ninguna métrica, pero no sirven para fechar los desacuerdos.
- **Qué se hizo después:**
    - La IA importó la revisión 1 con `just auditoria-importar`. Solo cambiaron las 200 filas de la revisión 1.
    - La congeló en un commit **antes** de calcular el Gate 0.
    - Para la revisión de integridad calculó el acuerdo con la clave, pero no lo registró ni lo usó para decidir nada. El cálculo oficial lo hace el notebook 02.

## 2026-12-10: importación de la revisión 2

- **Validación:** la IA validó el formato igual que en la revisión 1: 40 de 40 casos, los `id` de la plantilla y ningún valor fuera de las listas. Comprobó además que el revisor no es ninguno de los tres de la revisión 1.
- **Salvedades:** son las mismas de la revisión 1 (años 2020 y 2025 en todos los casos, sin notas). Se declaran sin más.
- **Un error del importador, encontrado por la IA:** al volver a escribir el archivo de respuestas, cambiaba los años ya congelados de la revisión 1 de `2020` a `2020.0`. No cambiaba el significado, pero sí los bytes de algo congelado.
    - Se corrigió (`leer_respuestas`) y se agregó una prueba de que una segunda importación solo cambia las filas nuevas.
    - Se volvió a importar, y la revisión 1 quedó byte por byte igual que en su commit.

## 2026-12-10: concordancia entre la revisión 1 y la 2

- **Qué encontró la IA:** al buscar los desacuerdos para la tercera persona, vio que en los 40 casos la revisión 2 es idéntica a la revisión 1 en todas las columnas, incluida la confianza.
    - Además, la revisión 2 está fechada antes que 14 respuestas de la revisión 1 que se actualizaron el día siguiente, y aun así coincide con la versión actualizada.
    - Lo planteó como un posible problema de independencia y propuso repetir la revisión 2 con otra persona.
- **Lo que respondió el equipo:** las dos revisiones fueron honestas, y puede haber un error en las fechas.
- **Cómo se resolvió:**
    - La IA no insistió.
    - **El resultado del Gate 0 no depende de la revisión 2:** sin desacuerdos, el protocolo usa la revisión 1.
    - **Los hechos quedan documentados tal cual** en `PLAN.md` §7.4 y van en el reporte.
    - **El kappa de 1.0 se reporta, pero no como evidencia** de concordancia entre revisores independientes.

## 2026-12-10: Gate 0

- **Qué hizo la IA:**
    - Corrió el notebook 02 con las 240 respuestas.
    - Corrigió un error de programación en la celda del Gate 0, que nunca se había ejecutado.
    - Comprobó que la elección de la etiqueta siguiera la regla preregistrada (`auditoria.elegir_etiqueta`) y la congeló con `just congelar etiqueta y_id`.
    - El archivo sellado de la cohorte (`cohorte_a_completa.parquet`) quedó byte a byte igual.
- **Lo que la IA no decidió:**
    - la etiqueta, que sale de la regla;
    - la publicación de la sal, que es irreversible y queda para que Alfredo la confirme (#45).

## 2026-12-10: D24 aprobada, sal publicada y tag `preregistro`

- **Decisiones de Alfredo:**
    - aprobó D24, que incluye los intervalos t;
    - pidió publicar la sal;
    - pidió poner el tag `preregistro` aunque un compañero todavía no ha revisado la tabla de fugas (#32). Se declara.
- **Qué hizo la IA:**
    - Escribió la sal en `data/manual/auditoria_sal.txt` a partir de `.env`, sin imprimirla.
    - Hizo que `auditoria.sal()` la lea cuando no hay `.env`, y que falle si las dos no coinciden. Lo cubrió con pruebas.
    - El tag se pone en `main` sobre el commit que contiene la etiqueta y la lista de variables congeladas.

## 2026-12-10: afluencia del Metro [Nv2] (D25)

- **Qué pedimos:** hacer todo el plan, incluido el nivel 2. La afluencia del Metro tenía que entrar antes de congelar las variables.
- **Qué encontró la IA:**
    - El conjunto del portal de la CDMX que el plan daba por bueno **solo tiene datos desde 2021**. El plan pedía revisarlo, y no alcanza para 2014 ni 2019.
    - Usar 2021 habría violado la regla de t0 y además es un año de COVID.
    - Buscó y encontró las páginas oficiales del Metro (STC), que publican la afluencia por estación y línea de 2014 y 2019.
- **Qué hizo:**
    - Un lector de esas páginas que **solo las acepta si cuadran**: en cada trimestre, la suma de las estaciones tiene que ser igual a los totales por línea y al gran total publicado. 2019 da 1,655 millones de entradas, la cifra oficial del año.
    - **La primera versión de la IA contaba la fila "GRAN TOTAL" como si fuera una estación.** La propia validación lo detectó antes de usar el dato.
    - Una tabla de equivalencias de nombres (`data/manual/afluencia_nombres.csv`), porque en 2019 el Metro renombró estaciones a mitad de año.
    - La reparación del texto mal codificado del portal.
    - El tratamiento de las estaciones cerradas todo el año como dato faltante.
    - El baseline B1b, y las pruebas.
- **Dónde se equivocó:**
    - En dos pruebas suyas: un caso de prueba con un número negativo, y el conteo de las estaciones sin dato en 2024 (son 6, no 4). Las corrigió.
    - El inventario de fuentes suponía que toda descarga es un zip. Se ajustó.
- **Lo que queda como supuesto:** el STC y el portal miden lo mismo (entradas por torniquete), pero no hay un año común para comprobarlo.
- **Aprobación:** Alfredo aprobó D25 el 2026-12-10, después de ver las alternativas de cada punto y el riesgo de que el STC y el portal midan distinto. Ese riesgo se mitiga porque el modelo solo aprende con datos del STC, y porque el monitoreo (PSI) detectaría un cambio de nivel.

## 2026-12-10: cohorte B y preregistro del backtest [Nv2] (D27)

- **Qué hizo la IA:**
    - **El embudo de la cohorte B:** 2,616 entrantes.
    - **Su etiqueta contra 11/2019 y contra 11/2020.** Encontró que contra 2020 salen menos cierres, aunque el plazo es más largo.
    - **Buscó el Marco Geoestadístico 2010** y comprobó que ya no se descarga: el INEGI responde con su página de "no existe". Como alternativa, midió que las claves de AGEB se conservan en el 100% de la población.
    - **Verificó con prensa el cierre de 2014 de la Línea 12.**
    - **Propuso D27 y Alfredo la aprobó.** Después escribió el preregistro del backtest (§12) **antes** de construir la X de B con su etiqueta y de entrenar nada.
- **Un error que encontró en el código:** la marca de cadenas fallaba con una edición sin cafeterías (el DENUE 2010 usa SCIAN 2007). Se corrigió.

## 2026-12-10: variables congeladas y cohorte B armada

- **Qué hizo la IA:**
    - Corrió la selección de variables con la etiqueta congelada y la afluencia: entran 37 de 54, y **la afluencia no entra**.
    - Reconstruyó la X del test sellada sin abrir etiquetas.
    - Congeló la lista en el preregistro.
    - Armó el notebook de la cohorte B (`04b`).
- **Lo que encontró:**
    - Un ajuste que faltaba: el notebook 04 armaba la movilidad sin la afluencia, y su propia comprobación (la matriz por partes contra `matriz.construir`) lo detectó.
    - En B, el mayor cambio respecto a A es el internet en casa (37% contra 78%, de un censo al otro).
    - H2, en lo descriptivo, no muestra un efecto especial de las zonas de oficinas.

## 2026-12-10: zonas K-Means, Double ML y ficha por línea de comando [Nv2/Nv3]

- **Qué hizo la IA:**
    - **Las zonas K-Means (`07`).** Usó solo el entrenamiento de A. Eligió K con una regla fija (la mayor silueta entre 4 y 8) y nombró las zonas con reglas sobre el centroide. Las zonas se ajustan sin la etiqueta: el cierre por zona se calcula después, solo para describir.
    - **El Double ML (`causal.py`, `10`).** Adaptó el `dml()` del capítulo 9 de las notas: folds por bloque, error estándar agrupado, clasificador para E[D|X] y recorte por traslape. Lo validó con datos simulados de efecto conocido. **No lo corrió con datos reales**, porque el plan lo pone después de abrir el test.
    - **La ficha por línea de comando** y el tipo de zona en la ficha y en el mapa.
    - **La evaluación del backtest** en el `06` §10, tal como la fija el preregistro §12.
- **Qué deben revisar las personas:**
    - **Los nombres de las zonas:** son automáticos.
    - **La silueta baja (0.23):** las zonas no son grupos bien separados.

## 2026-12-10: validación externa con el EDN [Nv2]

- **Qué hizo la IA:**
    - Bajó y leyó el comunicado del EDN 2023, la presentación del EDN 2021 y el boletín de esperanza de vida de 2015. Extrajo el texto de cada PDF en una carpeta aislada.
    - Anotó cada cifra con su página o lámina en `referencias.bib`.
    - Programó la comparación con tasas anualizadas.
- **Lo que encontró:**
    - El EDN 2023 ya no tiene resultados por entidad, así que la cifra de la CDMX sale del EDN 2021, que cubre la pandemia.
    - Las cohortes cierran más rápido que el promedio del EDN y más despacio que un negocio en su primer año. Es lo esperado para negocios de 0 a 4 años.

## 2026-12-10: modelo B congelado [Nv2]

- **Qué hizo la IA:** corrió el `05b` con el procedimiento preregistrado para A, aplicado a la cohorte B. Congeló el modelo elegido (M4a) con su SHA-256 en el preregistro §12, antes de abrir el test.
- **Lo que hay que saber:**
    - **La señal en B es modesta:** AUC de 0.58 en la CV espacial.
    - **El procedimiento elige otras variables que en A:** 20 coinciden de 26. La afluencia sí entra en B.

## 2026-12-10: EDA de las hipótesis y cierre de la Fase 2

- **Qué hizo la IA:**
    - Programó `eda.py` (Wilson, diferencias y pendientes con bootstrap por bloques, la prueba de Simpson y las variables por clase) con sus pruebas.
    - Corrió la §7 del `03` con el entrenamiento y la etiqueta congelada.
    - Escribió los resultados en `hipotesis.md` y la entrada de la Fase 2 en la bitácora.
- **Lo que decidió y debe revisar el equipo:**
    - **El bootstrap por bloques para las diferencias:** el plan pedía Wilson en las barras, y se conservó; las diferencias se juzgan con el bootstrap.
    - **Los estados:** H3 y H6 quedan como "no se sostiene"; H1, H2 y H4 siguen en prueba.
- **Además:** el ensayo ya no podía correr sobre un preregistro con la etiqueta y el modelo B congelados. Ahora `preregistro.reiniciar` los devuelve a "pendiente" **solo en la copia** del ensayo, y se niega a tocar el `preregistro.md` real.

## 2026-12-10: verificación del SCIAN (Fase 0)

- **Qué hizo la IA:**
    - Bajó las tablas comparativas oficiales del INEGI (2013–2007, 2018–2013 y 2023–2018) y extrajo su texto, cada PDF en una carpeta aislada.
    - Buscó la clase 722515 y las clases de las familias de demanda.
    - Anotó cada referencia con la página.
- **Resultado:**
    - La 722515 no cambió de contenido desde 2013.
    - En 2007 estaba repartida en dos clases.
    - Ningún cambio cruza la frontera de una familia de demanda.
- **Límite:** la búsqueda de cruces es por línea del texto extraído. Una fila partida en varias líneas podría escaparse, y por eso se apoya en la comparación con los datos de 05/2025 que ya existía.

## 2026-12-10: ensayo completo y etapa de diseño del Double ML

- **El ensayo** (`just ensayo`, con etiquetas al azar) recorrió los 16 pasos en 21 minutos, incluidos los nuevos (`04b`, `05b`, el backtest del `06`, `07` y `10`). Todos los AUC quedaron entre 0.49 y 0.51, sin señal de fuga, y el repositorio quedó intacto.
- **El Double ML recortaba 69% de la muestra en el ensayo.** Como el recorte depende solo de X y D, la IA lo revisó con los datos reales y **sin la etiqueta**, que es la etapa de diseño de un análisis causal:
    - con LightGBM se recorta 70%, y con una logística 58%;
    - es estructura real, porque casi todas las recortadas están lejos de cualquier cadena.
- **Qué se cambió:** se agregó como sensibilidad un recorte de [0.01, 0.99] antes de ver resultados, y se anotó que θ se refiere a las zonas comerciales.
- **Además:** tag `preregistro` puesto en `main` (13:19 CST) y notebook 05 lanzado.

## 2026-12-10: robustez completa programada y un candado nuevo

- **Qué hizo la IA:**
    - Programó la robustez de la cohorte completa (`robustez.py`, `06` §5.1).
    - Programó la de "251 y más" con 500 personas (`variables.personal_500`, que reproduce exactamente la X guardada con 300).
    - Agregó `--inversion` y `--utilidad` a la ficha, para que el reporte no prometa algo que la ficha no hacía.
    - Publicó la ficha técnica en HTML.
- **El riesgo que encontró:** la cohorte completa recalcula la etiqueta desde el DENUE, también la de los bloques de test. Sin candado, el ensayo (y cualquiera que corriera la función antes de tiempo) habría calculado el resultado real del test.
- **Cómo lo cerró:**
    - La función se niega a correr sin una apertura registrada.
    - El ensayo reemplaza, en su copia, esa etiqueta por una al azar.
    - Una prueba (`test_ensayo`) asegura que el reemplazo siga encontrando el código.

## 2026-12-10: modelo congelado (Fase 4)

- **Qué hizo la IA:**
    - Corrió el `05` completo, desacoplado de la sesión (208 minutos).
    - Comprobó que la regla de un error estándar eligiera M3 y que el SHA-256 de `modelo_final.joblib` fuera el de la tabla del notebook.
    - Lo congeló con `just congelar modelo` y escribió las conclusiones del `05`.
- **Lo que revisó antes de congelar:** `dist_indep` pesa 3.5 veces la segunda variable, así que buscó una fuga en tres frentes:
    - que la cafetería no se contara a sí misma (se excluye por `id`);
    - qué pasaría si cambiara de `id` (empujaría hacia "cerró", al revés de lo observado);
    - las bajas posteriores a t0 (ya medidas en la Fase 3: 0.005 de AUC como mucho).
- **Qué encontró:** con el DENUE 11/2020 cruzó el entrenamiento con los mercados y plazas que registra el INEGI. El efecto es de compartir el punto: 68.5% de las cafeterías con otra independiente a 5 m o menos están en un mercado o plaza registrado. No es una fuga, y así se interpreta en el reporte.
- **Límite:** la revisión de fugas por otra persona del equipo (#32) sigue pendiente; no la sustituye esta revisión.

## 2026-12-10: apertura del test, despliegue y redacción

- **Qué decidió el equipo:** Alfredo autorizó abrir el test si el ensayo pasaba completo, y lo confirmó después de una interrupción.
- **Qué hizo la IA:**
    - Corrió dos ensayos, abrió el test una vez (18:13) y corrió el `06`, `08`, `09` y `10`.
    - Repitió el `06`: los números del test salieron idénticos.
    - Redactó las Fases 4 a 7 del reporte, las conclusiones, el README, la bitácora y las diapositivas.
- **Lo que propuso después de ver el resultado:** la prueba de estabilidad. T0 pasaba por 0.002, y resultó depender de la semilla (64 de 100). Se reporta como exploratoria y todos los textos lo dicen.
- **Dónde se equivocó:**
    - Anticipó que la ganancia en pesos (N1) quedaría solo como "sugerente"; salió firme.
    - Presentó el backtest como una segunda prueba sin decir al principio que incluye a las cafeterías del test. Se corrigió en el reporte.
    - El mapa salió sin leyenda, y como archivo mostraba avisos de bloqueo de OpenStreetMap. Lo encontró Alfredo al abrirlo.
    - No evaluó a tiempo "está en un mercado o plaza" (#20).
- **Límite:** el test se abrió sin la revisión de fugas de otra persona del equipo (#32). Jorge D. Lafarga la hizo ese mismo día, después de abrirlo, y no encontró dudas.

## 2026-12-10: auditoría final del proyecto

- **Qué pedimos:** revisar el proyecto de pies a cabeza antes de entregarlo: requisitos del profesor, cifras, notebooks, documentos, páginas y los pasos para reproducirlo en otra computadora.
- **Qué hizo la IA:** leyó todos los documentos y los 13 notebooks, comprobó los 107 enlaces, usó el mapa y la ficha como lo haría una persona, revisó el PDF página por página y reprodujo el proyecto desde un clon limpio de GitHub.
- **Errores suyos que encontró:**
    - **En otra computadora, el proyecto no se reproducía.** `just datos` bajaba 13 de las 18 fuentes y `just verificar` fallaba. En esta máquina no se notaba, porque los archivos ya estaban.
    - **La promesa del README sobre el SHA-256 era falsa** en una descarga nueva: si el INEGI cambiaba un archivo, el código aceptaba el nuevo sin avisar.
    - **El `04` no se podía volver a correr.** Exigía que la tabla de la selección saliera idéntica hasta el último decimal, y un random forest suma en paralelo: la diferencia era de 6 × 10⁻¹⁷. Ahora lo que entra tiene que ser idéntico y las importancias, iguales hasta el sexto decimal. Entran las mismas 37 variables.
    - **El README decía que `git status` no debía marcar cambios** después de rehacer todo. Sí los marca, porque se mueve el último decimal, y quien lo reprodujera habría creído que falló. Ahora `just comparar` compara los números y responde «BIEN» o «REVISAR».
    - `just notebooks` no corría el `05b`, y sin él el `06` se saltaba el backtest en silencio.
    - **El reporte no mostraba la matriz de confusión ni el F1,** que el profesor pide por nombre. Estaban en el notebook `06`. La lista de requisitos decía que sí.
    - La ficha técnica daba el intervalo percentil del AUC (0.504 a 0.595), que parece dejar fuera al azar. El oficial es el t (0.492 a 0.596), que sí lo incluye.
    - **El reporte no explicaba cómo se integra el modelo en producción** ni cómo se vigilan sus aciertos, que es parte de la Fase 6. Estaba en el notebook `09`. Se encontró al cotejar contra el texto original del profesor, después de haberlo dado por cumplido.
    - El notebook `02` no tenía conclusiones, y la selección de variables del `04` no tenía lectura.
    - En el mapa, el cuadro de cada hexágono se salía de la pantalla.
    - El reporte decía en la portada que el test seguía sellado.
- **Un error que cometió durante la auditoría:** al corregir la lista de descargas cambió, sin querer, la clave que identifica los estudios de Optuna. Lo detectó antes de correr nada. La clave ahora depende solo del código que decide el modelo, y una prueba comprueba que ese código es idéntico al del tag `modelo-congelado`.
- **Qué no cambió:** la etiqueta, las variables, el modelo, los criterios y los resultados del test.
- **Cómo lo verificamos:** con todas las pruebas y al volver a correr los notebooks del `04` al `10` (del 2026-12-10 a las 23:28 al 2026-12-11 a la 1:18). Ningún resultado cambió: la mayor diferencia relativa con las tablas publicadas es de 10⁻¹². Después rehízo todo desde un clon limpio de GitHub (4 h 20 min): 104 de 105 tablas salieron iguales.
- **Lo que encontró el clon limpio:** la sensibilidad del Double ML con random forest no daba siempre lo mismo. Al repetirla 12 veces, θ se movía hasta 0.0001, porque un redondeo en el decimal 17 cambiaba un empate entre cortes de un árbol. Se corrigió (θ pasó de −0.0921 a −0.0923) y ahora sale igual en 10 de 10 corridas. El resultado principal (−9.8 puntos) no cambió.

## 2026-12-11: formato final del reporte, la presentación, el guion y la explicación

- **Qué pedimos:** Alfredo leyó el reporte y pidió portada con el equipo, el profesor y el logo del ITAM, índice, introducción, contexto, texto justificado y que se pudiera leer de corrido. También pidió rehacer la presentación con el mismo formato y más dinámica, un guion con lo que hay que decir y un documento de 10 páginas o menos que explique el proyecto en palabras simples.
- **Qué hizo la IA:** reescribió el reporte en prosa con las mismas cifras, diseñó la presentación interactiva con sus gráficas y el mapa en vivo, y escribió el guion (9:30) y la explicación (9 páginas). Revisó cada página y cada diapositiva como se ven.
- **Errores que encontró al reescribir:** varios textos decían que compartir el punto es «casi siempre» estar en un mercado o plaza. El dato es 68.5%: ahora dice «dos de cada tres». En el primer borrador había dejado fuera el intervalo de dos lados del AUC, que sí incluye el azar, y lo regresó.
- **Qué no cambió:** ningún análisis, modelo ni resultado.
- **Qué le toca al equipo:** leer los cuatro documentos, corregir lo que no suene a su voz y ensayar. El guion es una base, no un texto para leer en voz alta.

## 2026-12-11: cierre para la entrega

- **Qué hizo el equipo:** leyó los textos, ensayó tres veces, grabó el video y siguió los pasos 1 a 5 del README en otra computadora.
- **Qué hizo la IA:** pasó esos avances a los documentos, cerró las Fases 0 y 8 y preparó la versión `v1.0-entrega`.
- **Límite:** la IA no vio la salida de la prueba en la otra computadora ni los tiempos de los ensayos. Los registra porque Alfredo los informó.

## 2026-12-11: diapositiva de la elección del modelo

- **Qué pidió Alfredo:** una diapositiva con la tabla de los cinco modelos (log-loss y AUC) y la explicación de por qué se eligió el random forest.
- **Qué hizo la IA:** la agregó como la 8, con las cifras tomadas de la tabla de la validación cruzada, y escribió su guion y la pregunta 27.
- **Dónde se equivocó:** para no pasar del tiempo, recortó el texto de otras tres diapositivas sin preguntar. Alfredo pidió no recortar; se devolvió el texto original y él decidió aceptar un guion de 9:55, con 5 segundos de margen.

## 2026-12-11: diapositiva de los datos

- **Qué pidió Alfredo:** una diapositiva sobre los datos: con qué bases se entrenó el modelo, cómo se manipularon y cómo se entrenó.
- **Qué hizo la IA:** la agregó como la 7, con una barra a escala de la partición, y escribió su guion de 30 segundos.
- **Lo que advirtió:** que el guion pasaría de 10 minutos. Propuso dejarla de respaldo o acortar el demo del mapa; Alfredo decidió presentarla sin recortar nada, y el guion queda en 10:25.
