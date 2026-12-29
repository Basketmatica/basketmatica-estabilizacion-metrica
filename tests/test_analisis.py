"""Reglas del script de análisis que deciden qué se cuenta en el artículo."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analisis


def _tiros(filas):
    return pd.DataFrame(filas, columns=["player_id", "player_name", "fg3_made", "fg3_att"])


def test_lider_exige_minimo_y_desempata_por_intentos():
    d = _tiros(
        [("a", "A", 10, 10), ("a", "A", 20, 29), ("b", "B", 20, 40), ("c", "C", 25, 50)]
    )  # A: 39 intentos, fuera; B y C empatan al 50%
    assert analisis._lider(d).player_id == "c"


def test_lider_junta_los_tiros_de_un_jugador_con_dos_grafias():
    d = _tiros([("a", "Ana  Gil", 15, 20), ("a", "Ana Gil", 10, 20), ("b", "B", 20, 40)])
    lider = analisis._lider(d)
    assert (lider.player_name, lider.fg3_made, lider.fg3_att) == ("Ana Gil", 25, 40)


def test_cruce_compara_el_umbral_con_quien_predice_mejor():
    res = [{"clave": "x", "partidos_05": 8.0}]
    prueba = {
        "x": {str(n): {"bruto": b, "media": 1.0} for n, b in ((5, 1.3), (10, 1.1), (15, 0.8))}
    }
    c = analisis.cruce_con_la_media(res, prueba)
    assert (c["casos"], c["aciertos"]) == (3, 2)
    assert c["fallos"][0]["partidos"] == 10


def test_llegar_al_umbral_cuenta_con_la_cifra_publicada():
    d = pd.DataFrame({"season": ["a", "a"], "player_id": ["x", "y"], "fg3_att": [206, 205]})
    r = analisis.llegan_al_umbral(d, {"liga": {"m": 206.067}})
    assert (r["temporadas"], r["jugadores"], r["jugadores_sumando_temporadas"]) == (1, 1, 1)
