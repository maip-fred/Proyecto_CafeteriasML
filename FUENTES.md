# FUENTES.md: fuentes, citas y cifras externas del proyecto

**Última actualización:** 2026-12-10 (auditoría final: todos los enlaces comprobados).

Todo lo que se cita aquí se verificó:

- los DOI, resolviéndolos en doi.org;
- los conjuntos de datos, con los metadatos de los propios archivos descargados;
- las páginas y documentos, abriéndolos ese día.

Lo que no se pudo verificar está dicho en la sección 5.

**Archivos:**

| Archivo | Para qué |
|---|---|
| `referencias.bib` | La **única** fuente de las referencias (BibLaTeX). Una clave por fuente |
| `estilos/apa.csl` | Estilo APA 7 (CSL, CC BY-SA 3.0), con dos ajustes para español documentados al inicio del archivo |
| `estilos/listar_referencias.py` | Regenera la sección 3 de este archivo desde el `.bib` |
| `propuesta/generar_pdf.py` | Resuelve las citas `[@clave]` de la propuesta con pandoc y falla si alguna no existe. El reporte usa el mismo mecanismo (`just pdf`) |

## 1. Reglas para citar (regla 12 de la §1.4 de `PLAN.md`)

1. **Estilo:** APA 7.ª edición en español.
    - En el reporte y la propuesta se cita con `[@clave]`, por ejemplo `[@inegi_denue_2020_11]` o `[@nguyen2025, p. 171]`. pandoc genera la cita y la lista de referencias.
    - En los notebooks, el README y `PLAN.md` se cita en forma corta, "(INEGI, DENUE 11/2020)", y la referencia completa está en la sección 3.
2. **Toda cifra que no sea nuestra lleva cita.** Incluye porcentajes, tasas, fechas, pesos del paper y definiciones legales.
3. **Toda cifra nuestra calculada con datos de otros** dice "elaboración propia con datos de …".
    - En las figuras: *Fuente: elaboración propia con datos de INEGI, DENUE 11/2020.*
    - En el texto: `[cálculo propio con datos de @inegi_cpv2020_ageb]`.
4. **INEGI exige atribución**, con la forma "Fuente: INEGI, nombre del producto" y, en su caso, la fecha de actualización. También hay que avisar que el análisis es nuestro y no del INEGI (INEGI, Términos de libre uso).
5. **Datos de la CDMX:** licencia CC BY 4.0, con atribución a la Secretaría de Movilidad y al Portal de Datos Abiertos de la CDMX (metadatos CKAN del portal).
6. **Mapa:** se muestra "© OpenStreetMap contributors" (ODbL).
7. **Supuestos del equipo:** se dicen como tales y nunca se presentan como dato.
8. **Uso de IA:** se cita la herramienta (`anthropic2026claude`) y se documenta en `bitacora/uso_ia.md`.
9. **Antes de agregar una entrada al `.bib`** se verifica, y el campo `note` dice cómo cuando no hay DOI. Nunca se escribe una referencia de memoria.

## 2. Registro de cifras externas y de cálculos propios

Tipos:

- **Externa:** la cifra viene tal cual de la fuente.
- **Propia:** la calculamos con datos de la fuente.
- **Supuesto:** es una decisión del equipo.

