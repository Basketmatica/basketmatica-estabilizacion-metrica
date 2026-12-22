"""Las 14 métricas como cociente de sumas: numerador, denominador y unidad de muestra por partido.

Las fórmulas son las del glosario de basketmatica.com. Cada métrica devuelve tres columnas por
fila jugador-partido: `num` y `den` (su cociente de sumas es la métrica, en tanto por uno) y `n`,
la unidad en la que se mide el tamaño de la muestra.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

Columnas = tuple[pd.Series, pd.Series, pd.Series]


@dataclass(frozen=True)
class Metrica:
    clave: str
    nombre: str
    unidad: str
    minimo: float  # volumen mínimo por jugador-temporada para entrar en el cálculo
    columnas: Callable[[pd.DataFrame], Columnas]


def _tsa(d: pd.DataFrame, p: str = "") -> pd.Series:
    return d[f"{p}fg_att"] + 0.44 * d[f"{p}ft_att"]


def _usos(d: pd.DataFrame, p: str = "") -> pd.Series:
    return _tsa(d, p) + d[f"{p}tov"]


def _posesiones(d: pd.DataFrame, p: str) -> pd.Series:
    return d[f"{p}fg_att"] + d[f"{p}tov"] + 0.4 * d[f"{p}ft_att"] - d[f"{p}oreb"]


def _en_pista(d: pd.DataFrame) -> pd.Series:
    """Fracción del partido que el jugador está en pista: MP / (MP_eq / 5)."""
    return d.minutes / (d.eq_minutes / 5)


def _tiro(hechos: str, intentos: str) -> Callable[[pd.DataFrame], Columnas]:
    return lambda d: (d[hechos], d[intentos], d[intentos])


def _dos(d: pd.DataFrame) -> Columnas:
    att = d.fg_att - d.fg3_att
    return d.fg_made - d.fg3_made, att, att


def _tasa(num: str, den: Callable[[pd.DataFrame], pd.Series]) -> Callable[..., Columnas]:
    """Métricas por oportunidades en pista; la muestra se mide en minutos."""
    return lambda d: (d[num], _en_pista(d) * den(d), d.minutes)


METRICAS: list[Metrica] = [
    Metrica("3P%", "% de triples", "triples intentados", 30, _tiro("fg3_made", "fg3_att")),
    Metrica("2P%", "% de tiros de 2", "tiros de 2 intentados", 30, _dos),
    Metrica("TL%", "% de tiros libres", "tiros libres intentados", 20, _tiro("ft_made", "ft_att")),
    Metrica(
        "eFG%", "% de tiro efectivo", "tiros de campo", 50,
        lambda d: (d.fg_made + 0.5 * d.fg3_made, d.fg_att, d.fg_att),
    ),
    Metrica(
        "TS%", "% de tiro real", "posesiones de tiro", 50,
        lambda d: (d.points / 2, _tsa(d), _tsa(d)),
    ),
    Metrica("TOV%", "% de pérdidas", "usos", 50, lambda d: (d.tov, _usos(d), _usos(d))),
    Metrica(
        "FTr", "tiros libres por tiro de campo", "tiros de campo", 50,
        lambda d: (d.ft_att, d.fg_att, d.fg_att),
    ),
    Metrica(
        "3PAr", "proporción de triples", "tiros de campo", 50,
        lambda d: (d.fg3_att, d.fg_att, d.fg_att),
    ),
    Metrica(
        "USG%", "% de uso", "minutos", 150,
        lambda d: (_usos(d), _en_pista(d) * _usos(d, "eq_"), d.minutes),
    ),
    Metrica(
        "AST%", "% de asistencias", "minutos", 150,
        lambda d: (d.ast, _en_pista(d) * d.eq_fg_made - d.fg_made, d.minutes),
    ),
    Metrica(
        "ORB%", "% de rebote ofensivo", "minutos", 150,
        _tasa("oreb", lambda d: d.eq_oreb + d.riv_dreb),
    ),
    Metrica(
        "DRB%", "% de rebote defensivo", "minutos", 150,
        _tasa("dreb", lambda d: d.eq_dreb + d.riv_oreb),
    ),
    Metrica("STL%", "% de robos", "minutos", 150, _tasa("stl", lambda d: _posesiones(d, "riv_"))),
    Metrica(
        "BLK%", "% de tapones", "minutos", 150,
        _tasa("blk", lambda d: d.riv_fg_att - d.riv_fg3_att),
    ),
]  # fmt: skip
POR_CLAVE = {m.clave: m for m in METRICAS}


def matrices(d: pd.DataFrame, m: Metrica) -> np.ndarray:
    """Matriz (filas, 3) con num, den y n de cada fila jugador-partido."""
    return np.column_stack([np.asarray(c, dtype=float) for c in m.columnas(d)])
