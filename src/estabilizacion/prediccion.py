"""Prueba predictiva: ¿acierta más el dato corregido que el dato en bruto?

Para cada temporada, M y la media de liga se calibran con las otras. Con los primeros N partidos de
cada jugador se predice su valor en el resto de esa temporada de tres formas: el dato en bruto, el
dato corregido (n·x + M·media) / (n + M) y la media de la liga.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .mitades import Muestra


def corregir(x, n, media, m):
    """Mezcla del dato y la media: el dato pesa n/(n+M)."""
    peso = n / (n + m)
    return peso * x + (1 - peso) * media


def primeros_y_resto(m: Muestra, partidos: int, minimo_resto: float) -> pd.DataFrame:
    """Valor en los primeros N partidos jugados y en el resto, para quien tiene ambos."""
    pos = np.arange(len(m.x)) - np.repeat(m.inicio, m.tam)
    a = np.add.reduceat(m.x * (pos < partidos)[:, None], m.inicio)
    b = np.add.reduceat(m.x, m.inicio) - a
    v = m.info[["season", "player_id"]].assign(
        num_a=a[:, 0], den_a=a[:, 1], n_a=a[:, 2], num_b=b[:, 0], den_b=b[:, 1], n_b=b[:, 2]
    )
    v = v[(v.n_a > 0) & (v.den_a > 0) & (v.den_b > 0) & (v.n_b >= minimo_resto)]
    return v.assign(x=v.num_a / v.den_a, y=v.num_b / v.den_b)


def _rmse(error: pd.Series, peso: pd.Series) -> float:
    return float(np.sqrt(np.average(error**2, weights=peso)))


def evaluar(v: pd.DataFrame, m: float, media: float) -> dict[str, float]:
    """RMSE (ponderado por el volumen del resto) de las tres predicciones."""
    return {
        "jugadores": len(v),
        "bruto": _rmse(v.x - v.y, v.n_b),
        "corregido": _rmse(corregir(v.x, v.n_a, media, m) - v.y, v.n_b),
        "media": _rmse(media - v.y, v.n_b),
    }
