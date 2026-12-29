# Método

Las reglas se fijaron en [`preregistro.md`](preregistro.md). Aquí está el detalle técnico.

## Fórmulas

Son las del [glosario de Basketmática](https://basketmatica.com/glosario/). Se suma numerador y denominador de todos los partidos de la muestra y después se divide.

| Métrica | Numerador | Denominador |
|---|---|---|
| 3P%, 2P%, TL% | tiros convertidos | tiros intentados |
| eFG% | FGM + 0,5·3PM | FGA |
| TS% | PTS / 2 | FGA + 0,44·FTA |
| TOV% | TOV | FGA + 0,44·FTA + TOV |
| FTr, 3PAr | FTA, 3PA | FGA |
| USG% | FGA + 0,44·FTA + TOV | p · (lo mismo, del equipo) |
| AST% | AST | p · FGM del equipo − FGM |
| ORB% | ORB | p · (ORB del equipo + DRB del rival) |
| DRB% | DRB | p · (DRB del equipo + ORB del rival) |
| STL% | STL | p · posesiones del rival (FGA + TOV + 0,4·FTA − ORB) |
| BLK% | BLK | p · tiros de 2 intentados por el rival |

p = minutos del jugador / (minutos del equipo / 5), la parte del partido que está en pista. Los totales de equipo suman a los jugadores: no incluyen rebotes ni pérdidas de equipo.

## Modelo

El valor de un jugador en una muestra de tamaño n es su nivel en esa temporada más un ruido de varianza σ²/n. Con los partidos repartidos al azar en dos mitades, el ruido de una es independiente del de la otra, así que lo que comparten es el nivel:

- cov(A, B) = τ², la varianza del nivel entre jugadores.
- E[(A − B)²] = σ²·(1/n_A + 1/n_B).

La fiabilidad de una muestra n es la parte de la varianza observada que corresponde al nivel, τ² / (τ² + σ²/n) = n / (n + M), con M = σ²/τ². Si todas las mitades midiesen lo mismo, sería la fórmula de Spearman-Brown aplicada a la correlación entre mitades. Esta versión admite volúmenes distintos, y así no hay que descartar a quien no llega a una cifra redonda de intentos.

Se reparten partidos enteros, no tiros sueltos. Si un jugador tiene noches buenas y malas más allá del azar de cada tiro, ese vaivén cuenta como ruido.

### Dos detalles del estimador

- **Media del grupo.** τ² necesita restar el cuadrado de la media de cada temporada (y puesto). Si se usa la media observada, su propio ruido se cuela en la cuenta, y con grupos pequeños infla M. Se estima con productos entre jugadores distintos, que no comparten ruido.
- **Pesos.** Cada jugador pesa según n_A·n_B/(n_A + n_B). M describe a la liga ponderada por volumen. La versión sin ponderar está entre las comprobaciones.

## Validación con respuesta conocida

Antes de usar los datos reales se simularon ligas con los volúmenes de intentos y minutos de la ACB y un M conocido (100 ligas por escenario).

| Escenario | M real | Mediana estimada | Mediana dentro del puesto |
|---|---:|---:|---:|
| Triples, diferencias pequeñas entre jugadores | 567,7 | 570,8 | 570,0 |
| Triples, diferencias medias | 251,8 | 253,2 | 253,5 |
| Triples, diferencias grandes | 111,3 | 111,9 | 110,5 |
| Tiros libres | 27,5 | 27,9 | 27,9 |
| Suceso frecuente por minuto | 62,5 | 63,1 | 63,1 |
| Suceso raro por minuto | 300,0 | 298,4 | 298,4 |

Con jugadores idénticos entre sí, el método declara diferencias en el 3% de las ligas (lo esperado por construcción es un 5%). El intervalo al 90%, comprobado en 210 ligas por escenario, contiene el M real el 89% de las veces en triples y el 93% en tiros libres.

## Dato corregido

`(n·x + M·media) / (n + M)`. Con n = M, el dato y la media de la liga pesan lo mismo. La incertidumbre que queda sobre el nivel del jugador es τ·√(M/(n + M)), y el intervalo al 90%, ±1,645 veces eso. Supone que los niveles se reparten de forma aproximadamente normal.

## Qué significa el 0,5

Si se usa el dato en bruto para predecir el nivel de un jugador, el error cuadrático medio es σ²/n. Si se usa la media de la liga, es τ². Se igualan en n = σ²/τ² = M. Es decir, 0,5 es la muestra a partir de la cual el dato del jugador predice mejor que decir la media de la liga. Según el modelo, el dato corregido mejora a ambos con cualquier n.

## Resultados de las comprobaciones

- **Curva.** La correlación observada entre grupos de 2 a 15 partidos sigue a n/(n + M) con una diferencia máxima de 0,05 (3PAr con 2 partidos). Detalle en `outputs/tablas/curvas.csv`.
- **Sensibilidad.** Ninguna variante cambia un umbral más de un 50%. Los mayores cambios aparecen al comparar primera y segunda mitad de la temporada: 3PAr (+41%), USG% (+31%) y AST% (+25%), métricas que dependen del papel del jugador. El umbral del 3P% va de 176 a 248 según la variante. Detalle en `outputs/tablas/sensibilidad.csv`.
- **Entre temporadas.** En todas las métricas se conserva el 86% o más de la señal de una temporada a la siguiente, así que sumar temporadas consecutivas es razonable. Solo incluye a quienes siguen en la liga y cumplen los mínimos los dos años.

## Análisis exploratorios, posteriores al preregistro

Se decidieron después de ver los resultados y no tienen regla de decisión previa. Están en la clave `exploratorio` de `outputs/resultados.json`.

1. **El cruce con la media.** Con 14 métricas y cortes de 5, 10 y 15 partidos (42 casos), se comprueba si el dato en bruto predice mejor que la media de la liga cuando el jugador típico ha pasado el umbral de 0,5, y peor cuando no. Se cumple en los 42.
2. **Los líderes de 3P% tras la jornada 14** de las diez temporadas, con la misma regla que el ejemplo del artículo, y lo que hicieron en el resto. M sale de las diez temporadas, así que no es una prueba fuera de muestra.
3. **Quién llega al umbral de triples** en una temporada y sumando varias.
4. **Ruido del triple** por tiro frente al de una moneda: p·(1 − p) con la media de la liga.

## Límites del enfoque

- M depende de lo distintos que sean los jugadores entre sí, no solo del ruido. En otra liga, o en un grupo más homogéneo, cambia.
- «Fiable» se refiere al nivel de esa temporada, con ese papel y ese equipo. No promete que se mantenga en la siguiente.
- Repartir al azar ignora el orden: si un jugador cambia de papel a mitad de curso, las dos mitades mezclan ambas etapas. La comprobación cronológica mide cuánto importa.
