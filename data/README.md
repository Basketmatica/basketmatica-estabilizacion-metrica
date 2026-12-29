# Datos

`acb_jugador_partido_<temporada>.parquet`: liga regular ACB, de 2016/17 a 2025/26, y la 2026/27 hasta la jornada 14. Un registro por jugador y partido, de quienes llegaron a jugar.

| Columna | Descripción |
|---|---|
| `game_id` | Identificador del partido en acb.com |
| `season`, `jornada`, `date` | Temporada (`2025_26`), jornada y fecha |
| `team`, `opponent` | Equipo y rival, con el nombre de esa temporada |
| `player_id`, `player_name` | Identificador en acb.com y nombre |
| `position` | Puesto según acb.com: Base, Escolta, Alero, Ala-pívot o Pívot |
| `minutes` | Minutos jugados (decimales) |
| `points` | Puntos |
| `fg_made`, `fg_att` | Tiros de campo convertidos e intentados (triples incluidos) |
| `fg3_made`, `fg3_att` | Triples convertidos e intentados |
| `ft_made`, `ft_att` | Tiros libres convertidos e intentados |
| `oreb`, `dreb`, `ast`, `stl`, `blk`, `tov` | Rebotes ofensivos y defensivos, asistencias, robos, tapones y pérdidas |

## Particularidades

| Temporada | Partidos | Nota |
|---|---:|---|
| 2016/17 | 272 | 17 equipos |
| 2019/20 | 223 | Suspendida por la pandemia |
| 2020/21 | 342 | 19 equipos |
| 2026/27 | 126 | En curso: jornadas 1 a 14, hasta el 27 de diciembre de 2026 |
| Resto | 306 | 18 equipos |

- **Puesto.** Es el más frecuente de cada jugador en esa temporada. En la 2025/26 no consta en la fuente recopilada y se toma el de su temporada más cercana: falta en los jugadores sin otra temporada, que suman el 16% de los minutos.
- **Totales de equipo.** Se obtienen sumando a los jugadores. Los rebotes y pérdidas de equipo no están.

- **2026/27.** No interviene en ningún umbral: solo se usa para el ejemplo que abre el artículo. A 20 de sus 2.822 registros les falta el puesto.
- **Nombres.** En la 2026/27, acb.com escribe de dos formas el nombre de 11 jugadores. Para agrupar, usar `player_id`.

## Procedencia y uso

Recopilados por Basketmática a partir de los boxscores publicados por acb.com. **No se concede licencia sobre los datos de origen**: se incluyen solo las columnas que usa el análisis, para que se pueda reproducir, y sin garantía alguna. Si vas a reutilizarlos, comprueba los términos de uso de acb.com. El código es MIT (ver `LICENSE`).
