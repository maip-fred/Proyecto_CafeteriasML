# Datos

Los archivos originales **no se suben** al repositorio (`.gitignore`). Se bajan con:

```bash
just datos       # baja las 18 fuentes (unos 470 MB) y comprueba que sean las mismas
just verificar   # revisa que cada archivo conserve su SHA-256
just interim     # arma data/interim/denue_<edición>.parquet, sin datos personales
```

`manifest.csv` sí se sube. Registra de cada archivo:

- de dónde salió (`url`);
- cuándo se bajó (`fecha_descarga`);
- su tamaño;
- su SHA-256;
- su licencia;
- su clave de cita en `referencias.bib`.

Si alguien baja un archivo y su SHA-256 no coincide con el del manifest, la descarga falla. Así sabemos si el INEGI cambió un archivo. Para aceptar el nuevo a propósito, `just datos --solo <clave> --forzar`.

## Fuentes

| Clave en el manifest | Qué es | Carpeta | Licencia | Cita (`referencias.bib`) | Nivel |
|---|---|---|---|---|---|
| `denue_2010` … `denue_2026_11` | Directorio Estadístico Nacional de Unidades Económicas (DENUE), entidad 09, nueve ediciones (`PLAN.md` §4.1) | `raw/denue/<edición>/` | INEGI | `inegi_denue_<edición>` | 1 (2010: 2) |
| `censo2020_ageb` | Censo de Población y Vivienda 2020, principales resultados por AGEB y manzana urbana | `raw/censo2020/` | INEGI | `inegi_cpv2020_ageb` | 1 |
| `censo2010_ageb` | Censo de Población y Vivienda 2010, principales resultados por AGEB urbana | `raw/censo2010/` | INEGI | `inegi_cpv2010_ageb` | 2 |
| `ce2019` | Censos Económicos 2019, datos abiertos de la CDMX | `raw/ce2019/` | INEGI | `inegi_ce2019` | 1 |
| `marco_geo_2020` | Marco Geoestadístico, Censo de Población y Vivienda 2020 (polígonos de AGEB y alcaldías) | `raw/marco_geo/` | INEGI | `inegi_marco_geo_2020` | 1 |
| `metro_estaciones` | Líneas y estaciones del Metro (SHP, UTM 14N) | `raw/metro/` | CC BY 4.0 | `semovi_metro` | 1 |
| `metrobus_estaciones` | Líneas y estaciones del Metrobús (SHP) | `raw/metrobus/` | CC BY 4.0 | `semovi_metrobus` | 1 |
| `metro_afluencia_2014` y `metro_afluencia_2019` | Afluencia del Metro por estación y línea, página del STC. Solo se usa si cada bloque cuadra con sus totales publicados. **Opcional** | `raw/metro_afluencia/` | Información pública del STC | `stc_afluencia_2014`, `stc_afluencia_2019` | 2 |
| `metro_afluencia_diaria` | Afluencia diaria del Metro desde 2021, portal de la CDMX (de ahí salen 2024 y 2025). Cambia cada mes. **Opcional** | `raw/metro_afluencia/` | CC BY 4.0 | `semovi_afluencia_metro` | 2 |

**Licencias y atribución** (`FUENTES.md` §1):

- **INEGI:** Términos de Libre Uso de la Información del INEGI. Toda figura o tabla dice *"Fuente: elaboración propia con datos de INEGI, <producto>"*, y aclaramos que el análisis es nuestro y no del INEGI.
- **CDMX:** Portal de Datos Abiertos de la Ciudad de México, licencia CC BY 4.0, con atribución a la Secretaría de Movilidad.

## Lo que no se baja con `just datos`

| Fuente | Cómo se resolvió |
|---|---|
| **INPC** (`inegi_inpc`) | La serie está en `manual/inpc_mensual.csv`. Se bajó de la API del INEGI con `just inpc`, que pide una clave gratuita. Para replicar no hace falta |
| **Afluencia del Metro** [Nv2] | La tabla que usa el proyecto está en `manual/afluencia_metro_anual.csv`. `just datos` también baja sus tres fuentes originales, pero son opcionales; `just afluencia` vuelve a armar la tabla desde ellas |
| **Censos Económicos 2024** | No se usan (D19). El INEGI los publica en un manejador en línea, sin un archivo que se pueda descargar y verificar. La base es el CE 2019, en pesos de 2024 |
| **Marco Geoestadístico 2010** [Nv2] | No se usa (D27). Ya no se puede bajar del INEGI. El Censo 2010 se dibuja con los polígonos de 2020 de la misma clave, que cubren 2,430 de 2,432 AGEB |

## Tablas hechas a mano (`manual/`, sí se suben)

