"""El estimador, contra ligas simuladas en las que se conoce la respuesta."""

import numpy as np
import pandas as pd
import pytest

from estabilizacion import mitades as mt
from estabilizacion import prediccion as pr


def liga(tau: float, media: float = 0.35, jugadores: int = 250, temporadas: int = 6, semilla=0):
    """Jugadores con talento conocido y volúmenes muy desiguales."""
    rng = np.random.default_rng(semilla)
    k = jugadores * temporadas
    pj, ritmo = rng.integers(10, 35, k), rng.gamma(3, 1.2, k)
    p = np.clip(rng.normal(media, tau, k), 0.01, 0.99)
    i = np.repeat(np.arange(k), pj)
    att = rng.poisson(ritmo[i]).astype(float)
    d = pd.DataFrame(
        {
            "season": [f"T{t}" for t in i // jugadores],
            "player_id": (i % jugadores).astype(str),
            "player_name": "x",
            "position": np.array(["Base", "Alero", "Pívot"])[i % 3],
            "game_id": np.arange(len(i)).astype(str),
            "date": np.arange(len(i)),
        }
    )
    return d, np.column_stack([rng.binomial(att.astype(int), p[i]), att, att])


def test_recupera_un_m_conocido():
    tau, media = 0.06, 0.35
    real = (media * (1 - media) - tau**2) / tau**2
    d, x = liga(tau, media)
    m = mt.preparar(d, x, 30)
    acc = mt.repartir(m, 100)
    for por_puesto in (False, True):
        e = mt.estimar(acc, m.info, por_puesto, remuestreos=300)
        assert e.m == pytest.approx(real, rel=0.2)
        assert e.m_bajo < real < e.m_alto
        assert e.distinguible


def test_jugadores_identicos_no_dan_umbral():
    d, x = liga(0.0, semilla=3)
    m = mt.preparar(d, x, 30)
    e = mt.estimar(mt.repartir(m, 100), m.info, remuestreos=300)
    assert not e.distinguible
    assert e.m_alto == np.inf


def test_un_grupo_por_puesto_quita_la_diferencia_entre_puestos():
    d, x = liga(0.0, semilla=5)
    rng = np.random.default_rng(1)
    p = d.position.map({"Base": 0.25, "Alero": 0.35, "Pívot": 0.45}).to_numpy()
    x[:, 0] = rng.binomial(x[:, 1].astype(int), p)
    m = mt.preparar(d, x, 30)
    acc = mt.repartir(m, 100)
    assert mt.estimar(acc, m.info, remuestreos=200).distinguible
    assert not mt.estimar(acc, m.info, por_puesto=True, remuestreos=200).distinguible


def test_las_mitades_no_comparten_partidos():
    d, x = liga(0.05, jugadores=20, temporadas=1)
    m = mt.preparar(d, x, 0)
    pos = mt._posiciones_al_azar(m, np.random.default_rng(0))
    for ini, tam in zip(m.inicio, m.tam, strict=True):
        assert sorted(pos[ini : ini + tam]) == list(range(tam))


def test_filtros():
    d, x = liga(0.05, jugadores=60, temporadas=2)
    m = mt.preparar(d, x, 40, pj_minimo=15)
    assert (m.info.n >= 40).all() and (m.info.pj >= 15).all()
    assert len(m.x) == m.tam.sum()


def test_curva_observada_sigue_a_la_prevista():
    d, x = liga(0.08, semilla=2)
    todo = mt.preparar(d, x, 30, pj_minimo=30)
    real = (0.35 * 0.65 - 0.08**2) / 0.08**2
    c = mt.curva_observada(todo, [6, 10, 15], repartos=60)
    assert np.allclose(c.r, c.n / (c.n + real), atol=0.08)
    assert c.r.is_monotonic_increasing


def test_umbral_07():
    assert mt.umbral(100, 0.5) == pytest.approx(100)
    assert mt.umbral(100, 0.7) == pytest.approx(233.33, abs=0.01)


def test_corregir_gana_al_dato_en_bruto():
    d, x = liga(0.03, semilla=4)
    v = pr.primeros_y_resto(mt.preparar(d, x, 0, pj_minimo=1), 10, 30)
    assert (v.n_b >= 30).all()
    e = pr.evaluar(v, (0.35 * 0.65 - 0.03**2) / 0.03**2, 0.35)
    assert e["corregido"] < e["bruto"]
    assert e["corregido"] < e["media"]