| Cifra | Valor | Tipo | Fuente (clave en `referencias.bib`) | Dónde se usa |
|---|---|---|---|---|
| Cetes a 364 días | 6.88% nominal (subasta del 08/12/2026) | Externa | `banxico_tasas` | D4; propuesta §6.2 |
| Udibonos a 3 años | 3.66% real | Externa | `banxico_tasas` | D4 |
| Inflación esperada a 12 meses | 3.89% (mediana, cuadro 2) | Externa | `banxico_encuesta_2026_11` | D4 |
| Prima de riesgo de capital para México | 6.69% total (prima país 2.46%; diferencial por incumplimiento 1.62%; calificación Baa2) | Externa | `damodaran2026ctryprem` | D4 |
| Tasa real libre de riesgo vía Cetes | 2.88% | Propia (Fisher: 1.0688/1.0389 − 1) | `banxico_tasas`, `banxico_encuesta_2026_11` | D4 |
| Tasa base | 10% real, unos 14% nominales; 8% como sensibilidad | Propia: tasa real libre de riesgo (2.9–3.7%) + prima de riesgo de capital (6.69%), redondeada; la fijó el equipo el 2026-12-08 | `banxico_tasas`, `banxico_encuesta_2026_11`, `damodaran2026ctryprem` | D4 |
| Unidades de 0 a 10 personas en la clase 722515 | 96.7% (8,323 de 8,605) | Propia | `inegi_ce2019` | D1; propuesta §13 |
| π, I, G y t\* | π = $182,103; I = $364,787; base al 10%: FA = 3.7908, G = $690,312 y t\* = 0.528; al 8%: FA = 3.9927, G = $727,083 y t\* = 0.502. Calculadas con `finanzas.supuestos()` desde el archivo del censo; G se calcula con π sin redondear | Propia | `inegi_ce2019` | §4.3 y §8.2; `01_negocio.ipynb`; `supuestos_financieros.csv` |
| Ingresos y excedente de una cafetería de 0 a 10 personas | $891,750 y $244,731 al año (pesos de 2018) | Propia | `inegi_ce2019` | §4.3; bitácora |
| Personal de una cafetería de 0 a 10 personas | 2.73 por unidad: 1.23 remunerados, 1.25 propietarios y familiares sin remuneración, 0.25 no dependientes | Propia | `inegi_ce2019` | `01_negocio.ipynb` §1 |
| π, I y t\* por alcaldía | π de 0.30 a 3.66 veces el de la CDMX e I de 0.29 a 2.63 veces (10 alcaldías con el estrato 0–10 publicado); correlación de 0.90 entre log π y log I; t\* de 0.38 a 0.65 en 9 de las 10 | Propia | `inegi_ce2019` | `01_negocio.ipynb` §3.1; `negocio_alcaldias.csv` |
| Supervivencia del primer año en los servicios | 0.64 (servicios privados no financieros, nacional) | Externa | `inegi_evn2015`, cuadro 1 | `01_negocio.ipynb` §5 (cota del truncamiento) |
| Poder simulado de T0 y N1 | Con un modelo de AUC 0.58: T0 0.97 y N1 unilateral 0.71 en el test de 669; N1 unilateral 0.99 en la CV anidada (2,500) | Propia (`finanzas.simular_poder`: modelo probit, tasa base 0.5, 2,000 réplicas, semilla 2026) | — | `01_negocio.ipynb` §7.1; D21; `preregistro.md` §2 |
| INPC, índice general mensual (base 2a quincena de julio de 2018 = 100) | Promedio de 2018: 100.255; de 2024: 135.385 | Propia, con la serie 910392 | `inegi_inpc` | `data/manual/inpc_mensual.csv`; `01_negocio.ipynb` §3 |
| Deflactor de pesos de 2018 a pesos de 2024 | 1.3504 | Propia (cociente de los promedios anuales) | `inegi_inpc` | `01_negocio.ipynb`; `preregistro.md` §9 |
| Comprobación del INPC descargado | Diciembre de 2024: 137.949, +0.38% mensual y 4.21% anual; diciembre de 2018: +0.70% mensual y 4.83% anual | Externa: la serie descargada coincide con los boletines | `inegi_inpc_2024_12`, `inegi_inpc_2018_12` | `tests/test_inpc.py` |
| π, I y G en pesos de 2024 | π = $245,911; I = $492,608; G = $932,196 (t\* = 0.528, igual que en pesos de 2018) | Propia | `inegi_ce2019`, `inegi_inpc` | `supuestos_financieros.csv`; `preregistro.md` §9 |
| Establecimientos de 11/2020 con una misma coordenada en el océano Pacífico | 550 (10.26° N, 124.45° O) | Propia (error de la fuente) | `inegi_denue_2020_11` | `03_eda_calidad` §3; `calidad_fuera_cdmx.csv` |
| Cafeterías del entrenamiento en un punto compartido con 3 o más negocios | 25.2% (58% de ellas en un mercado o plaza) | Propia | `inegi_denue_2020_11` | `03_eda_calidad` §5; `calidad_puntos_aproximados.csv` |
| Códigos de 05/2025 que no existen en 11/2020 | 40 códigos, 1,618 negocios (SCIAN 2023 parcial; 7225 sin cambios) | Propia | `inegi_denue_2020_11`, `inegi_denue_2025_05` | `03_eda_calidad` §1.1; `calidad_clases_7225.csv` |
| `fecha_alta` censurada (2010-07) en 11/2020 | 42.9% de la edición | Propia | `inegi_denue_2020_11` | `03_eda_calidad` §4 |
| Negocios de 11/2020 que entraron al directorio después de la fecha t0 de A (2019-12-31) | 6,816 (1.4% de los que están dentro de la CDMX); se quitan del universo de las variables | Propia | `inegi_denue_2020_11` | `04_variables` §1 |
| r del enlace 2015 → 11/2020 | 110.1 m (p95 del desplazamiento de los pares confiables) | Propia | `inegi_denue_2015`, `inegi_denue_2020_11` | `04_variables` §2 |
| Cafeterías independientes fijas de 2015 que cerraron antes de 11/2020 | 44.1% de 6,197 (`y_id`) | Propia | `inegi_denue_2015`, `inegi_denue_2020_11` | `04_variables` §2; `cierre_hist_500` |
| Cafeterías independientes fijas entrantes de 11/2020 a 05/2025 (en 05/2025 y no en 11/2020) | 3,589 | Propia | `inegi_denue_2020_11`, `inegi_denue_2025_05` | `09_monitoreo` §1 |
| Drift de las entrantes contra el entrenamiento (PSI) | 43 de 47 variables de ubicación estables; `delta_estab_500` 0.34 (acción); `dist_mb` 0.20, `alcaldia` 0.16 y `n_est_800` 0.11 (alerta). Mediana de `delta_estab_500`: +0.7% al año en el entrenamiento y −0.6% en las entrantes | Propia | `inegi_denue_2015`, `inegi_denue_2020_11`, `inegi_denue_2025_05` | `09_monitoreo` §1; `reports/tablas/psi_entrenamiento.csv` |
| AGEB urbanas del Censo 2020 sin polígono en el Marco 2020 (capa 09a) | 2 de 2,433 (7,108 personas, 0.08%) | Propia | `inegi_cpv2020_ageb`, `inegi_marco_geo_2020` | `censo.AGEB_SIN_POLIGONO` |
| Estaciones abiertas en el t0 de A | 195 de Metro (todas, abiertas en 2012 o antes) y 259 filas de Metrobús; 388 estaciones físicas | Propia, con el `AÑO` de SEMOVI | `semovi_metro`, `semovi_metrobus` | `04_variables` §6 |
| Inauguración de la Línea 4 del Metrobús, con el ramal al aeropuerto | 1 de abril de 2012 | Externa | `wikipedia_metrobus_l4` | `estaciones_sin_anio.csv` |
| Estaciones renombradas de la Línea 4 | Puente de Alvarado → México Tenochtitlan (2021); Expo Reforma → Defensoría Pública (2021); Plaza San Juan → Mercados San Juan (2020) | Externa | `expansion2021tenochtitlan`, `quadratin2021defensoria`, `wikipedia_metrobus_l4` | `estaciones_sin_anio.csv` |
| Inauguración de la Línea 1 y de la Línea 5 del Metrobús | 19 de junio de 2005 (desde Indios Verdes); 5 de noviembre de 2013 (con Archivo General de la Nación) | Externa | `wikipedia_metrobus_l1`, `wikipedia_metrobus_l5` | `estaciones_sin_anio.csv` |
| Cierre del tramo poniente de la Línea 1 del Metro (modernización) | Cerró el 9 de noviembre de 2023; el 23 de abril de 2025 Juanacatlán, Tacubaya y Observatorio «permanecen sin servicio»; el tramo Observatorio–Juanacatlán reabrió el 16 de noviembre de 2025 | Externa | `wikipedia_metro_l1`, `proceso2025l1`, `poresto2025l1` | `cierres_temporales.csv` |
| Reapertura completa de la Línea 12 del Metro | 30 de enero de 2024 (Tezonco–Tláhuac, la última etapa); la ampliación a Observatorio seguía en construcción | Externa | `wikipedia_metro_l12` | `movilidad.py` (no hay cierre en 2025) |
| Umbrales del criterio N2 | 0.598 (t\* con r = 15% real) y 0.697 (t\* con n = 3 años, expresado a 5 años) | Propia (`finanzas.umbrales_n2`) | `inegi_ce2019` y los rangos de D3 y D4 | `preregistro.md` §1; D18 |
| Efecto mínimo detectable de N1 | 14.4 puntos con un test de 669 cafeterías (20% de A), 80% de poder y α = 0.05 unilateral (16.2 con la prueba bilateral anterior); poder de 0.53 para la meta de 10 puntos | Propia (fórmula binomial con p = 0.5) | — | `01_negocio.ipynb` §7; `preregistro.md` §2 |
| Costo de abrir una cafetería | De $120,000 a $600,000 según el formato; con mesas, de $300,000 a $450,000 | Externa, comercial: solo como referencia | `viadas2026cafeteria` | `01_negocio.ipynb` §8 |
| Costo de abrir una cafetería pequeña | De $400,000 a $800,000 | Externa, comercial: solo como referencia | `modelosplan2025cafeteria` | `01_negocio.ipynb` §8 |
| AGEB urbanas en la CDMX | 2,433 | Propia | `inegi_cpv2020_ageb` | Propuesta §2 |
| Hexágonos H3 | Resolución 9: 0.1053 km² y arista de 200.8 m; resolución 8: 0.7373 km² y arista de 531.4 m | Externa | `h3_restable` | D5 |
| Ancho de un hexágono de resolución 9 | 348–402 m (√3 y 2 veces la arista); radio equivalente de 183 m | Propia | `h3_restable` | D5; propuesta §7.1 |
| Distancia caminada en 5 minutos | 382–439 m | Propia | `bohannon1997` (velocidad cómoda de 1.27 a 1.46 m/s) | D5; bitácora |
| Distorsión al medir distancias en grados | 1.8% a 10.8° N; 5.7% a 19.4° N | Propia (1 − cos de la latitud) | — | Propuesta §2 |
| R² y pesos del paper | R² = 0.9906; POI 41.6% y densidad 26.2% | Externa | `nguyen2025`, pp. 169–171 | Propuesta §2 |
| Pesos AHP recalculados | 41.9 / 26.3 / 16.0 / 9.7 / 6.2 | Propia | Con la Tabla I de `nguyen2025` | B2a |
| Ediciones del DENUE de la CDMX | 26, de 2010 a 11/2026 | Externa | `inegi_descarga_masiva` | §4.1 |
| Edición 11/2020 actualizada con los CE 2019 definitivos | Texto de sus metadatos | Externa | `inegi_denue_2020_11` | D8 |
| Definición de `fecha_alta` | "Fecha en la que la unidad económica se integró al DENUE y al RENEM" | Externa | `inegi_denue_2020_11` (diccionario de datos) | §9.3; propuesta §3.6 |
| Entrantes, cierre, conservación del `id`, desplazamientos y cambio de nombre | Ver `PLAN.md` §4.2 | Propia | Ediciones del DENUE (`inegi_denue_*`) | §4.2; bitácora |
| Metrobús Línea 7 | Empezó a operar, parcialmente, el 2018-02-28 | Externa | `chilango2018l7` | §6.3; propuesta §4.1 |
| Metrobús Línea 5, ampliación hasta Preparatoria 1 | 2021-05-03 | Externa | `eluniversal2021l5` | §5.4 y §6.3; propuesta §4.1 |
| Metrobús Línea 5, tramo San Lázaro–Las Bombas | 2020 (el día exacto no tiene fuente verificada; no hace falta, porque es posterior al t0 de las dos cohortes y anterior al del mapa) | Externa, con el `AÑO` de SEMOVI | `semovi_metrobus` | §6.3 |
| Metro Línea 12 | Cierre el 2021-05-03; tramo subterráneo reabierto el 2023-01-15; tramo elevado el 2024-01-30 | Externa | `paredes2023l12`, `nmas2024l12` | §6.3 |
| Cohorte A del Gate 0 | 3,345 entrantes independientes; r\* = 120 m; cierre de 54.9% con la etiqueta elegida (`y_id`) y de 52.4% con `y_enlace_rs` | Propia | `inegi_denue_2015`, `inegi_denue_2020_11`, `inegi_denue_2025_05` | `PLAN.md` §7; `reports/tablas/gate0_*.csv` |
| Definición de dato personal | "Cualquier información concerniente a una persona identificada o identificable" | Externa | `lfpdppp2025`, art. 2, fr. V. El art. 9, fr. II, exime del consentimiento a los datos que figuran en fuentes de acceso público | §1.4.4; propuesta §6.6 |
| Prohibición de descargas masivas de Google Maps | — | Externa | `google_terminos_maps`, art. 2 | §7.4; propuesta §9 |
| GitHub Pages en repositorio privado | Requiere Pro, Team o Enterprise; Pro es gratis para estudiantes | Externa | `github_pages`, `github_student_pack` | P1 |
| Nombre de la clase 722515 | "Cafeterías, fuentes de sodas, neverías, refresquerías y similares" | Externa | `inegi_scian2023` | Propuesta §3.2 |
| Definición de la CLEE | Clave única que el INEGI asigna a cada unidad económica | Externa | `nt_renem2019` | Propuesta §3.3 |
| Muerte de negocios en servicios privados no financieros, nacional | 32.19% en 49 meses (2019–2023); llevado a tasa anual, 9.1% | Externa; la tasa anual es propia (riesgo constante) | `inegi_edn2023` | `06_evaluacion` §11; reporte §2.4 |
| Muerte de negocios en la CDMX durante la pandemia | 23.9% de los formales y 32.3% de los informales en 27 meses (2019–2021) | Externa | `inegi_edn2021` | `06_evaluacion` §11 |
| Esperanza de vida al nacer de un negocio de servicios | 8.0 años | Externa | `inegi_evn2015` | `06_evaluacion` §11 |
| Afluencia del Metro en 2019 | 1,655,049,615 entradas; la suma de las estaciones da lo mismo | Externa, comprobada | `stc_afluencia_2019` | D25; `afluencia_metro_anual.csv` |
| La clase 722515 tiene el mismo contenido en el SCIAN 2013, 2018 y 2023 | No aparece entre las clases que cambiaron | Externa | `inegi_scian2018_2013`, `inegi_scian2023_2018` | `PLAN.md` §6.3; `03_eda_calidad` §1.1 |

