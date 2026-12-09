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
