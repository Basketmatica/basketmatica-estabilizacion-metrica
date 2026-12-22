"""Carga de los datos jugador-partido y contexto de equipo y rival."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RUTA_DATOS = Path(__file__).resolve().parents[2] / "data"
TEMPORADAS = [
    "2016_17", "2017_18", "2018_19", "2019_20", "2020_21",
    "2021_22", "2022_23", "2023_24", "2024_25", "2025_26",
]  # fmt: skip
CONTEOS = [
    "points", "fg_made", "fg_att", "fg3_made", "fg3_att", "ft_made", "ft_att",
    "oreb", "dreb", "ast", "stl", "blk", "tov",
]  # fmt: skip


def cargar(temporadas: list[str] | None = None, ruta: Path = RUTA_DATOS) -> pd.DataFrame:
    """Une las temporadas pedidas (por defecto, las diez cerradas)."""
    partes = [
        pd.read_parquet(ruta / f"acb_jugador_partido_{t}.parquet") for t in temporadas or TEMPORADAS
    ]
    return pd.concat(partes, ignore_index=True)


def con_contexto(d: pd.DataFrame) -> pd.DataFrame:
    """Añade los totales del equipo (`eq_*`) y del rival (`riv_*`) en cada partido."""
    cols = ["minutes", *CONTEOS]
    eq = d.groupby(["game_id", "team"], as_index=False)[cols].sum()
    propio = eq.rename(columns={c: f"eq_{c}" for c in cols})
    rival = eq.rename(columns={"team": "opponent", **{c: f"riv_{c}" for c in cols}})
    return d.merge(propio, on=["game_id", "team"], validate="m:1").merge(
        rival, on=["game_id", "opponent"], validate="m:1"
    )
