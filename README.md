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
- **Compartir el punto con otra cafetería va con más supervivencia:** 55% contra 41%. Dos de cada tres de esas están en un mercado, una plaza o un centro comercial.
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

**Lo que se entrega:**

| Qué | Dónde |
|---|---|
| El reporte de las seis fases | [`reports/reporte.pdf`](reports/reporte.pdf) |
| El código, en 13 notebooks ya ejecutados | [`notebooks/`](notebooks/) |
| La presentación, con el mapa en vivo | [maip-fred.github.io/Proyecto_CafeteriasML/presentacion.html](https://maip-fred.github.io/Proyecto_CafeteriasML/presentacion.html); respaldo en [`reports/diapositivas.pdf`](reports/diapositivas.pdf) |
| El proyecto explicado en palabras simples, en 9 páginas | [`reports/explicacion.pdf`](reports/explicacion.pdf) |
| El guion de la exposición y las preguntas probables | [`reports/guion.pdf`](reports/guion.pdf) |
| El mapa | [maip-fred.github.io/Proyecto_CafeteriasML](https://maip-fred.github.io/Proyecto_CafeteriasML/) |

**Lo que lo respalda:**

| Documento | Qué tiene |
|---|---|
| [`bitacora/readme.md`](bitacora/readme.md) | Qué hicimos en cada fase y por qué, en lenguaje sencillo |
| [`model_card.md`](model_card.md) | La ficha técnica del modelo: para qué sirve, para qué no y qué tan bueno es |
| [`preregistro.md`](preregistro.md) | Las reglas escritas antes de ver los resultados: etiqueta, criterios de éxito, variables y modelo |
| [`PLAN.md`](PLAN.md) | El plan fase por fase (CRISP-DM), cada decisión con su motivo, la [lista de requisitos del curso](PLAN.md#16-checklist-final-contra-los-requisitos-del-profesor) y los [temas que usamos](PLAN.md#161-lo-que-vimos-en-el-curso-y-dónde-lo-usa-el-proyecto) |
| [`bitacora/hipotesis.md`](bitacora/hipotesis.md) | Las seis hipótesis, incluidas las que fallaron |
| [`bitacora/uso_ia.md`](bitacora/uso_ia.md) | Qué hizo la IA, qué decidió el equipo y dónde se equivocó |
| [`data/README.md`](data/README.md) | De dónde sale cada dato, cómo se obtuvo y con qué licencia |
| [`FUENTES.md`](FUENTES.md) | Reglas de citas, registro de cada cifra externa y la lista de referencias (APA 7) |
| [`PENDIENTES.md`](PENDIENTES.md) | La lista de tareas del proyecto, con su estado |
| [`propuesta/`](propuesta/) | La propuesta original |

**El código** está en `src/cafes/`, documentado y con pruebas en `tests/`. Los notebooks llaman a esas funciones, muestran los resultados y los explican.

## Datos

Usamos datos públicos:

- **INEGI:**
    - Directorio Estadístico Nacional de Unidades Económicas (DENUE), varias ediciones;
    - Censos Económicos 2019;
    - Censos de Población y Vivienda 2010 y 2020;
    - Marco Geoestadístico;
    - INPC.
- **Gobierno de la Ciudad de México:** estaciones del Metro y del Metrobús, y afluencia del Metro (Portal de Datos Abiertos, CC BY 4.0).

Los archivos no se suben al repositorio: se descargan con `just datos`. Cuándo se bajó cada uno y cómo se cita está en [`data/README.md`](data/README.md).

*Fuente de los datos: INEGI y Gobierno de la Ciudad de México. Los cálculos, el modelo y sus conclusiones son elaboración propia del equipo y no son cifras oficiales del INEGI.*

## Reproducir el proyecto paso a paso

Hay tres maneras, según cuánto quieras comprobar:

| Quiero… | Qué hago | Tiempo |
|---|---|---|
| **Ver los resultados** | Nada que instalar: abre el [mapa](https://maip-fred.github.io/Proyecto_CafeteriasML/), el [reporte](reports/reporte.pdf) o los [notebooks](notebooks/) en GitHub | — |
| **Comprobar que funciona en mi computadora** | Pasos 1 a 5 | Unos 15 minutos |
| **Rehacer todos los resultados desde cero** | Pasos 1 a 6 | Unas 4 horas y media |

**Qué computadora se necesita:** 8 GB de memoria, 4 GB libres en disco e internet. Lo probamos en Linux (Ubuntu en WSL2, dentro de Windows 11). En macOS debería funcionar igual. En Windows usa WSL2: sin él no lo hemos probado.

### Paso 1. Instalar las herramientas

Solo la primera vez. Se necesitan `git`, [uv](https://docs.astral.sh/uv/) (instala Python y las librerías) y [just](https://github.com/casey/just) (corre los comandos del proyecto). **No hace falta instalar Python.**

**En Windows,** primero instala WSL2. Abre PowerShell como administrador, corre `wsl --install`, reinicia y abre la aplicación **Ubuntu**. Todo lo que sigue se escribe en esa ventana.

**En Ubuntu o WSL2:**

```bash
sudo apt update
sudo apt install -y git curl libgomp1 libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**En macOS,** con [Homebrew](https://brew.sh):

```bash
brew install git uv libomp pango
```

**En los dos,** cierra la terminal, ábrela otra vez y corre:

```bash
uv tool install rust-just
uv tool update-shell
```

Vuelve a cerrar y abrir la terminal.

✅ **Salió bien si** `git --version`, `uv --version` y `just --version` contestan con un número.

### Paso 2. Bajar el proyecto

```bash
git clone https://github.com/maip-fred/Proyecto_CafeteriasML.git
cd Proyecto_CafeteriasML
```

Usa `git clone` y no el botón *Download ZIP*: el zip no trae las etiquetas de versión (*tags*), y sin ellas el notebook `06` no abre el test. Todos los comandos que siguen se corren dentro de esa carpeta.

✅ **Salió bien si** `just` muestra la lista de comandos disponibles.

### Paso 3. Instalar el entorno

```bash
just setup
```

Instala Python 3.13 y las versiones exactas de cada librería, dentro de la carpeta del proyecto. No toca lo demás de tu computadora. Tarda de 1 a 5 minutos.

✅ **Salió bien si** termina con `Installed kernelspec cafes`.

### Paso 4. Bajar los datos y los modelos

```bash
just datos        # baja las 18 fuentes públicas, unos 470 MB
just verificar    # comprueba que sean exactamente los mismos archivos
just modelos      # baja los dos modelos congelados
just interim      # prepara las nueve ediciones del directorio del INEGI
```

Tarda unos 5 minutos, según tu internet. **No se necesita ninguna clave ni un archivo `.env`.**

✅ **Salió bien si** aparecen `Listo: 18 de 18 fuentes` y `Manifest verificado: todo coincide`. Si alguna de las tres fuentes de afluencia del Metro falla, sale un AVISO y se puede seguir: lo que usa el proyecto ya está en el repositorio.

### Paso 5. Correr las pruebas

```bash
just test
```

Tarda unos 3 minutos.

✅ **Salió bien si** termina con `passed` y ningún `failed`. Con esto ya comprobaste que el proyecto funciona en tu computadora.

### Paso 6. Rehacer todos los resultados

```bash
just notebooks
```

Vuelve a ejecutar los 13 notebooks, en orden, y al final compara los resultados con los publicados. Deja la computadora encendida y conectada. Lo más lento es el `05`, que entrena y compara los modelos. Para correr los pasos 3 a 6 de un jalón, usa `just reproducir`.

✅ **Salió bien si** termina con `BIEN: las 105 tablas dan los mismos resultados que las publicadas.` Puedes repetir esa comparación cuando quieras con `just comparar`.

Es normal que `git status` marque tablas, notebooks y figuras como modificados. Los modelos suman en paralelo, y el orden de la suma mueve el último decimal. `just comparar` compara los números y no cuenta ese redondeo. Si dice `REVISAR`, muestra cada número que cambió, para ver de qué tamaño es el cambio. Para dejar el repositorio como lo descargaste, corre `git restore .`

### Después: usar lo que hicimos

| Qué | Comando | Necesita |
|---|---|---|
| Abrir el mapa en tu computadora | `just mapa` y entra a <http://localhost:8000> | Paso 3 |
| Evaluar un local | `just ficha 19.35 -99.1622` (latitud y longitud) | Paso 6 |
| Evaluarlo con tus números | `just ficha 19.35 -99.1622 --inversion 800000 --utilidad 300000` | Paso 6 |
| Abrir los notebooks | `uv run jupyter lab` | Paso 3 |
| Rehacer el reporte, el guion y la explicación | `just pdf --final` | Paso 3 |
| Rehacer la presentación (página y PDF) | `just diapositivas --final` | Paso 3 |

La primera ficha tarda cerca de un minuto, porque arma los datos de toda la ciudad; las siguientes, unos 10 segundos. Para saber la latitud y la longitud de un lugar, haz clic derecho sobre él en Google Maps.

### Si algo falla

| Mensaje | Qué hacer |
|---|---|
| `just: command not found` o `uv: command not found` | Cierra y abre la terminal. Si sigue, corre `uv tool update-shell` y vuelve a abrirla |
| `libgomp.so.1: cannot open shared object file` | `sudo apt install -y libgomp1` |
| `Library not loaded: libomp.dylib` (macOS) | `brew install libomp` |
| `cannot load library 'libpango…'` | Solo afecta a los PDF. Instala Pango, como en el paso 1 |
| `el archivo de la fuente cambió` | El INEGI publicó otra versión. Con otros datos saldrían otros números, por eso se detiene. Escríbenos en los *issues* |
| `ninguna URL entregó un archivo válido` | La página del INEGI falló. Espera unos minutos y repite `just datos`: sigue donde se quedó |
| El notebook se detiene con `Kernel died` | Falta memoria. Cierra otros programas y repite con `just nb` y el nombre del notebook, por ejemplo `just nb 06_evaluacion` |
| El notebook `06` dice `Pendiente: el tag modelo-congelado` | Bajaste el zip. Usa `git clone`, o corre `git fetch --tags` |

## Por qué los resultados son los mismos

- **Datos.** Cada archivo se compara con el SHA-256 de `data/manifest.csv`. Si la fuente cambió, la descarga se detiene en lugar de dar otros números.
- **Entorno.** Python 3.13 y todas las versiones están fijadas en `uv.lock`.
- **Azar.** Todo usa la misma semilla, 2026 (`config.SEMILLA`).
- **Modelo.** Se congeló antes de abrir el test. Su SHA-256 está en [`preregistro.md`](preregistro.md), y el notebook `06` no corre con otro.
- **Lo hecho a mano** está en `data/manual/`, con su fuente y fecha: la auditoría en Street View, las cadenas dudosas, las fechas de las estaciones y la inflación.
- **Los números del reporte** no se copian: cada uno sale de una tabla de `reports/tablas/`. `just pdf --final` falla si falta alguno.

## Los notebooks, en orden

Van en el orden en que dependen unos de otros, no en el de su número. `just notebooks` los corre así:

| # | Notebook | Fase | Qué hace | Tiempo |
|---|---|---|---|---|
| 1 | `02_enlace_etiqueta` | 2 | Sigue a cada cafetería entre 2020 y 2025, calcula la etiqueta y decide si es confiable con la auditoría | 2 min |
| 2 | `01_negocio` | 1 | El cliente, cuánto cuesta abrir, el umbral para abrir y los criterios de éxito | Menos de 1 min |
| 3 | `00_datos` | 2 | De dónde sale cada dato y la comprobación de que es el mismo | Menos de 1 min |
| 4 | `04_variables` | 3 | Las 54 variables, la revisión de fugas, la limpieza y la selección de las 37 que entran | 20 min |
| 5 | `04b_cohorte_b` | 3 | Las cafeterías de 2010 a 2014, para el backtest | 2 min |
| 6 | `03_eda_calidad` | 2 | La calidad de los datos y el análisis exploratorio de las hipótesis | 3 min |
| 7 | `05_modelado` | 4 | Compara las reglas simples y los cinco modelos, y congela el ganador | 3 h |
| 8 | `05b_modelo_b` | 4 | Entrena el modelo del backtest con las cafeterías de 2010 a 2014 | 30 min |
| 9 | `06_evaluacion` | 5 | Abre el test: métricas, dinero, robustez, interpretación y ética | 15 min |
| 10 | `07_zonas` | 5 | Agrupa la ciudad en cuatro tipos de zona con K-Means | Menos de 1 min |
| 11 | `08_despliegue` | 6 | El mapa, la ficha de una ubicación y la ficha técnica | 7 min |
| 12 | `09_monitoreo` | 6 | Cuánto ha cambiado la ciudad desde que se entrenó el modelo y cómo vigilarlo | 1 min |
| 13 | `10_dml_cadenas` | Extra | Si una cadena cerca perjudica, con Double ML | 1 min |

Los tiempos son de una laptop con 16 núcleos; no dependen del internet. El `05` reutiliza los estudios de Optuna que ya están en `reports/optuna/`.

**El test no se toca por accidente.** Entre los notebooks, `just sellar` aparta las 690 cafeterías del test, y `just sellar-variables` calcula sus variables sin mostrarlas. Solo el `06` las lee, y solo si el modelo es el congelado. La única apertura quedó anotada en `reports/tablas/registro_test.csv`. Volver a correr el `06` reproduce esos resultados; no es una evaluación nueva.

**El flujo completo se ensayó con etiquetas al azar** antes de abrir el test (`just ensayo`). Con ellas, ningún modelo pareció bueno, como debe ser.

## Licencia

El código y los documentos del equipo están bajo la licencia [MIT](LICENSE). Hay excepciones:

- **`estilos/apa.csl`:** es una adaptación del estilo APA del proyecto Citation Style Language y conserva su licencia CC BY-SA 3.0.
- **Datos:** no están en el repositorio. Se rigen por los Términos de Libre Uso de la Información del INEGI y, los de la CDMX, por CC BY 4.0.
- **Paper de referencia:** se cita por su DOI y no se redistribuye.