### 2.1 Software (versiones fijadas en `uv.lock`, 2026-12-08)

En el texto se cita el artículo del paquete, si lo tiene, y se dice la versión. Por ejemplo: "scikit-learn 1.9.1 [@pedregosa2011sklearn]". Al actualizar `uv.lock` se actualiza esta tabla.

| Paquete | Versión | Cita |
|---|---|---|
| numpy | 2.5.5 | `harris2020numpy` |
| pandas | 3.1.2 | `mckinney2010pandas` |
| matplotlib | 3.11.2 | `hunter2007matplotlib` |
| scikit-learn | 1.9.1 | `pedregosa2011sklearn` |
| XGBoost | 3.4.1 | `chen2016xgboost` |
| LightGBM | 4.7.0 | `ke2017lightgbm` |
| Optuna | 5.1.0 | `akiba2019optuna` |
| SHAP | 0.54.1 | `lundberg2017shap` |
| geopandas | 1.2.1 | `geopandas2026` |
| h3 | 4.5.1 | `h3py2026` (y `h3_restable` para las áreas) |
| folium | 1.0.0 | `folium2026` |
| RapidFuzz | 3.14.7 | `rapidfuzz2026` |

## 3. Referencias (APA 7)

Lista generada desde `referencias.bib` con `estilos/listar_referencias.py`. Solo el reporte y la propuesta incluyen únicamente las obras que citan; aquí aparecen todas.

