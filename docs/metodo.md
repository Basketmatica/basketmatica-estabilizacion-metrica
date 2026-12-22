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

## Límites del enfoque

- M depende de lo distintos que sean los jugadores entre sí, no solo del ruido. En otra liga, o en un grupo más homogéneo, cambia.
- «Fiable» se refiere al nivel de esa temporada, con ese papel y ese equipo. No promete que se mantenga en la siguiente.
- Repartir al azar ignora el orden: si un jugador cambia de papel a mitad de curso, las dos mitades mezclan ambas etapas. La comprobación cronológica mide cuánto importa.
