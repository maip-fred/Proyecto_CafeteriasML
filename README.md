# ¿Dónde sobrevive una cafetería nueva en la CDMX?

Proyecto final de **Minería de Datos** (ITAM, otoño de 2026; Prof. Saúl Caballero Ramírez).

Construimos un modelo que estima la probabilidad de que una cafetería independiente nueva siga abierta cinco años después, según dónde se abre. Lo entrenamos con lo que de verdad les pasó a las cafeterías de la Ciudad de México entre dos Censos Económicos. Después lo traducimos a pesos: ¿conviene abrir aquí?

> Esta es una portada provisional. El README final se escribe en la Fase 8 a partir de la bitácora.

## Dónde está cada cosa

| Documento | Qué tiene |
|---|---|
| [`PLAN.md`](PLAN.md) | El plan fase por fase (CRISP-DM). Su [tablero de estado](PLAN.md#tablero-de-estado) dice qué fases ya terminaron |
| [`bitacora/readme.md`](bitacora/readme.md) | Qué hicimos en cada fase y por qué, en lenguaje sencillo |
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

**Notas por sistema:**

- **macOS:** LightGBM y XGBoost necesitan `brew install libomp`.
- **Windows:** el PDF necesita Pango (weasyprint).

## Licencia

El código y los documentos del equipo están bajo la licencia [MIT](LICENSE). Hay excepciones:

- **`estilos/apa.csl`:** es una adaptación del estilo APA del proyecto Citation Style Language y conserva su licencia CC BY-SA 3.0.
- **Datos:** no están en el repositorio. Se rigen por los Términos de Libre Uso de la Información del INEGI y, los de la CDMX, por CC BY 4.0.
- **Paper de referencia:** se cita por su DOI y no se redistribuye.