<!-- REFERENCIAS:INICIO -->
<!-- Generado por estilos/listar_referencias.py: no editar a mano. -->

Akiba, T., Sano, S., Yanase, T., Ohta, T., & Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining*, 2623–2631. <https://doi.org/10.1145/3292500.3330701>

Anthropic. (2026). *Claude* (Versión Opus 5.5) \[Modelo de lenguaje grande\]. <https://claude.ai>

Banco de México. (2026a). *Encuesta sobre las expectativas de los especialistas en economía del sector privado: noviembre de 2026*. Banco de México. <https://www.banxico.org.mx/publicaciones-y-prensa/encuestas-sobre-las-expectativas-de-los-especialis/%7BB513CE17-CDAB-AF7A-F415-24AE1870D2FA%7D.pdf>

Banco de México. (2026b, 8 de diciembre). *Tasas de interés en el mercado de valores: resultados de la última subasta de valores gubernamentales*. <https://www.banxico.org.mx/tipcamb/llenarTasasInteresAction.do?idioma=sp>

Bergstra, J. S., Bardenet, R., Bengio, Y., & Kégl, B. (2011). Algorithms for hyper-parameter optimization. *Advances in Neural Information Processing Systems 24 (NIPS 2011)*. <https://papers.nips.cc/paper_files/paper/2011/hash/86e8f7ab32cfd12577bc2619bc635690-Abstract.html>

Bohannon, R. W. (1997). Comfortable and maximum walking speed of adults aged 20–79 years: Reference values and determinants. *Age and Ageing*, *26*(1), 15–19. <https://doi.org/10.1093/ageing/26.1.15>

Breiman, L. (2001). Random forests. *Machine Learning*, *45*(1), 5–32. <https://doi.org/10.1023/A:1010933404324>

Caballero Ramírez, S. (2026). *Minería de datos* \[Notas del curso\]. Instituto Tecnológico Autónomo de México. <https://nasaul.github.io/mineria_datos/>

Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS.

Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, 785–794. <https://doi.org/10.1145/2939672.2939785>

Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W., & Robins, J. (2018). Double/debiased machine learning for treatment and structural parameters. *The Econometrics Journal*, *21*(1), C1–C68. <https://doi.org/10.1111/ectj.12097>

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, *20*(1), 37–46. <https://doi.org/10.1177/001316446002000104>

