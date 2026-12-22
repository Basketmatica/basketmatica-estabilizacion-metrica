"""Las fórmulas, contra un partido inventado y calculado a mano."""

import numpy as np
import pandas as pd
import pytest

from estabilizacion.datos import CONTEOS, con_contexto
from estabilizacion.metricas import METRICAS, POR_CLAVE, matrices


@pytest.fixture
def partido() -> pd.DataFrame:
    base = dict.fromkeys(CONTEOS, 0)
    fila = lambda j, eq, riv, mp, **k: (  # noqa: E731
        base | {"game_id": "1", "player_id": j, "team": eq, "opponent": riv, "minutes": mp} | k
    )
    return con_contexto(
        pd.DataFrame(
            [
                fila("a", "X", "Y", 20, points=17, fg_made=6, fg_att=10, fg3_made=2, fg3_att=5,
                     ft_made=3, ft_att=5, oreb=2, dreb=4, ast=4, stl=2, blk=1, tov=3),
                fila("b", "X", "Y", 180, points=60, fg_made=24, fg_att=50, fg3_made=6, fg3_att=20,
                     ft_made=6, ft_att=10, oreb=8, dreb=21, ast=10, stl=4, blk=2, tov=9),
                fila("c", "Y", "X", 200, points=70, fg_made=26, fg_att=60, fg3_made=8, fg3_att=25,
                     ft_made=10, ft_att=15, oreb=10, dreb=25, ast=15, stl=5, blk=3, tov=14),
            ]
        )
    )  # fmt: skip


@pytest.mark.parametrize(
    ("clave", "esperado", "n"),
    [
        ("3P%", 2 / 5, 5),
        ("2P%", 4 / 5, 5),
        ("TL%", 3 / 5, 5),
        ("eFG%", 0.7, 10),
        ("TS%", 17 / (2 * 12.2), 12.2),
        ("TOV%", 3 / 15.2, 15.2),
        ("FTr", 0.5, 10),
        ("3PAr", 0.5, 10),
        ("USG%", 15.2 * 40 / (20 * (60 + 0.44 * 15 + 12)), 20),
        ("AST%", 4 / (0.5 * 30 - 6), 20),
        ("ORB%", 2 * 40 / (20 * (10 + 25)), 20),
        ("DRB%", 4 * 40 / (20 * (25 + 10)), 20),
        ("STL%", 2 * 40 / (20 * (60 + 14 + 0.4 * 15 - 10)), 20),
        ("BLK%", 1 * 40 / (20 * (60 - 25)), 20),
    ],
)
def test_formula(partido, clave, esperado, n):
    num, den, muestra = matrices(partido, POR_CLAVE[clave])[0]
    assert num / den == pytest.approx(esperado)
    assert muestra == pytest.approx(n)


def test_estan_las_catorce():
    assert len(METRICAS) == len(POR_CLAVE) == 14


def test_contexto_suma_el_equipo(partido):
    assert np.allclose(partido.eq_minutes, 200)
    assert partido.riv_points.tolist() == [70, 70, 77]
