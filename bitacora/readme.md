# Bitácora del proyecto, en lenguaje natural

Este archivo cuenta, fase por fase y sin jerga, qué hicimos, por qué y qué aportó. Es el borrador del `README.md` final: cuando lo escribamos (Fase 8), cada entrada de aquí debe tener su lugar allá.

**Reglas:**

- Al cerrar cada fase se agrega una entrada al final, con la plantilla de la sección 1.3 de `PLAN.md`.
- Se escribe para alguien que no estudió minería de datos.
- Las entradas anteriores no se reescriben. Si algo cambió, se agrega una nota fechada.

---

## Antes de empezar: la propuesta y la verificación de los datos (2026-12-07 a 2026-12-08)

**En una frase:** definimos qué problema vamos a resolver y comprobamos que los datos públicos para resolverlo de verdad existen.

**Qué hicimos:**

- Escribimos la propuesta del proyecto. La primera versión se revisó contra todos los requisitos del profesor y contra un artículo académico que ya intentó resolver un problema parecido, y así salió una segunda versión más rigurosa.
- Leímos completo ese artículo. Su "éxito" consiste en parecerse a donde ya se instalan las grandes cadenas, no en sobrevivir. Por eso decidimos medir algo distinto: si las cafeterías nuevas siguen abiertas cinco años después.
- Encontramos en el portal del INEGI las 26 versiones publicadas del directorio de negocios de la Ciudad de México, de 2010 a noviembre de 2026, y descargamos las que vamos a usar.
- Revisamos si se puede seguir a un mismo negocio de una versión a otra. Se puede, porque cada negocio conserva su número de identificación, salvo en la versión de 2010, que no lo trae.
- Verificamos que existen las demás fuentes: el Censo de Población por zona, las estaciones del Metro y del Metrobús, y los Censos Económicos, que dicen cuánto vende y cuánto gasta una cafetería típica.
- Escribimos el plan completo del proyecto (`PLAN.md`) y le pedimos a un revisor independiente que lo revisara de principio a fin. Corregimos los 43 puntos que encontró.

**Por qué lo hicimos:** antes de construir cualquier modelo había que asegurarse de que la pregunta se puede contestar con datos reales. Si no hubiera forma de saber qué cafeterías cerraron, el proyecto no tendría sentido.

**Qué encontramos** (`PLAN.md`, secciones 4.2 y 4.3):

- **Muchas cafeterías nuevas.** Entre las versiones de 2015 y 2020 del directorio (es decir, entre los censos de 2014 y 2019) aparecieron unas 3,100 cafeterías independientes nuevas que seguían abiertas en 2019. El mínimo que nos pusimos para que el estudio valga la pena era 1,000.
    - En la estadística oficial, "cafetería" incluye también neverías, juguerías y fuentes de sodas. Solo 4 de cada 10 son cafeterías en sentido estricto.
- **La mitad no llegó a 2025.** Cerca de la mitad de esas cafeterías nuevas ya no aparecía en 2025.
    - Entre 2020 y 2025 siguieron abiertas el 69% de las que ya existían en 2015, contra el 51% de las nuevas.
    - Abrir un negocio nuevo es arriesgado, y esa es justo la decisión que queremos ayudar a tomar.
- **El número de identificación es estable.** Casi ningún negocio "desaparece" solo por cambiar de número.
    - Pero de los negocios que conservan su número, 4 de cada 10 aparecen con otro nombre. Puede ser una corrección o un negocio distinto en el mismo local, y lo vamos a revisar a mano.
- **Lo que gana una cafetería pequeña.** En promedio, una cafetería de 0 a 10 personas vendía unos $890 mil al año en 2018. Después de pagar insumos, renta y sueldos le quedaban unos $245 mil, sin contar el trabajo del propio dueño.
    - Si a eso le restamos lo que valdría el trabajo del dueño y su familia, apenas alcanza para recuperar lo que cuesta abrir.
    - Dicho de otro modo: en promedio, abrir es casi una apuesta pareja. La diferencia la hace elegir bien el lugar, y eso es lo que el proyecto quiere medir.

**Qué le aporta al proyecto:** sabemos que, con datos, podemos saber qué cafeterías siguieron abiertas y cuáles cerraron, que es justo lo que el modelo va a aprender a predecir. Y hay suficientes casos para entrenarlo y evaluarlo con honestidad.

**Cómo ayuda al cliente:** quien quiera abrir una cafetería va a recibir una recomendación basada en lo que de verdad les pasó a miles de cafeterías parecidas, no en intuiciones.