Colaboradores de Wikipedia. (s. f.-a). *Línea 1 del Metro de la Ciudad de México*. Recuperado el 9 de diciembre de 2026, de <https://es.wikipedia.org/wiki/L%C3%ADnea_1_del_Metro_de_la_Ciudad_de_M%C3%A9xico>

Colaboradores de Wikipedia. (s. f.-b). *Línea 1 del Metrobús de la Ciudad de México*. Recuperado el 9 de diciembre de 2026, de <https://es.wikipedia.org/wiki/L%C3%ADnea_1_del_Metrob%C3%BAs_de_la_Ciudad_de_M%C3%A9xico>

Colaboradores de Wikipedia. (s. f.-c). *Línea 12 del Metro de la Ciudad de México*. Recuperado el 9 de diciembre de 2026, de <https://es.wikipedia.org/wiki/L%C3%ADnea_12_del_Metro_de_la_Ciudad_de_M%C3%A9xico>

Colaboradores de Wikipedia. (s. f.-d). *Línea 4 del Metrobús de la Ciudad de México*. Recuperado el 9 de diciembre de 2026, de <https://es.wikipedia.org/wiki/L%C3%ADnea_4_del_Metrob%C3%BAs_de_la_Ciudad_de_M%C3%A9xico>

Colaboradores de Wikipedia. (s. f.-e). *Línea 5 del Metrobús de la Ciudad de México*. Recuperado el 9 de diciembre de 2026, de <https://es.wikipedia.org/wiki/L%C3%ADnea_5_del_Metrob%C3%BAs_de_la_Ciudad_de_M%C3%A9xico>

Damodaran, A. (2026, 5 de enero). *Country default spreads and risk premiums*. NYU Stern School of Business. <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html>

Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, *PAMI-1*(2), 224–227. <https://doi.org/10.1109/TPAMI.1979.4766909>

Efron, B., & Tibshirani, R. J. (1994). *An introduction to the bootstrap*. Chapman and Hall/CRC. <https://doi.org/10.1201/9780429246593>

Expansión Política. (2021). Sheinbaum renombra Puente de Alvarado, cambia a Calzada México-Tenochtitlan. *Expansión Política*. <https://politica.expansion.mx/cdmx/2021/08/19/sheinbaum-renombra-puente-de-alvarado-cambia-a-calzada-mexico-tenochtitlan>

*geopandas* (Versión 1.2.1). (2026). \[Software\]. <https://pypi.org/project/geopandas/1.2.1/>

GitHub. (s. f.-a). *GitHub Student Developer Pack*. Recuperado el 8 de diciembre de 2026, de <https://education.github.com/pack>

GitHub. (s. f.-b). *What is GitHub Pages?* Recuperado el 8 de diciembre de 2026, de <https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages>

Goodchild, M. F., & Lam, N. S.-N. (1980). Areal interpolation: A variant of the traditional spatial problem. *Geo-Processing*, *1*, 297–312.

Google. (s. f.). *Condiciones del servicio adicionales de Google Maps o Google Earth*. Recuperado el 8 de diciembre de 2026, de <https://www.google.com/intl/es-419_mx/help/terms_maps/>

Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. *Proceedings of the 34th International Conference on Machine Learning, Proceedings of Machine Learning Research*, *70*, 1321–1330. <https://proceedings.mlr.press/v70/guo17a.html>

H3. (s. f.). *Tables of cell statistics across resolutions*. Recuperado el 8 de diciembre de 2026, de <https://h3geo.org/docs/core-library/restable/>

*h3: Python bindings for H3* (Versión 4.5.1). (2026). \[Software\]. <https://pypi.org/project/h3/4.5.1/>

Harris, C. R., Millman, K. J., Walt, S. J. van der, Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., Kerkwijk, M. H. van, Brett, M., Haldane, A., Río, J. F. del, Wiebe, M., Peterson, P., … Oliphant, T. E. (2020). Array programming with NumPy. *Nature*, *585*(7825), 357–362. <https://doi.org/10.1038/s41586-020-2649-2>

Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The elements of statistical learning* (2a ed.). Springer. <https://doi.org/10.1007/978-0-387-84858-7>

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, *9*(3), 90–95. <https://doi.org/10.1109/MCSE.2007.55>

INEGI. (s. f.-a). *Descarga masiva*. Recuperado el 8 de diciembre de 2026, de <https://www.inegi.org.mx/app/descarga/?ti=6>

INEGI. (s. f.-b). *Estudio sobre la Demografía de los Negocios 2020: primer conjunto de resultados*. Instituto Nacional de Estadística y Geografía. Recuperado el 8 de diciembre de 2026, de <https://www.inegi.org.mx/contenidos/programas/dn/2020/doc/EDN2020Pres.pdf>

INEGI. (s. f.-c). *Marco Geoestadístico, Censo de Población y Vivienda 2020: Ciudad de México* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. Recuperado el 8 de diciembre de 2026, de <https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/marcogeo/889463807469/09_ciudaddemexico.zip>

INEGI. (s. f.-d). *Simulador de la esperanza de vida de los negocios en México*. Recuperado el 8 de diciembre de 2026, de <https://www.inegi.org.mx/temas/simuladorevnm/>

INEGI. (s. f.-e). *Términos de libre uso de la información del INEGI*. Recuperado el 8 de diciembre de 2026, de <https://www.inegi.org.mx/inegi/terminos.html>

