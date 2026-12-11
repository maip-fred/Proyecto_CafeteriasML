# Ficha técnica del modelo

## 1. Uso previsto

Apoyar a quien piensa abrir una cafetería independiente pequeña en la CDMX: ordena ubicaciones por la probabilidad de que una cafetería nueva siga abierta 5 años después. **No previsto:** decidir sin un estudio de mercado, calificar negocios que no son cafeterías, cadenas, o zonas fuera de soporte; leerlo como causa.

## 2. Datos

Cohorte A: cafeterías independientes fijas (SCIAN 722515) que entraron al DENUE entre 2016 y 2019, con su desenlace a 5 años (etiqueta `y_id`, auditada en el Gate 0). Variables del entorno en t0 (DENUE, Censo 2020, Metro y Metrobús). El mapa usa la información al 2025-05-31.

## 3. Métricas

En el test: 690 cafeterías de zonas que el modelo no vio, abierto una sola vez. Los intervalos son t, con bootstrap por bloques.

- AUC: 0.544 (IC 95%: 0.492 a 0.596)
- Log-loss: 0.692 (IC 95%: 0.675 a 0.710)
- ECE: 0.063 (IC 95%: 0.022 a 0.104)
- Supervivencia del top 10%: 0.652 (IC 95%: 0.445 a 0.859), contra 47.7% en general

**El intervalo del AUC incluye el azar (0.5).** El criterio T0 se cumple con el límite de un solo lado que fijó el preregistro (0.5018), por muy poco: con otras semillas del bootstrap, solo en 64% de los casos.

Fuera del test:

- CV anidada en el entrenamiento: AUC de 0.577 (IC 95%: 0.549 a 0.604).
- Backtest, con otro modelo entrenado solo con cafeterías de 2010 a 2014: AUC de 0.570, con un límite inferior de 0.547.

Criterios del preregistro (mínimo): T0 ✔; N1 ✔; N2 ✔; N3 ✔; T1 ✔; T2 ✘; H5 ✔; T3 ✘; T4 ✔.

## 4. Desempeño por subgrupo

Ver `reports/tablas/etica_escolaridad.csv` y `etica_alcaldia.csv` (notebook `06` §7). En el test, el modelo es pesimista en los quintiles 3 y 5 de escolaridad y en la alcaldía Cuauhtémoc: ahí descarta lugares que sí funcionan.

## 5. Limitaciones

Truncamiento (solo se observan cafeterías que seguían abiertas en 2019), el COVID en la ventana 2019–2024, la clase 722515 mezcla cafeterías con otros negocios, los supuestos financieros (el VE es una cota superior) y SHAP explica el puntaje sin calibrar. T0 se cumple por muy poco, y T2 y T3 no se cumplen: las probabilidades sirven para ordenar los extremos, no como valores exactos. El mapa mide el centro de cada hexágono: un local dentro de un mercado o plaza se evalúa con la ficha y su coordenada exacta. El archivo de estaciones de SEMOVI llega hasta 2023.

## 6. Dominio de aplicabilidad

Una celda sin cafeterías de la cohorte a 1 km, o con alguna de las 10 variables principales fuera del rango p1–p99 de la cohorte, queda fuera de soporte y sin score.

## 7. Modelo evaluado y modelo de despliegue (D14)

Evaluado: M3 (random forest), sin calibrar, entrenado sin el test (SHA-256 `895fc7f37795aefaa1f636863cd815fd42aef2677e75b0ea3dcae40e6a7b8b4e`). Despliegue: los mismos hiperparámetros, reentrenado con toda la cohorte A (3,345 cafeterías; SHA-256 `b246b5a1da05ab878f3070f011c8a737630aeeed07988a4808e155de4ff2743d`).

## 8. Versión, fecha y contacto

Test abierto el 2026-12-10 18:13 (`reports/tablas/registro_test.csv`). Ver los tags `preregistro`, `modelo-congelado` y `test-abierto` del repositorio, y `preregistro.md`. Contacto: los *issues* de https://github.com/maip-fred/Proyecto_CafeteriasML.