| Archivo | Qué tiene | Estado |
|---|---|---|
| `aperturas_estaciones.csv` | Borrador de la Fase 0: aperturas, cierres y reaperturas por tramo, con su fuente | **Reemplazado; el código ya no lo usa.** Las aperturas salen del `AÑO` del archivo de SEMOVI y de `estaciones_sin_anio.csv`; los cierres, de `cierres_temporales.csv`. Se conserva por sus fuentes |
| `cierres_temporales.csv` | Estaciones cerradas temporalmente: sistema, línea, nombre, `cerrada_desde`, `reabierta`, fuente y nota. Hoy, el tramo poniente de la Línea 1 (Juanacatlán, Tacubaya y Observatorio), del 2023-11-09 al 2025-11-16 | Lo usa `movilidad.abiertas_en()` en el despliegue (t0 = 2025-05-31). En Tacubaya solo cierra el andén de la Línea 1 |
| `estaciones_sin_anio.csv` | Las 20 estaciones de Metrobús cuyo `AÑO` viene vacío en el archivo de SEMOVI: desde cuándo existen, si estaban abiertas en el t0 de A y su fuente | Llenado el 2026-12-09 con fuentes verificadas (`referencias.bib`). 13 abiertas en t0 (La Merced, por inferencia), 4 de la ruta sur de 2022 y 2 sin verificar, que no se cuentan |
| `nombres_genericos.csv` | Nombres que no son marca ("jugos y licuados") y no deben contar como cadena | Los ejemplos de `PLAN.md` §4.2, más cinco que aparecieron como cadena en 05/2025 (2026-12-09, `04_variables` §13.1). No cambian la marca de 11/2020 ni la cohorte sellada |
| `cadenas_revisadas.csv` | Marca, si es cadena y por qué | Llenado el 2026-12-08: 13 marcas dudosas de `reports/tablas/gate0_cadenas.csv`, ninguna es cadena (decisión delegada a la IA, `PLAN.md` §7) |
| `inpc_mensual.csv` | INPC mensual, índice general (base 2a quincena de julio de 2018 = 100): `periodo` (AAAA-MM) e `indice`, de 2018-01 a 2024-12 | Bajado el 2026-12-08 de la API del INEGI, serie 910392, con `just inpc`. Necesita `INEGI_TOKEN` en `.env` (la clave gratuita se pide en <https://www.inegi.org.mx/app/desarrolladores/generatoken/Usuarios/token_Verify>). Coincide con los boletines de diciembre de 2018 y de 2024 (`tests/test_inpc.py`). Para replicar no hace falta la clave |
| `auditoria_enlace.csv` | La muestra de 200 casos: `id_cifrado`, estrato, doble revisión y las cuatro etiquetas. La genera el notebook `02` | Completo. No se abrió hasta terminar la auditoría, porque era ciega |
| `auditoria_sal.txt` | La sal con la que se cifró el `id` de cada caso | Publicada el 2026-12-10, al cerrar el Gate 0 (D20). Con ella cualquiera puede rehacer la muestra |
| `auditoria_respuestas.csv` | Lo que anota quien audita: 240 filas, 200 casos más 40 de doble revisión | Completo desde el 2026-12-10 (240 de 240). El notebook nunca lo sobrescribe |
| `afluencia_metro_anual.csv` | Entradas por estación y línea de 2014, 2019, 2024 y 2025 | Lo escribe `just afluencia`, con sus totales validados (D25) |
| `afluencia_nombres.csv` | Equivalencias entre los nombres de estación del STC y los de la capa de SEMOVI | Llenado el 2026-12-10 |
| `bloques.csv` | Los 60 bloques espaciales: `bloque`, centroide `x` e `y` (metros, EPSG:6372) y `es_test` | Escrito el 2026-12-09 por `just sellar` (D22). **No se edita a mano:** si existe, `sellar()` usa estos bloques y da siempre el mismo test |
| `bloques_semillas.csv` | Cada semilla probada para elegir el test, con su fracción y el cierre del test y global de las cuatro etiquetas | Escrito el 2026-12-09: se probaron 2026, 2027 y 2028 |

## Archivos derivados (`processed/`, no se suben)

Se rehacen con `just notebooks` (README, "Reproducir todo"):

| Archivo | Lo escribe | Quién lo lee |
|---|---|---|
| `cohorte_a_completa.parquet` | notebook `02` | solo `02` y `just sellar` |
| `cohorte_a_train.parquet` y `test_sellado.parquet` | `just sellar` (D22) | el entrenamiento, con `particion.cargar_train()`; el test, solo con `cargar_test()` y el modelo congelado |
| `X_a_train.parquet` | notebook `04` (`matriz.construir`) | la selección de variables y el modelado |
| `X_a_test.parquet` | `just sellar-variables`, con la misma función, sin mostrarlo | solo `particion.cargar_x_test()`, con el modelo congelado (notebook `06`) |
| `malla_r9.parquet` | notebook `04` §13 (`malla.construir`), con la información al 2025-05-31 | el mapa y la ficha de la Fase 6 |
| `cohorte_b.parquet` y `X_b.parquet` [Nv2] | notebook `04b` (`backtest.construir_cohorte`, `matriz.construir` con `contexto_b`) | el backtest (preregistro §12) |
| `malla_zonas.parquet` [Nv2] | notebook `07` (`zonas.asignar`) | los popups del mapa y la ficha |
| `a_etiqueta.parquet` | notebook `06` §9: la etiqueta y el bloque de toda la cohorte A, en el orden de `a_despliegue.parquet` | el Double ML (notebook `10`) [Nv3] |
| `cafes_t0_ubicacion.parquet` | notebook `05` (`modelado.cafes_t0_ubicacion`): la X de ubicación de todas las cafeterías fijas de t0, con su marca de cadena y su bloque | B2b, en `05` y `06` |
| `a_despliegue.parquet` | notebook `06` §9: la X y las coordenadas de toda la cohorte A (entrenamiento, test y banda), **sin etiquetas** | el dominio de aplicabilidad y la ficha (`08`) |
| `malla_remuestreos.parquet` | notebook `06` §9 (`ficha.remuestreos`): la p de 50 modelos reentrenados con remuestreos por bloques, en cada celda | la incertidumbre de la ficha (`08`) |

En `data/interim/cache/` (no se sube) queda la CV anidada del notebook `05`, con una clave que cambia si cambian los datos, la etiqueta, las variables, los ajustes o el código. En `models/` (no se sube) quedan `modelo_final.joblib` (el congelado, con su SHA-256 en el preregistro, y publicado como *release*: en un clon limpio se baja con `just modelos`, o el `05` lo reentrena y solo lo acepta con el mismo SHA-256), `modelo_b.joblib` (el del backtest, igual), `zonas.joblib` (el K-Means del `07`) y `modelo_despliegue.joblib`. Los estudios de Optuna van en `reports/optuna/<clave del experimento>/`.

Lo que sí se sube son sus resúmenes sin datos: `reports/tablas/particion_resumen.json` (bloques, tamaños y SHA-256) y `reports/tablas/x_test_resumen.json` (filas, columnas y SHA-256 de la X del test). Si el SHA-256 cambia en un PR, cambió la X del test.

## Calidad: hallazgos de la armonización (2026-12-08)

- Las nueve ediciones se leen con los conteos del inventario de `PLAN.md` §4.1; la prueba `test_edicion_real_2020_11` lo verifica con 11/2020.
- `fecha_alta` se reconoce en el 100% de las filas de 2015 a 11/2026. Aparecen cuatro formatos: "JULIO 2010", "2010-07", "2017 03" y, en un caso de 11/2024, "06/10/2023".
- En 05/2025 hay **un** establecimiento con `fecha_alta` 2026-01, posterior a la propia edición. Se revisa en el reporte de calidad (Fase 2).
- En 2010, 509 establecimientos tienen el estrato "NO ESPECIFICADO", y quedan como vacío.
- En 11/2019 y 04/2020 hay 16 y 6 establecimientos sin AGEB.
- *(Fase 3, `04_variables` §9.1)* En 11/2019 la clase 722515 trae **clubes de nutrición** (Herbalife y similares) como si fueran cafeterías: en 2020 el INEGI pasó 588 de sus cafeterías a la 722519, y 481 de ellas son clubes de nutrición. Por eso las variables usan la clasificación de 11/2020.

## Auditoría del enlace: cómo se repartió

*Terminó el 2026-12-10. Estas son las instrucciones que se siguieron.*

1. Quien tiene la sal (`CAFES_SAL` en su `.env`) corre `just nb 02_enlace_etiqueta` y luego `just auditoria-excel`. Así quedan en `data/processed/` dos Excel que **no se suben**: `auditoria_revision1.xlsx` (200 casos) y `auditoria_revision2.xlsx` (40). Cada uno trae una pestaña de instrucciones, listas desplegables y enlaces a Google Maps y Street View. No traen etiquetas ni estrato: la auditoría es ciega.
2. Los archivos se comparten en privado (por ejemplo, en un Drive del equipo) y se reparten por bloques de filas. **El de la revisión 2 lo llena otra persona, sin ver el de la revisión 1.** Puede ser alguien fuera del equipo (así se hará, 2026-12-09): solo recibe la hoja de la revisión 2, con su pestaña de instrucciones, y nunca las etiquetas ni la revisión 1. Los desacuerdos los resuelve una tercera persona que no hizo ninguna de las dos.
3. Cada caso se revisa **a mano** (`PLAN.md` §7.4). Las notas no llevan datos personales.
4. Al terminar, o por partes, `just auditoria-importar ruta/revision1.xlsx ruta/revision2.xlsx` pasa las respuestas a `data/manual/auditoria_respuestas.csv`, que sí se publica. Solo llena las vacías y nunca borra una ya capturada. Después se corre el notebook `02` para calcular las métricas.

Los compañeros **no necesitan la sal ni el repositorio** para auditar: solo la hoja compartida. La sal solo hace falta para regenerar la hoja o para unir los resultados con la cohorte.

**Para replicar tampoco hace falta la sal.** Sin ella, el notebook `02` usa los dos archivos publicados de `manual/`, que se unen por `id_cifrado`, y calcula las mismas métricas; nunca los regenera ni los sobrescribe. Al cerrar el Gate 0 (2026-12-10), la sal se publicó en `manual/auditoria_sal.txt` (`PLAN.md` D20), y desde entonces cualquiera puede rehacer también la muestra.