INEGI. (2010). *Directorio Estadístico Nacional de Unidades Económicas (DENUE), edición 2010: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2010/denue_09_2010_csv.zip>

INEGI. (2013a). *Principales resultados por AGEB y manzana urbana del Censo de Población y Vivienda 2010: Distrito Federal* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/programas/ccpv/2010/datosabiertos/ageb_y_manzana/resageburb_09_2010_csv.zip>

INEGI. (2013b). *Sistema de Clasificación Industrial de América del Norte, México 2013, SCIAN México 2013-Sistema de Clasificación Industrial de América del Norte, México 2007, SCIAN México 2007*. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/app/scian/tablaxi.pdf>

INEGI. (2015a). *Directorio Estadístico Nacional de Unidades Económicas (DENUE), edición 2015: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2015/denue_09_25022015_csv.zip>

INEGI. (2015b). *Esperanza de vida de los negocios* \[Boletín de prensa 087/15\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2015/especiales/especiales2015_02_38.pdf>

INEGI. (2018). *Sistema de Clasificación Industrial de América del Norte, México 2018, SCIAN México 2018-Sistema de Clasificación Industrial de América del Norte, México 2013, SCIAN México 2013*. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/app/scian/tablaxiii.pdf>

INEGI. (2019a). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) 11_2019: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2019_11/denue_09_1119_csv.zip>

INEGI. (2019b). *Índice Nacional de Precios al Consumidor: diciembre de 2018* \[Comunicado de prensa 004/19\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2019/inpc_2q/inpc_2q2019_01.pdf>

INEGI. (2020a). *Censos Económicos 2019. Información quinquenal, resultados definitivos, cifras definitivas: Ciudad de México* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/programas/ce/2019/Datosabiertos/ce2019_cdmx_csv.zip>

INEGI. (2020b). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) 04_2020: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2020_04/denue_09_0420_csv.zip>

INEGI. (2020c). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) 11_2020: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2020_11/denue_09_1120_csv.zip>

INEGI. (2021). *Principales resultados por AGEB y manzana urbana del Censo de Población y Vivienda 2020. Datos oportunos: Ciudad de México* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/ageb_manzana/ageb_mza_urbana_09_cpv2020_csv.zip>

INEGI. (2022). *Estudio sobre la Demografía de los Negocios 2021: segundo conjunto de resultados*. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/programas/dn/2021/doc/EDN2021_Pres2.pdf>

INEGI. (2023a). *Cuestionario único del Estudio sobre la Demografía de los Negocios, 2023*. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/programas/dn/2023/doc/EDN2023Cuest.pdf>

INEGI. (2023b). *Estructura del Sistema de Clasificación Industrial de América del Norte, México SCIAN 2023*. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/app/scian/estructura2023.pdf>

INEGI. (2023c). *Tablas comparativas: SCIAN México 2023 – SCIAN México 2018*. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/app/scian/tablaxv.pdf>

INEGI. (2024a). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) 11_2024: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2024_11/denue_09_1124_csv.zip>

INEGI. (2024b). *Estudio sobre la Demografía de los Negocios (EDN) 2023* \[Comunicado de prensa número 68/24\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2024/EDN/EDN2023.pdf>

INEGI. (2025a). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) 05_2025: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2025_05/denue_09_0525_csv.zip>

INEGI. (2025b). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) Interactivo 05/2025* \[Comunicado de prensa 61/25\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/denue/denue2025_05.pdf>

INEGI. (2025c). *Índice Nacional de Precios al Consumidor (INPC): diciembre de 2024* \[Boletín de indicador 7/25\]. Instituto Nacional de Estadística y Geografía. <https://inegi.org.mx/contenidos/saladeprensa/boletines/2025/inpc/inpc_2q2025_01.pdf>

INEGI. (2025d). *Sistema Automatizado de Información Censal (SAIC). Censos Económicos 2024: documento metodológico*. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/app/saic/saic_historico_metodologico_ce2024.pdf>

INEGI. (2026a). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) 05_2026: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/2026_05/denue_09_0526_csv.zip>

