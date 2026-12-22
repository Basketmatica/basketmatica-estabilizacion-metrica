"""Fiabilidad por mitades con volúmenes desiguales.

Modelo: el valor de un jugador en una muestra de tamaño n es su nivel en la temporada más ruido de
varianza σ²/n. Con los partidos repartidos al azar en dos mitades A y B,

    τ² = cov(A, B)                              diferencias reales entre jugadores
    σ² = media de (A − B)² / (1/n_A + 1/n_B)    ruido por unidad de muestra
    M  = σ² / τ²                                fiabilidad(n) = n / (n + M)

Con mitades iguales es la corrección de Spearman-Brown. Esta forma usa a todos los jugadores aunque
su volumen sea distinto. Cada pareja de mitades pesa w = n_A·n_B / (n_A + n_B).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

SEMILLA = 2026
PJ_MINIMO = 10


@dataclass
class Muestra:
    """Partidos de una población de jugadores-temporada, ordenados por jugador-temporada y fecha."""

    x: np.ndarray  # (filas, 3): num, den, n
    inicio: np.ndarray  # primera fila de cada jugador-temporada
    tam: np.ndarray  # partidos de cada jugador-temporada
    info: pd.DataFrame  # season, player_id, player_name, position, pj, n, valor

    def __len__(self) -> int:
        return len(self.tam)


def preparar(d: pd.DataFrame, x: np.ndarray, minimo: float, pj_minimo: int = PJ_MINIMO) -> Muestra:
    """Agrupa por jugador-temporada y aplica los filtros de partidos y de volumen."""
    llaves = d[["season", "player_id"]].astype(str)
    orden = np.lexsort((d.game_id.astype(str), d.date, llaves.player_id, llaves.season))
    d, x = d.iloc[orden].reset_index(drop=True), x[orden]
    grupo = d.groupby(["season", "player_id"], sort=False).ngroup().to_numpy()
    inicio = np.flatnonzero(np.r_[True, np.diff(grupo) != 0])
    tam = np.diff(np.r_[inicio, len(d)])
    tot = np.add.reduceat(x, inicio)
    ok = (tam >= pj_minimo) & (tot[:, 2] >= minimo) & (tot[:, 1] > 0)
    info = d.loc[inicio, ["season", "player_id", "player_name", "position"]].reset_index(drop=True)
    info = info.assign(pj=tam, n=tot[:, 2], num=tot[:, 0], den=tot[:, 1])[ok]
    info["valor"] = info.num / info.den
    filas = ok[grupo]
    tam = tam[ok]
    return Muestra(
        x[filas], np.r_[0, np.cumsum(tam)[:-1]], tam, info.reset_index(drop=True)
    )  # fmt: skip


def _valores(a: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where((a[:, 1] > 0) & (a[:, 2] > 0), a[:, 0] / a[:, 1], np.nan)


def _posiciones_al_azar(m: Muestra, rng: np.random.Generator) -> np.ndarray:
    """Posición aleatoria (0, 1, 2…) de cada partido dentro de su jugador-temporada."""
    ids = np.repeat(np.arange(len(m)), m.tam)
    orden = np.argsort(ids + rng.random(len(ids)))  # azar dentro de cada jugador-temporada
    pos = np.empty(len(ids), dtype=int)
    pos[orden] = np.arange(len(ids)) - np.repeat(m.inicio, m.tam)
    return pos


def _acumular(a: np.ndarray, b: np.ndarray, ponderar: bool) -> np.ndarray:
    """Aportación de cada jugador-temporada: w, w·media, w·A·B y w·(A−B)²/(1/n_A+1/n_B)."""
    va, vb = _valores(a), _valores(b)
    ok = ~(np.isnan(va) | np.isnan(vb))
    va, vb = np.where(ok, va, 0.0), np.where(ok, vb, 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        h = np.where(ok, a[:, 2] * b[:, 2] / (a[:, 2] + b[:, 2]), 0.0)
    w = h if ponderar else ok.astype(float)
    return np.column_stack([w, w * (va + vb) / 2, w * va * vb, w * h * (va - vb) ** 2])


def repartir(
    m: Muestra, repartos: int = 1000, semilla: int = SEMILLA, ponderar: bool = True
) -> np.ndarray:
    """Media de las aportaciones sobre muchos repartos al azar de los partidos en dos mitades."""
    rng = np.random.default_rng(semilla)
    corte = np.repeat(m.tam // 2, m.tam)
    total = np.add.reduceat(m.x, m.inicio)
    acc = np.zeros((len(m), 4))
    for _ in range(repartos):
        en_a = _posiciones_al_azar(m, rng) < corte
        a = np.add.reduceat(m.x * en_a[:, None], m.inicio)
        acc += _acumular(a, total - a, ponderar)
    return acc / repartos


def cronologicas(m: Muestra, ponderar: bool = True) -> np.ndarray:
    """Un único reparto: primera mitad de sus partidos frente a la segunda."""
    pos = np.arange(len(m.x)) - np.repeat(m.inicio, m.tam)
    en_a = pos < np.repeat(m.tam // 2, m.tam)
    a = np.add.reduceat(m.x * en_a[:, None], m.inicio)
    return _acumular(a, np.add.reduceat(m.x, m.inicio) - a, ponderar)


def componentes(
    acc: np.ndarray, grupo: np.ndarray, veces: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """τ² y σ² con cada grupo comparado solo consigo mismo.

    `grupo` es la temporada, o temporada y puesto; −1 excluye la fila. `veces` (remuestreos, filas)
    indica cuántas veces aparece cada fila en cada remuestreo.
    """
    veces = np.ones((1, len(acc))) if veces is None else veces
    tau, sig, peso = (np.zeros(len(veces)) for _ in range(3))
    for g in np.unique(grupo[grupo >= 0]):
        i = grupo == g
        c = veces[:, i]
        w, wm, wab, wd = (c @ acc[i]).T
        propios = (c**2) @ (acc[i, :2] ** 2)  # un jugador consigo mismo: fuera del cruce
        pares = w**2 - propios[:, 0]
        # media² estimada solo con parejas de jugadores distintos: así no arrastra su ruido
        with np.errstate(divide="ignore", invalid="ignore"):
            cov = wab / w - (wm**2 - propios[:, 1]) / pares
        ok = (w > 0) & (pares > 0.05 * w**2)
        tau += np.where(ok, w * np.where(ok, cov, 0), 0)
        sig += np.where(ok, wd, 0)
        peso += np.where(ok, w, 0)
    return tau / peso, sig / peso


@dataclass(frozen=True)
class Estimacion:
    tau2: float
    sigma2: float
    m: float
    m_bajo: float
    m_alto: float
    distinguible: bool  # el IC90 de τ² queda por encima de cero

    def fiabilidad(self, n: float) -> float:
        return n / (n + self.m)


def umbral(m: float, fiabilidad: float) -> float:
    """Muestra necesaria para una fiabilidad dada (0,5 → M; 0,7 → 2,33·M)."""
    return m * fiabilidad / (1 - fiabilidad)


def grupos(info: pd.DataFrame, por_puesto: bool = False) -> np.ndarray:
    if not por_puesto:
        return info.groupby("season").ngroup().to_numpy()
    clave = info.season + "|" + info.position.fillna("")
    return np.where(info.position.notna(), pd.factorize(clave)[0], -1)


def estimar(
    acc: np.ndarray,
    info: pd.DataFrame,
    por_puesto: bool = False,
    remuestreos: int = 2000,
    semilla: int = SEMILLA,
) -> Estimacion:
    """M con IC90 por bootstrap de jugadores (cada uno entra con todas sus temporadas)."""
    g = grupos(info, por_puesto)
    tau2, sigma2 = (float(v[0]) for v in componentes(acc, g))
    jugador, _ = pd.factorize(info.player_id)
    total = jugador.max() + 1
    rng = np.random.default_rng(semilla)
    veces = rng.multinomial(total, np.full(total, 1 / total), size=remuestreos)[:, jugador]
    bt, bs = componentes(acc, g, veces.astype(float))
    with np.errstate(divide="ignore", invalid="ignore"):
        bm = np.where(bt > 0, bs / bt, np.inf)
    lo, hi = np.percentile(bm, [5, 95], method="nearest")
    m = sigma2 / tau2 if tau2 > 0 else np.inf
    return Estimacion(tau2, sigma2, m, float(lo), float(hi), bool(np.percentile(bt, 5) > 0))


def curva_observada(
    m: Muestra, partidos: list[int], repartos: int = 500, semilla: int = SEMILLA
) -> pd.DataFrame:
    """r entre dos grupos disjuntos de k partidos al azar, siempre con los mismos jugadores.

    Contrasta la forma n/(n+M): no participa en la estimación de M. `n` es la media armónica del
    volumen en k partidos, que es la que gobierna el ruido medio.
    """
    if m.tam.min() < 2 * max(partidos):
        raise ValueError("la cohorte necesita al menos 2·k partidos por jugador")
    rng = np.random.default_rng(semilla)
    temporada = grupos(m.info)
    rs: dict[int, list[float]] = {k: [] for k in partidos}
    inv: dict[int, list[float]] = {k: [] for k in partidos}
    for _ in range(repartos):
        pos = _posiciones_al_azar(m, rng)
        for k in partidos:
            a = np.add.reduceat(m.x * (pos < k)[:, None], m.inicio)
            b = np.add.reduceat(m.x * ((pos >= k) & (pos < 2 * k))[:, None], m.inicio)
            v = pd.DataFrame({"a": _valores(a), "b": _valores(b), "t": temporada})
            ok = v.a.notna() & v.b.notna()
            c = v[ok] - v[ok].groupby("t")[["a", "b"]].transform("mean")
            rs[k].append(np.corrcoef(c.a, c.b)[0, 1])
            inv[k].append(np.mean([1 / a[ok, 2], 1 / b[ok, 2]]))
    return pd.DataFrame(
        {
            "partidos": partidos,
            "n": [1 / np.mean(inv[k]) for k in partidos],
            "r": [np.mean(rs[k]) for k in partidos],
        }
    )