**Decisiones que tomamos y por qué:**

- El cliente es una persona que invierte en su propia cafetería pequeña. El 97% de las cafeterías de la ciudad tienen 10 personas o menos.
- Medimos cinco años porque es lo que separa un Censo Económico del siguiente.
- El mapa usará hexágonos de unos 350 metros de ancho, más o menos lo que una persona camina en cinco minutos.
- El mapa usará la versión de 2025 del directorio y no la de 2026. Las versiones intermedias casi no borran a los negocios pequeños que cerraron, y contaríamos como competencia a cafeterías que ya no existen.

**Qué salió mal o nos sorprendió:**

- Las versiones de 2015 y 2010 no estaban donde esperábamos en el portal del INEGI. Hubo que encontrarlas en la lista completa de archivos que publica el propio portal.
- La versión de 2010 no trae número de identificación, y muchos nombres repetidos son genéricos ("jugos y licuados") y no cadenas.
- Todavía no encontramos los Censos Económicos 2024 con el detalle que necesitamos. Si no aparecen, usaremos los de 2019 actualizados por inflación.
- Hay versiones de 2026 que no conocíamos. Nos sirven para medir cuánto ha cambiado la ciudad y para vigilar el modelo.

**Qué propuso la IA y qué hicimos con eso:**

- La IA propuso el rediseño de la propuesta, encontró las versiones históricas del directorio y escribió el plan.
- Un segundo revisor, también de IA, encontró 43 problemas en el plan, entre ellos cuatro graves; los corregimos todos.
- El equipo decidió el cliente, los niveles del proyecto y que el repositorio lo crea el equipo.

**Dónde está:** `propuesta/` (la propuesta v2 en Markdown y PDF), `PLAN.md` (secciones 3 y 4) y `data/raw/` (los archivos descargados, que no se suben al repositorio).

## Nota: de dónde salen las cifras y cómo citamos (2026-12-08)

**Qué hicimos:** revisamos cada número de la propuesta y del plan que no fuera nuestro y le pusimos su fuente. Las citas siguen el formato APA y se generan solas a partir de una lista única de referencias (`referencias.bib`), así que no se puede citar algo que no esté en la lista.

**De dónde salen las cifras de la entrada anterior:**

- Las cifras de cafeterías que abrieron, cerraron, cambiaron de nombre o se movieron son **cálculos nuestros** con el Directorio Estadístico Nacional de Unidades Económicas (DENUE) del INEGI, ediciones 2010, 2015, 11/2020 y 05/2025.
- Lo que vende y gana una cafetería pequeña, y el 97% de cafeterías con 10 personas o menos, son **cálculos nuestros** con los Censos Económicos 2019 del INEGI.
- El ancho de los hexágonos sale de la tabla oficial del sistema H3. Los cinco minutos caminando salen de un estudio sobre la velocidad normal al caminar (Bohannon, 1997).

**Qué salió mal o nos sorprendió:**

- Habíamos escrito que la Línea 7 del Metrobús abrió en 2021. En realidad empezó a operar el 28 de febrero de 2018. Ya está corregido.
- El nombre de la norma del INEGI que define la clave de cada negocio estaba mal. Ya está corregido.
- La tasa con la que traemos a valor presente las ganancias futuras (8% real) tenía una parte que no venía de ninguna fuente.
    - Con datos de Banxico y de un profesor de finanzas que publica las primas de riesgo de cada país (Damodaran), la tasa sale cerca de 10%.
    - Con 10%, abrir una cafetería en un lugar cualquiera deja de convenir en promedio, y elegir bien el lugar se vuelve todavía más importante.
    - El equipo decidirá cuál usar (decisión pendiente P5).

**Qué propuso la IA y qué hicimos con eso:** la IA buscó y verificó las fuentes, y encontró los dos errores y la tasa sin respaldo. El equipo decide la tasa.

**Dónde está:** `FUENTES.md` (las reglas, el registro de cada cifra y la lista completa de referencias), `referencias.bib` y la sección de referencias de la propuesta.

**Actualización del mismo día (2026-12-08):**

- El equipo eligió la tasa de **10%**.
    - Con eso, una cafetería pequeña necesita al menos 53% de probabilidad de seguir abierta cinco años para que convenga abrirla.
    - En promedio sobreviven 51%. Abrir en un lugar cualquiera deja, en promedio, una pequeña pérdida (unos $15 mil), y elegir bien el lugar es lo que hace la diferencia.
- Ya tenemos repositorio público en GitHub: https://github.com/maip-fred/Proyecto_CafeteriasML