INEGI. (2026b). *Directorio Estadístico Nacional de Unidades Económicas (DENUE) 11_2026: entidad 09* \[Conjunto de datos\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/masiva/denue/denue_09_csv.zip>

INEGI. (2026c). *Directorio Estadístico Nacional de Unidades Económicas: ¿qué es el DENUE?* Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/contenidos/app/denue/doc/que_es_el_denue.pdf>

INEGI. (2026d). *Índice Nacional de Precios al Consumidor (INPC). Índice general, mensual, base segunda quincena de julio de 2018 = 100* \[Serie de tiempo\]. Instituto Nacional de Estadística y Geografía. <https://www.inegi.org.mx/servicios/api_indicadores.html>

James, G., Witten, D., Hastie, T., Tibshirani, R., & Taylor, J. (2023). *An introduction to statistical learning: With applications in Python*. Springer. <https://doi.org/10.1007/978-3-031-38747-0>

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems 30 (NIPS 2017)*. <https://papers.nips.cc/paper_files/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html>

La cancelación, a partir de hoy y por seis meses, informa el director del STC. (2014). *La Jornada*. <https://www.jornada.com.mx/2014/03/12/capital/032n1cap>

La Línea 12 reabre todas sus estaciones tras 20 meses. (2015). *Expansión*. <https://expansion.mx/economia/2015/11/28/la-linea-12-reabre-todas-sus-estaciones-tras-20-meses>

La Redacción. (2025). Sheinbaum y Brugada reabren cuatro estaciones de la Línea 1 del Metro. *Proceso*. <https://www.proceso.com.mx/nacional/2025/4/23/sheinbaum-brugada-reabren-cuatro-estaciones-de-la-linea-del-metro-349968.html>

Ley Federal de Protección de Datos Personales en Posesión de los Particulares (2025). <https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf>

Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence*, *2*(1), 56–67. <https://doi.org/10.1038/s42256-019-0138-9>

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems 30 (NIPS 2017)*. <https://papers.nips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html>

McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. <https://doi.org/10.25080/Majora-92bf1922-00a>

Meyer, H., & Pebesma, E. (2021). Predicting into unknown space? Estimating the area of applicability of spatial prediction models. *Methods in Ecology and Evolution*, *12*(9), 1620–1633. <https://doi.org/10.1111/2041-210X.13650>

Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., & Gebru, T. (2019). Model cards for model reporting. *Proceedings of the Conference on Fairness, Accountability, and Transparency*, 220–229. <https://doi.org/10.1145/3287560.3287596>

ModelosDePlanDeNegocios. (2025, 14 de agosto). *¿Cuánto cuesta poner una cafetería en México?* <https://modelosdeplandenegocios.com/blogs/news/cuanto-cuesta-poner-cafeteria-mexico>

Nguyen, H.-K., Nguyen, T. T. D., Pham, P., & Nguyen, L. T. T. (2025). Location recommendation system for opening a new coffee shop. *2025 RIVF International Conference on Computing and Communication Technologies (RIVF)*, 167–172. <https://doi.org/10.1109/RIVF68649.2025.11365191>

Niculescu-Mizil, A., & Caruana, R. (2005). Predicting good probabilities with supervised learning. *Proceedings of the 22nd International Conference on Machine Learning (ICML ’05)*, 625–632. <https://doi.org/10.1145/1102351.1102430>

Norma Técnica para la incorporación y actualización de información en el Registro Estadístico de Negocios de México (2019). <https://www.snieg.mx/Documentos/Normatividad/Vigente/nt_renem.pdf>

Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *Proceedings of the National Academy of Sciences*, *115*(11), 2600–2606. <https://doi.org/10.1073/pnas.1708274114>

OpenStreetMap Foundation. (s. f.). *Copyright and license*. Recuperado el 8 de diciembre de 2026, de <https://www.openstreetmap.org/copyright>

Pakdaman Naeini, M., Cooper, G., & Hauskrecht, M. (2015). Obtaining well calibrated probabilities using Bayesian binning. *Proceedings of the AAAI Conference on Artificial Intelligence*, *29*. <https://doi.org/10.1609/aaai.v29i1.9602>

Paredes, A. (2023). Reabre la Línea 12: usuarios vuelven a usar las 9 estaciones del tramo subterráneo. *El Universal*. <https://www.eluniversal.com.mx/nacion/reabre-la-linea-12-usuarios-vuelven-usar-las-9-estaciones-del-tramo-subterraneo/>

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, *12*(85), 2825–2830. <https://jmlr.org/papers/v12/pedregosa11a.html>

Quadratín. (2021). Renombran estación de Metrobús como Defensoría Pública. *Quadratín México*. <https://mexico.quadratin.com.mx/renombran-estacion-de-metrobus-como-defensoria-publica/>

*RapidFuzz* (Versión 3.14.7). (2026). \[Software\]. <https://pypi.org/project/rapidfuzz/3.14.7/>

Redacción Chilango. (2018). Ya puedes usar la Línea 7 del Metrobús (parcialmente). *Chilango*. <https://www.chilango.com/ciudad/arranca-la-linea-7-del-metrobus/>

Redacción El Universal. (2021). Metrobús. Ampliación de línea 5 dará servicio hasta Prepa 1, a partir del lunes. *El Universal*. <https://www.eluniversal.com.mx/metropoli/metrobus-ampliacion-de-linea-5-dara-servicio-hasta-prepa-1-partir-del-lunes/>

Redacción N+. (2024). Reabren tramo elevado de Línea 12 del Metro tras casi 3 años cerrado. *N+*. <https://www.nmas.com.mx/ciudad-de-mexico/linea-12-metro-reapertura-tramo-elevado-empieza-funcionar-hoy-30-de-enero-2024/>

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., & Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, *40*(8), 913–929. <https://doi.org/10.1111/ecog.02881>

Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, *20*, 53–65. <https://doi.org/10.1016/0377-0427(87)90125-7>

Secretaría de Movilidad de la Ciudad de México. (2026a). *Afluencia diaria del Metro CDMX* \[Conjunto de datos\]. Portal de Datos Abiertos de la Ciudad de México. <https://datos.cdmx.gob.mx/dataset/afluencia-diaria-del-metro-cdmx>

Secretaría de Movilidad de la Ciudad de México. (2026b). *Ubicación de líneas y estaciones del Metrobús* \[Conjunto de datos\]. Portal de Datos Abiertos de la Ciudad de México. <https://datos.cdmx.gob.mx/dataset/geolocalizacion-metrobus>

Secretaría de Movilidad de la Ciudad de México. (2026c). *Ubicación de líneas y estaciones del Sistema de Transporte Colectivo Metro* \[Conjunto de datos\]. Portal de Datos Abiertos de la Ciudad de México. <https://datos.cdmx.gob.mx/dataset/lineas-y-estaciones-del-metro>

Simpson, E. H. (1951). The interpretation of interaction in contingency tables. *Journal of the Royal Statistical Society: Series B (Methodological)*, *13*(2), 238–241. <https://doi.org/10.1111/j.2517-6161.1951.tb00088.x>

Sistema de Transporte Colectivo. (s. f.-a). *Afluencia de estación por línea 2014*. Sistema de Transporte Colectivo Metro. Recuperado el 10 de diciembre de 2026, de <https://metro.cdmx.gob.mx/afluencia-de-estacion-por-linea-2014>

Sistema de Transporte Colectivo. (s. f.-b). *Afluencia de estación por línea 2019*. Sistema de Transporte Colectivo Metro. Recuperado el 10 de diciembre de 2026, de <https://metro.cdmx.gob.mx/afluencia-de-estacion-por-linea-2019>

Story, R. (2026). *folium* (Versión 1.0.0) \[Software\]. <https://pypi.org/project/folium/1.0.0/>

Vega, E. (2025). Reabren en su totalidad la nueva Línea 1 del Metro en CDMX, tras más de tres años de remodelaciones. *Por Esto*. <https://www.poresto.com/mexico/sucesos/2025/11/16/reabren-en-su-totalidad-la-nueva-linea-1-del-metro-en-cdmx-tras-mas-de-tres-anos-de-remodelaciones.html>

Viadas, V. (2026, 1 de agosto). *Cuánto cuesta abrir una cafetería en México en 2026: desglose real por escenario*. American Industrial Magazine, Editorial Viadas. <https://www.americanindustrialmagazine.com/blogs/negocios/cuanto-cuesta-abrir-una-cafeteria-en-mexico-2026-desglose>

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, *22*(158), 209–212. <https://doi.org/10.1080/01621459.1927.10502953>

Yurdakul, B. (2018). *Statistical properties of population stability index* \[Tesis doctoral, Western Michigan University\]. <https://scholarworks.wmich.edu/dissertations/3208/>

Zadrozny, B., & Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. *Proceedings of the Eighth ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, 694–699. <https://doi.org/10.1145/775047.775151>

<!-- REFERENCIAS:FIN -->

## 4. Correcciones encontradas al verificar (2026-12-08)

1. **La Línea 7 del Metrobús no abrió en 2021:** empezó a operar el 28 de febrero de 2018. Ya se corrigió en `PLAN.md` y en la propuesta. El ejemplo de fuga para la cohorte A es ahora la ampliación de la Línea 5 (2021-05-03); la Línea 7 sigue siendo un ejemplo válido para la cohorte B, cuyo t0 es 2014.
2. **El nombre de la norma de la CLEE estaba mal.** Es la "Norma Técnica para la incorporación y actualización de información en el Registro Estadístico de Negocios de México" (DOF 27/08/2019). Ya se corrigió en la propuesta.
3. **La prima de "unos 5 puntos" de la tasa del 8% real no tenía fuente.** Con insumos citados, la tasa da entre 9.6% y 10.4% real:
    - tasa real libre de riesgo de 2.9% (Cetes deflactados) a 3.7% (Udibono a 3 años);
    - más la prima de riesgo de capital para México de 6.69% (Damodaran).

    El equipo decidió el 2026-12-08 usar **10% real** (D4 de `PLAN.md`). Con eso, t\* sube de 0.50 a **0.53**, por encima de la supervivencia base (0.51 en ese cálculo preliminar; 0.451 con la etiqueta final): en promedio, abrir en un punto al azar no conviene, y el valor del modelo es encontrar los puntos que sí.
4. Dos fuentes de la lista anterior de la propuesta se reemplazaron por las primarias:
    - **CentroGeo** (metadatos del DENUE 01/2016): no se pudo abrir, así que la definición de `fecha_alta` se toma del diccionario de datos del propio DENUE.
    - **Catálogos de antecedentes del RNM:** la actualización con los CE 2019 se toma de los metadatos de la edición 11/2020.

## 5. Lo que se resolvió y lo que queda dicho

- [x] Versiones del software tomadas de `uv.lock` (sección 2.1), con entradas nuevas para geopandas, h3, folium y RapidFuzz (2026-12-08).
- [x] Marco Geoestadístico: versión confirmada en su `léeme.txt` y citado como `inegi_marco_geo_2020` (2026-12-08).
- [x] **Fechas de las líneas** (2026-12-10):
    - el código usa el `AÑO` del archivo oficial de SEMOVI. Solo las 20 estaciones que no lo traen y los cierres temporales se apoyan en prensa y Wikipedia, citadas una por una;
    - el día exacto de 2020 en que abrió el tramo de la Línea 5 no tiene fuente verificada. No cambia ningún resultado;
    - las estaciones de cada tramo: *resuelto el 2026-12-09 con el `AÑO` del archivo de SEMOVI, `estaciones_sin_anio.csv` y `cierres_temporales.csv`, con fuentes; `aperturas_estaciones.csv` queda como borrador*;
    - los Censos Económicos 2024 no se usaron (D19).
- [x] Decidir la tasa base: 10% real (2026-12-08). Ya están actualizados D4, la §4.3, la §8.2, la prueba `FA(10%, 5)` de la §5.4 y la propuesta.
- [x] **Fase 1:** boletín 087/15 del INEGI (supervivencia del primer año) y dos referencias comerciales del costo de abrir una cafetería, verificadas el 2026-12-08. Las comerciales solo se usan como comparación de cordura.
- [x] **Fase 8:** el reporte se genera con `just pdf --final`, sin advertencias de citas, y los 107 enlaces del repositorio se comprobaron (2026-12-10). Algunas editoriales bloquean a los programas (error 403); sus DOI se resolvieron al agregarlos.

**Logo del ITAM** (`reports/recursos/`, en la portada del reporte y de la presentación): versión vectorial de Wikimedia Commons, *File:Logo del ITAM.svg*, en dominio público por derechos de autor. Es una marca registrada del Instituto Tecnológico Autónomo de México y se usa solo para identificar a la institución en un trabajo del curso.
