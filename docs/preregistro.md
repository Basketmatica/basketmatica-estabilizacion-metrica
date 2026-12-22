# Preregistro: ¿cuándo se estabiliza cada métrica en la ACB?

Este documento se commitea **antes** de calcular ningún umbral, fiabilidad ni correlación con los datos de `data/`. El historial de git es la prueba.

## Transparencia: lo que ya se había visto

- **Un análisis previo de la 25/26**, publicado en X el 7 de octubre de 2026 ([«Muestras pequeñas, medidas»](https://x.com/basketmatica/status/2107791283087413412)): correlación entre los primeros N partidos (2, 5, 10 y 20) y el resto de la temporada, en 8 métricas y 115 jugadores. REB%, AST% y USG% pasaban de 0,5 con 2 partidos; eFG% y TS%, entre 10 y 20; el 3P% no pasaba de 0,34 y el TL% quedaba sin conclusión. Esos resultados han influido en la elección de la pregunta. Por eso todo se repite sin la 25/26 como sensibilidad.
- **De las diez temporadas:** solo volúmenes (partidos, minutos, intentos y usos por jugador) y comprobaciones estructurales. El máximo de triples intentados en una temporada es 273.
- **El código** se ha probado con resultados simulados sobre los volúmenes reales y con estadísticas barajadas entre jugadores. No se ha ejecutado con los datos reales.

## Pregunta

¿Cuántos intentos, usos o minutos necesita cada métrica para que las diferencias entre jugadores sean más señal que ruido?

## Datos

- Liga regular ACB, de 2016/17 a 2025/26: diez temporadas, un registro por jugador y partido. Sin playoffs, Copa ni Supercopa.
- Se incluyen la 2019/20 (suspendida, 223 partidos) y la 2020/21 (19 equipos): la pregunta es sobre la muestra de cada jugador, no sobre la clasificación. Se repite sin ellas.
- La unidad de análisis es el jugador-temporada. Quien cambia de equipo a mitad de curso cuenta una sola vez, con todos sus partidos.
- La temporada 26/27 no interviene en ningún umbral. Solo se usa para el ejemplo que abre el artículo.

## Métricas, unidad de muestra y volumen mínimo

Cada métrica es un cociente de sumas, nunca una media de porcentajes por partido. Fórmulas, en [`metodo.md`](metodo.md).

| Métricas | Unidad de la muestra | Mínimo por jugador-temporada |
|---|---|---:|
| 3P% | triples intentados | 30 |
| 2P% | tiros de 2 intentados | 30 |
| TL% | tiros libres intentados | 20 |
| eFG%, FTr, 3PAr | tiros de campo | 50 |
| TS% | posesiones de tiro (FGA + 0,44·FTA) | 50 |
| TOV% | usos (FGA + 0,44·FTA + TOV) | 50 |
| USG%, AST%, ORB%, DRB%, STL%, BLK% | minutos | 150 |

En todas, además, 10 partidos jugados como mínimo.

## Estimación

1. Los partidos de cada jugador-temporada se reparten al azar en dos mitades, A y B, 1.000 veces (semilla 2026).
2. **Señal:** τ² = covarianza entre A y B, comparando a cada jugador con los de su misma temporada.
3. **Ruido:** σ² = media de (A − B)² / (1/n_A + 1/n_B).
4. **M = σ²/τ²**. La fiabilidad con una muestra n es n / (n + M).
5. Cada pareja de mitades pesa n_A·n_B / (n_A + n_B).

**Definición de «estabilizada»:** fiabilidad de 0,5, es decir, n = M: tanta señal como ruido. Al lado se da el umbral de 0,7 (n = 2,33·M), el más usado en estudios de la NBA. Ambos son convenciones.

**Dos cifras por métrica.** La oficial compara a toda la liga. La segunda compara a cada jugador solo con los de su puesto (base, escolta, alero, ala-pívot, pívot), según acb.com. Quien no tiene puesto conocido queda fuera de la segunda.

**Incertidumbre:** intervalo al 90% (percentiles 5-95) de 2.000 remuestreos de jugadores, cada uno con todas sus temporadas.

**Regla:** si el percentil 5 de τ² no es mayor que cero, no se da umbral. Se dice que la métrica no distingue a los jugadores con estos datos.

**Equivalencia en partidos:** M dividido entre la mediana de volumen por partido de los jugadores que entran en el cálculo.

## Comprobaciones (no cambian la cifra oficial)

1. **La curva.** Con los jugadores de 30 partidos o más, r observada entre dos grupos de 2, 4, 6, 8, 10, 12 y 15 partidos, frente a la que predice n/(n + M).
2. **Sensibilidad.** Volumen mínimo a la mitad y al doble; sin ponderar; primera mitad de la temporada frente a la segunda en vez de mitades al azar; sin la 25/26; sin la 2019/20 y la 2020/21. Si alguna variante cambia un umbral en más de un 50%, se dice en el artículo.
3. **Entre temporadas** (descriptivo). Correlación del mismo jugador en temporadas consecutivas y parte de τ² que se conserva.

## Prueba predictiva

Para cada temporada, M y la media de la liga se calculan con las otras nueve. Con los primeros 5, 10 y 15 partidos jugados se predice el resto de la temporada de tres formas: dato en bruto, dato corregido `(n·x + M·media)/(n + M)` y media de la liga. Entra quien supera el volumen mínimo en el resto. Error: raíz del error cuadrático medio, ponderado por el volumen del resto.

**Regla de decisión:** en una métrica, la corrección **sirve** si con 10 partidos tiene menos error que el dato en bruto en al menos 8 de las 10 temporadas. Se informa también de cuántas veces gana a la media de la liga: si no la supera, el dato de 10 partidos no aporta casi nada.

## Conclusiones redactadas de antemano para el 3P%

- **Si M supera 273:** «Ningún jugador de la ACB ha tirado en una liga regular los triples necesarios para que su porcentaje sea más señal que ruido.»
- **Si M queda entre la mediana de volumen y 273:** «El porcentaje de triples solo llega a ser más señal que ruido en los jugadores que más tiran, y al final de la temporada.»
- **Si M queda por debajo de la mediana:** «El porcentaje de triples de un tirador habitual es fiable antes de que acabe la temporada. Es menos ruidoso de lo que se suele decir.»

## Regla del ejemplo que abre el artículo

El líder en 3P% de la liga regular 26/27 tras la jornada 14, con un mínimo de 40 triples intentados. Si hay empate, quien más haya intentado. Se fija el 22 de diciembre de 2026, con 13 jornadas jugadas y sin haber mirado quién sería.

## Qué NO se hará

No se cambiarán filtros, umbrales, métricas ni reglas después de ver los resultados. Lo que se añada se marcará como exploratorio y posterior.
