# ¿Dónde sobrevive una cafetería nueva en la CDMX?

Proyecto final de **Minería de Datos** (ITAM, otoño de 2026; Prof. Saúl Caballero Ramírez).

Construimos un modelo que estima la probabilidad de que una cafetería independiente nueva siga abierta cinco años después, según dónde se abre. Lo entrenamos con lo que de verdad les pasó a las cafeterías de la Ciudad de México entre dos Censos Económicos. Después lo traducimos a pesos: ¿conviene abrir aquí?

**[Ver el mapa](https://maip-fred.github.io/Proyecto_CafeteriasML/)** · [Reporte](reports/reporte.pdf) · [Diapositivas](reports/diapositivas.pdf)

## La pregunta

Un inversionista quiere abrir una cafetería pequeña (de hasta 10 personas) y busca local. **¿Dónde conviene abrir para seguir abierto en cinco años, y cuánto dinero vale elegir bien?**

Abrir cuesta unos $493 mil y una cafetería así gana unos $246 mil al año (pesos de 2024, Censos Económicos 2019). Con esos números solo conviene abrir si la probabilidad de sobrevivir cinco años es de al menos 53%. De las 3,345 cafeterías que seguimos, sobrevivió 45%. Abrir en un lugar al azar no conviene: lo que vale es elegir.

## Cómo funciona

1. **Seguimos cafeterías reales.** Tomamos las 3,345 independientes que entraron al directorio del INEGI entre 2016 y 2019 y buscamos cuáles seguían en 2025.
2. **Comprobamos el dato a mano.** Revisamos 200 en Street View sin saber qué decía el directorio. Acierta en más de 93 de cada 100 casos.
3. **Describimos cada lugar como era en 2019:** competencia, cadenas, oficinas, población, comercio, Metro y Metrobús. Quitamos los negocios que llegaron después de esa fecha.
4. **Escribimos las reglas antes de ver los resultados.** Qué cuenta como éxito, qué variables entran y cómo se elige el modelo está en [`preregistro.md`](preregistro.md).
5. **Probamos cinco modelos** y los comparamos con reglas simples. Siempre se entrena en unas zonas de la ciudad y se mide en otras.
6. **Lo traducimos a pesos.** Cada probabilidad se convierte en cuánto se espera ganar o perder.
7. **Lo evaluamos una sola vez** con 690 cafeterías que estuvieron selladas desde el principio.

El detalle de cada fase, sin jerga, está en [`bitacora/readme.md`](bitacora/readme.md).

## Resultados

Medidos con 690 cafeterías de zonas que el modelo nunca vio. El test se abrió una sola vez.

- **El modelo ordena mejor que el azar, con poca ventaja.** El AUC es 0.544 (0.5 es el azar). Pasó el criterio que fijamos de antemano, pero en el filo: al repetir el cálculo con otras semillas, pasa en 64 de cada 100.
- **Elegir bien vale dinero.** En el 10% de lugares mejor calificados sobrevive 65%, contra 48% en general. Son unos $163 mil más por cafetería que elegir al azar.
- **No garantiza ganar.** Aun en ese 10%, la ganancia podría ser negativa. Sirve para descartar lugares y hacer una lista corta.
- **La señal aguantó el COVID.** Otro modelo, entrenado solo con cafeterías de 2010 a 2014, ordenó a las de 2016 a 2019 con un AUC de 0.570.
- **Ninguna regla simple es confiable.** El método del artículo de referencia ordena como el azar. "Donde hay más gente de día" empata con el modelo en el test, pero quedó peor que el azar en la validación.
- **Compartir el punto con otra cafetería va con más supervivencia:** 55% contra 41%, casi siempre en mercados y plazas.
- **Una cadena cerca parece perjudicar:** unos 10 puntos menos de supervivencia en zonas comerciales, con un margen de error que casi llega a cero.

Dos criterios no se cumplieron: ganarles en AUC a todas las reglas simples, y que las probabilidades fueran exactas.

## Limitaciones

- **Es asociación, no causa.** El modelo dice dónde han sobrevivido más las cafeterías, no qué hace que sobrevivan.
- **El periodo incluye el COVID,** que no es un periodo típico.
- **La etiqueta mide el directorio del INEGI.** Cerca de 1 de cada 20 casos puede estar mal.
- **No vemos a las que abrieron y cerraron entre dos censos,** así que para un local recién abierto la probabilidad real de sobrevivir es algo menor.
- **La inversión y la ganancia son promedios,** no las de un local concreto.

No sustituye un estudio de mercado. La lista completa está en la sección 7 del reporte (`reports/reporte.pdf`).

## Uso de IA

Usamos Claude (Anthropic) para programar, revisar y redactar. El equipo revisó y aprobó las decisiones, e hizo la auditoría en Street View con una persona externa. Qué pedimos, qué propuso la IA, qué aceptamos y dónde se equivocó está en [`bitacora/uso_ia.md`](bitacora/uso_ia.md).

## Equipo

Alfredo S. Ibáñez Vargas, Jorge D. Lafarga Axotla y Valentina Covarrubias.

Las decisiones del proyecto se tomaron en equipo, con participación equitativa, y los tres hicieron la auditoría de las 200 cafeterías en Street View. La programación y la redacción se hicieron con apoyo de IA, como se explica arriba.

## Dónde está cada cosa

| Documento | Qué tiene |
|---|---|
| [`PLAN.md`](PLAN.md) | El plan fase por fase (CRISP-DM). Su [tablero de estado](PLAN.md#tablero-de-estado) dice qué fases ya terminaron |
| [`bitacora/readme.md`](bitacora/readme.md) | Qué hicimos en cada fase y por qué, en lenguaje sencillo |
| [`preregistro.md`](preregistro.md) | Las reglas escritas antes de ver los resultados: etiqueta, criterios de éxito, variables y modelo |
| [`reports/reporte.pdf`](reports/reporte.pdf) | El reporte completo |
| [`propuesta/`](propuesta/) | La propuesta v2 (Markdown y PDF) y el borrador v1 |
| [`PENDIENTES.md`](PENDIENTES.md) | Lo que falta hacer, quién lo tiene y qué bloquea |
| [`FUENTES.md`](FUENTES.md) | Reglas de citas, registro de cada cifra externa y la lista completa de referencias (APA 7) |

## Datos

Usamos datos públicos:

- **INEGI:**
    - Directorio Estadístico Nacional de Unidades Económicas (DENUE), varias ediciones;
    - Censos Económicos 2019 y 2024;
    - Censos de Población y Vivienda 2010 y 2020;
    - Marco Geoestadístico;
    - INPC.
- **Gobierno de la Ciudad de México:** estaciones del Metro y del Metrobús, y afluencia del Metro (Portal de Datos Abiertos, CC BY 4.0).

Los archivos no se suben al repositorio: se descargan con `just datos`. Cuándo se bajó cada uno y cómo se cita está en `data/README.md`.

*Fuente de los datos: INEGI y Gobierno de la Ciudad de México. Los cálculos, el modelo y sus conclusiones son elaboración propia del equipo y no son cifras oficiales del INEGI.*

## Cómo empezar

Se necesita [uv](https://docs.astral.sh/uv/) y [just](https://github.com/casey/just): `uv tool install rust-just`.

```bash
git clone https://github.com/maip-fred/Proyecto_CafeteriasML.git
cd Proyecto_CafeteriasML
just setup        # instala Python 3.13 y las dependencias fijadas en uv.lock
just datos        # baja los datos (unos 450 MB) y verifica sus SHA-256
just interim      # arma los parquet armonizados del DENUE
just test         # corre las pruebas
```

`just` sin argumentos muestra todas las recetas.

## Reproducir todo

Desde un clon limpio, un solo comando rehace todos los resultados:

```bash
just reproducir   # setup, datos, verificar, interim, test, notebooks y sellar, en ese orden
```

Mientras la etiqueta no esté congelada, tarda unos 15 minutos más la descarga. Con la etiqueta y el modelo congelados, el `05` agrega unas 3.5 horas la primera vez con 16 núcleos (sobre todo la CV anidada; después sale de la caché) y necesita `models/modelo_final.joblib`, que se baja de la *release* `modelo-congelado` de GitHub: si falta, el `05` lo reentrena y solo lo acepta si da el mismo SHA-256. Al terminar, `git status` no debe mostrar cambios en `reports/tablas/` ni en `data/manual/`: los resultados son los mismos que están en el repositorio. La excepción son algunas tablas del `06`, que pueden cambiar en el decimal 16 porque las sumas se hacen en paralelo.

**Por qué es reproducible:**

- **Datos.** Se bajan de su fuente oficial. Cada archivo se compara con el SHA-256 de `data/manifest.csv`: si el INEGI cambiara un archivo, `just verificar` falla en lugar de dar otros números.
- **Entorno.** Python 3.13 y todas las versiones están fijadas en `uv.lock`.
- **Azar.** Todo usa la semilla `config.SEMILLA` (2026).
- **Código.** La lógica vive en `src/cafes/`, documentada y con pruebas (`tests/`). Los notebooks solo la llaman y explican los resultados.
- **Lo que se hizo a mano** está en `data/manual/` y sí se sube, con su fuente y fecha (`data/README.md`): la revisión de cadenas, las fechas de apertura de las estaciones, las respuestas de la auditoría en Street View y la serie del INPC. El INPC se bajó de la API del INEGI con `just inpc`, que necesita una clave gratuita; para replicar no hace falta, porque el CSV ya está en el repositorio.

**Orden de los notebooks** (`just notebooks`). Van en el orden de sus dependencias, no en el de su número:

| Notebook | Necesita | Produce |
|---|---|---|
| `02_enlace_etiqueta` | `data/raw` y `data/interim` | La cohorte A, sus etiquetas, la muestra de auditoría y `reports/tablas/gate0_*.csv` |
| `01_negocio` | El CE 2019 y `gate0_embudo.csv` (solo el número de entrantes) | Los supuestos financieros y `reports/tablas/negocio_*.csv` |
| `00_datos` | `data/manifest.csv`, `data/raw`, `data/interim` y `data/manual` | La tabla de fuentes (`reports/tablas/fuentes.csv`) |
| `04_variables` | El DENUE 2015 y 11/2020, el Censo 2020, el Marco Geoestadístico, las estaciones de SEMOVI con `estaciones_sin_anio.csv` y el entrenamiento | Las 54 variables del entrenamiento (con la afluencia del Metro, D25) (`data/processed/X_a_train.parquet`, no se sube), su resumen, el diccionario de datos, la auditoría de fugas (`reports/tablas/auditoria_fugas.csv`), las variables casi repetidas que salen, los atípicos, el mapa de calor de correlaciones y la malla H3 del mapa (`data/processed/malla_r9.parquet`) |
| `04b_cohorte_b` [Nv2] | El DENUE 2015, 2010, 11/2019 y 11/2020, el Censo 2010, las estaciones al 2014-12-31 y la afluencia de 2014 | La cohorte B para el backtest (`data/processed/cohorte_b.parquet` y `X_b.parquet`, no se suben), `reports/tablas/b_*.csv` y la parte descriptiva de H2 |
| `03_eda_calidad` | `data/interim`, el entrenamiento (después de `just sellar`) y `gate0_*.csv` | La calidad de los datos (`reports/tablas/calidad_*.csv`) y, con la etiqueta congelada, el EDA |
| `05_modelado` | La etiqueta y la lista de variables congeladas en `preregistro.md`, con el tag `preregistro` | La selección del modelo (`reports/tablas/modelos_cv.csv`), la CV anidada, la importancia en CV y `models/modelo_final.joblib` (no se sube: va como *release*) |
| `06_evaluacion` | El modelo congelado (tag `modelo-congelado` y su SHA-256 en el preregistro) y la apertura registrada con `just evaluar-test` | Los criterios del preregistro en el test, la evaluación financiera, la robustez, la interpretación, la ética y el modelo de despliegue |
| `07_zonas` [Nv2] | El entrenamiento de A (`X_a_train`) con su etiqueta congelada y la malla | K-Means de zonas con nombre (K por silueta, codo y Davies-Bouldin), el cierre por zona con IC, las zonas de la malla (`malla_zonas.parquet`) para los popups y la ficha, y H6 exploratoria: `reports/tablas/zonas_*.csv` y `h6_zonas.csv` |
| `08_despliegue` | El modelo de despliegue y la malla | El mapa (`docs/index.html`), la ficha por ubicación y `model_card.md` |
| `09_monitoreo` | El entrenamiento y el DENUE 05/2025 | El drift (`reports/tablas/psi_entrenamiento.csv`; al abrir el test, `psi_cohorte_a.csv`) y la calidad del dato entre ediciones. Ya tiene valores reales |
| `10_dml_cadenas` [Nv3] | Toda la cohorte A (del `06` §9), después de abrir el test | El efecto de una cadena a 250 m o menos sobre la supervivencia con Double ML (el `dml()` del capítulo 9, con folds y error estándar por bloque), placebo y sensibilidad: `reports/tablas/dml_*.csv` |

**Mientras la etiqueta no esté congelada**, `05`, `06` y `08` solo dicen que están pendientes (y `04` §14 también). El orden para correrlos de verdad está en `PENDIENTES.md` #37: `just congelar etiqueta`, `just congelar variables`, `just congelar modelo` y `just evaluar-test`, que abre el test **una sola vez** y lo anota en `reports/tablas/registro_test.csv`. `just ensayo` corre todo ese flujo con **etiquetas al azar** en una copia aislada del repositorio, para comprobar que funciona sin tocar el test ni este repositorio.

Entre `00_datos` y `03_eda_calidad`, `just notebooks` corre `just sellar`, que parte la cohorte en entrenamiento y test sellado (`PLAN.md` §9.1). Usa los bloques de `data/manual/bloques.csv`, así que en cualquier máquina da el mismo test. El test solo se abre con `particion.cargar_test()`, cuando el modelo esté congelado. Después de `04_variables`, `just sellar-variables` escribe la X del test con la misma función que la del entrenamiento, sin mostrarla (`PLAN.md` §10.5).

**El reporte final** se escribe en `reports/reporte.md` y el guion de la exposición en `reports/exposicion.md`. Ningún número se escribe a mano: cada uno es un marcador `{{ nombre }}` que `just pdf` llena con las tablas de `reports/tablas/` (`src/cafes/reporte.py`) para generar `reports/reporte.pdf`.
- Mientras falten resultados (los del test, por ejemplo), las cifras pendientes salen resaltadas como ⟦nombre⟧.
- `just pdf --final` falla si queda alguna.

**La sal de la auditoría** (`CAFES_SAL`) **no hace falta para replicar.** Solo sirve para que la auditoría sea ciega.

- Sin la sal, el notebook `02` usa los archivos de auditoría publicados en `data/manual/` y calcula las mismas métricas.
- Con la sal, vuelve a generar la muestra y comprueba que coincida con la publicada; nunca la sobrescribe.
- Al cerrar el Gate 0 (2026-12-10) se publicó en `data/manual/auditoria_sal.txt` (`PLAN.md` D20): cualquiera puede rehacer también la muestra. Sin `.env`, el código usa la publicada.

**Notas por sistema:**

- **macOS:** LightGBM y XGBoost necesitan `brew install libomp`.
- **Windows:** el PDF necesita Pango (weasyprint).

## Licencia

El código y los documentos del equipo están bajo la licencia [MIT](LICENSE). Hay excepciones:

- **`estilos/apa.csl`:** es una adaptación del estilo APA del proyecto Citation Style Language y conserva su licencia CC BY-SA 3.0.
- **Datos:** no están en el repositorio. Se rigen por los Términos de Libre Uso de la Información del INEGI y, los de la CDMX, por CC BY 4.0.
- **Paper de referencia:** se cita por su DOI y no se redistribuye.
