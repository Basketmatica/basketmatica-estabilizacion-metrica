"""Genera data/ a partir de los boxscores recopilados por Basketmática (solo lectura).

No hace falta para reproducir el análisis: los ficheros resultantes ya están en data/. Uso:

    uv run python scripts/extraer_datos.py RUTA_CORE [TEMPORADA ...]
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

from estabilizacion.datos import CONTEOS, RUTA_DATOS, TEMPORADAS

ID = ["game_id", "season", "jornada", "date", "team", "opponent"]
COLUMNAS = [*ID, "player_id", "player_name", "position", "minutes", *CONTEOS]


def puestos(core: Path) -> dict[str, dict[str, str]]:
    """Puesto más frecuente de cada jugador en cada temporada, según acb.com."""
    votos: dict[str, dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))
    for f in sorted((core / "data/raw/acb").glob("*/boxscore_*.json.gz")):
        with gzip.open(f) as fh:
            partido = json.load(fh)
        for equipo in partido.get("teamBoxscores", []):
            for jugador in equipo["statsByPeriods"][0]["stats"]["players"]:
                ficha = jugador["player"]
                if ficha.get("gameRole"):
                    votos[str(ficha["id"])][f.parent.name][ficha["gameRole"]] += 1
    return {
        j: {t: min(c, key=lambda p: (-c[p], p)) for t, c in temporadas.items()}
        for j, temporadas in votos.items()
    }


def puesto(por_temporada: dict[str, str], temporada: str) -> str | None:
    """El de esa temporada; si no consta, el de la más cercana (la anterior si empatan)."""
    if not por_temporada:
        return None
    anio = int(temporada[:4])
    return por_temporada[min(por_temporada, key=lambda t: (abs(int(t[:4]) - anio), t))]


def main() -> None:
    core = Path(sys.argv[1])
    roles = puestos(core)
    for t in sys.argv[2:] or TEMPORADAS:
        d = pd.read_parquet(core / f"data/processed/acb_boxscores_{t}.parquet")
        d = d[(d.minutes > 0) | (d[CONTEOS].sum(axis=1) > 0)].copy()
        d["position"] = [puesto(roles.get(str(j), {}), t) for j in d.player_id]
        d = d[COLUMNAS].sort_values(["date", "game_id", "team", "player_id"])
        d.to_parquet(RUTA_DATOS / f"acb_jugador_partido_{t}.parquet", index=False)
        con_puesto = d.loc[d.position.notna(), "minutes"].sum() / d.minutes.sum()
        print(f"{t}: {d.game_id.nunique()} partidos, {len(d)} filas, puesto {con_puesto:.1%}")


if __name__ == "__main__":
    main()
