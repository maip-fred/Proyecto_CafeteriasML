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

## Preguntas probables (preparar la respuesta de cada una)

1. ¿Por qué no usar Google Maps?
2. ¿Y si la etiqueta está mal? (auditoría, T4 y robustez entre ediciones)
3. ¿Qué tan bueno es ese AUC?
4. ¿Por qué no redes neuronales?
5. ¿Qué pasó con el COVID?
6. ¿Por qué t\* sale apenas arriba de la tasa base, y qué significa para el cliente?
7. ¿Por qué la ubicación explica tanto (o tan poco)? Lo que más pesa es compartir el punto con otra independiente, casi siempre en un mercado o plaza: sobreviven {{ punto.comparte_superv }} contra {{ punto.resto_superv }} (`06` §6.1). Es asociación, no causa
8. ¿Por qué bloques espaciales y no una partición al azar?
9. ¿Cómo saben que no hay fuga de información?
10. ¿Por qué el intervalo t y no el bootstrap percentil? (la calibración del 05 §0)
11. ¿Qué hace distinto a su modelo del paper?
12. ¿De dónde salen la inversión y la utilidad?
13. ¿Qué pasa si cambian los supuestos financieros? (tornado)
14. ¿Sirve para una cadena?
15. ¿Qué tan seguido hay que reentrenar?
16. ¿Qué pasa en una zona sin cafeterías cerca? (dominio de aplicabilidad)
17. ¿Por qué cinco años?
18. ¿Cómo usaron la IA?
19. ¿El modelo de 2019 habría servido en la pandemia? (el backtest con la cohorte B, preregistrado)
20. ¿Una cadena cerca causa más cierres? (el Double ML, con su placebo y sus límites)
21. ¿Qué harían con más tiempo? (auditar la etiqueta de B y un instrumento para la ubicación de las cadenas)
22. ¿Qué tan reproducible es? (`just reproducir`, el ensayo y el preregistro)
