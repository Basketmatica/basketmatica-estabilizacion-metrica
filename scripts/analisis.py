"""Análisis completo: umbrales, sensibilidad, prueba predictiva y gancho. Regenera outputs/."""

from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")  # un hilo por proceso: el reparto es por métrica
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd

from estabilizacion import mitades as mt
from estabilizacion import prediccion as pr
from estabilizacion.datos import RUTA_DATOS, TEMPORADAS, cargar, con_contexto
from estabilizacion.metricas import METRICAS, POR_CLAVE, matrices

SALIDA = Path(__file__).resolve().parents[1] / "outputs"
REPARTOS, REPARTOS_SENS, REMUESTREOS = 1000, 200, 2000
PARTIDOS_CURVA = [2, 4, 6, 8, 10, 12, 15]
PARTIDOS_PRUEBA = [5, 10, 15]
TEMPORADA_GANCHO, MINIMO_GANCHO = "2026_27", 40


def _entre_temporadas(m: mt.Muestra, tau2: float) -> dict:
    """Mismo jugador en dos temporadas seguidas: r y parte de τ² que se conserva."""
    i = m.info.assign(c=m.info.valor - m.info.groupby("season").valor.transform("mean"))
    v = i.set_index(["season", "player_id"]).c
    pares = [
        (v[a][j], v[b][j])
        for a, b in pairwise(TEMPORADAS)
        if a in v.index and b in v.index
        for j in sorted(set(v[a].index) & set(v[b].index))
    ]
    x, y = np.array(pares).T
    return {
        "pares": len(x),
        "r": float(np.corrcoef(x, y)[0, 1]),
        "conservado": float(np.cov(x, y)[0, 1] / tau2) if tau2 > 0 else None,
    }


def analizar_metrica(clave: str, d: pd.DataFrame) -> dict:
    met = POR_CLAVE[clave]
    x = matrices(d, met)
    m = mt.preparar(d, x, met.minimo)
    acc = mt.repartir(m, REPARTOS)
    liga = mt.estimar(acc, m.info, remuestreos=REMUESTREOS)
    puesto = mt.estimar(acc, m.info, por_puesto=True, remuestreos=REMUESTREOS)

    def variante(minimo: float = met.minimo, ponderar: bool = True) -> float:
        otra = mt.preparar(d, x, minimo)
        return mt.estimar(
            mt.repartir(otra, REPARTOS_SENS, ponderar=ponderar), otra.info, remuestreos=1
        ).m

    def sin(*temporadas: str) -> float:
        g = np.where(m.info.season.isin(temporadas), -1, mt.grupos(m.info))
        tau2, sigma2 = mt.componentes(acc, g)
        return float(sigma2[0] / tau2[0]) if tau2[0] > 0 else np.inf

    sensibilidad = {
        "minimo_mitad": variante(met.minimo / 2),
        "minimo_doble": variante(met.minimo * 2),
        "sin_ponderar": variante(ponderar=False),
        "cronologico": mt.estimar(mt.cronologicas(m), m.info, remuestreos=1).m,
        "sin_2025_26": sin("2025_26"),
        "sin_2019_20_y_2020_21": sin("2019_20", "2020_21"),
    }

    fijos = m.tam >= 2 * max(PARTIDOS_CURVA)
    filas = np.repeat(fijos, m.tam)
    cohorte = mt.Muestra(
        m.x[filas],
        np.r_[0, np.cumsum(m.tam[fijos])[:-1]],
        m.tam[fijos],
        m.info[fijos].reset_index(drop=True),
    )
    curva = mt.curva_observada(cohorte, PARTIDOS_CURVA)
    curva["prevista"] = curva.n / (curva.n + liga.m)

    todos = mt.preparar(d, x, 0, pj_minimo=1)
    prueba = []
    for s in TEMPORADAS:
        media = x[(d.season != s).to_numpy()].sum(axis=0)
        media = media[0] / media[1]
        for n in PARTIDOS_PRUEBA:
            v = pr.primeros_y_resto(todos, n, met.minimo)
            prueba.append(
                {"metrica": clave, "season": s, "partidos": n}
                | pr.evaluar(v[v.season == s], sin(s), media)
            )

    por_partido = m.info.n / m.info.pj
    total = x.sum(axis=0)
    return {
        "clave": clave,
        "nombre": met.nombre,
        "unidad": met.unidad,
        "minimo": met.minimo,
        "jugadores_temporada": len(m),
        "jugadores": int(m.info.player_id.nunique()),
        "media_liga": float(total[0] / total[1]),
        "tau": float(np.sqrt(max(liga.tau2, 0))),
        "liga": liga.__dict__ | {"n_07": mt.umbral(liga.m, 0.7)},
        "puesto": puesto.__dict__
        | {"n_07": mt.umbral(puesto.m, 0.7), "jugadores_temporada": int(m.info.position.count())},
        "n_por_partido": float(por_partido.median()),
        "partidos_05": float(liga.m / por_partido.median()),
        "partidos_07": float(mt.umbral(liga.m, 0.7) / por_partido.median()),
        "n_mediana": float(m.info.n.median()),
        "n_maxima": float(m.info.n.max()),
        "llegan_05": float((m.info.n >= liga.m).mean()),
        "llegan_07": float((m.info.n >= mt.umbral(liga.m, 0.7)).mean()),
        "sensibilidad": sensibilidad,
        "curva": curva.to_dict("records"),
        "cohorte_curva": len(cohorte),
        "entre_temporadas": _entre_temporadas(m, liga.tau2),
        "prueba": prueba,
    }


def analizar(d: pd.DataFrame, claves: list[str] | None = None, procesos: int = 7) -> list[dict]:
    d = con_contexto(d)
    claves = claves or [m.clave for m in METRICAS]
    with ProcessPoolExecutor(procesos) as ex:
        return list(ex.map(analizar_metrica, claves, [d] * len(claves)))


def resumen_prueba(filas: pd.DataFrame) -> dict:
    """Error medio y temporadas en las que gana el dato corregido, por métrica y N."""
    out: dict[str, dict] = {}
    for (clave, n), g in filas.groupby(["metrica", "partidos"], sort=False):
        out.setdefault(clave, {})[str(n)] = {
            "bruto": g.bruto.mean(),
            "corregido": g.corregido.mean(),
            "media": g["media"].mean(),
            "gana_a_bruto": int((g.corregido < g.bruto).sum()),
            "gana_a_media": int((g.corregido < g["media"]).sum()),
            "temporadas": len(g),
        }
    return out


def gancho(triple: dict) -> dict | None:
    """Líder de 3P% de la temporada en curso, con la regla del preregistro."""
    if not (RUTA_DATOS / f"acb_jugador_partido_{TEMPORADA_GANCHO}.parquet").exists():
        return None
    d = cargar([TEMPORADA_GANCHO])
    g = d.groupby(["player_id", "player_name"], as_index=False)[["fg3_made", "fg3_att"]].sum()
    g = g[g.fg3_att >= MINIMO_GANCHO].assign(p=lambda t: t.fg3_made / t.fg3_att)
    lider = g.sort_values(["p", "fg3_att"], ascending=False).iloc[0]
    m, media = triple["liga"]["m"], float(d.fg3_made.sum() / d.fg3_att.sum())
    n = int(lider.fg3_att)
    return {
        "jugador": lider.player_name,
        "equipo": d[d.player_id == lider.player_id].sort_values("date").team.iloc[-1],
        "metidos": int(lider.fg3_made),
        "intentos": n,
        "valor": float(lider.p),
        "jornada": int(d.jornada.max()),
        "hasta": str(d.date.max().date()),
        "candidatos": len(g),
        "media_liga": media,
        "fiabilidad": n / (n + m),
        "corregido": float(pr.corregir(lider.p, n, media, m)),
        "semiancho_90": 1.645 * triple["tau"] * float(np.sqrt(m / (n + m))),
    }


def _limpio(o):
    if isinstance(o, dict):
        return {k: _limpio(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_limpio(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float):
        return round(o, 6) if np.isfinite(o) else None
    return o


def guardar(res: list[dict], d: pd.DataFrame, salida: Path = SALIDA) -> dict:
    (salida / "tablas").mkdir(parents=True, exist_ok=True)
    prueba = pd.DataFrame([f for r in res for f in r["prueba"]])
    todo = {
        "datos": {
            "temporadas": len(TEMPORADAS),
            "partidos": int(d.game_id.nunique()),
            "jugadores": int(d.player_id.nunique()),
            "jugadores_temporada": int(d.groupby("season").player_id.nunique().sum()),
            "max_triples_temporada": int(d.groupby(["season", "player_id"]).fg3_att.sum().max()),
        },
        "metricas": {r["clave"]: {k: v for k, v in r.items() if k != "prueba"} for r in res},
        "prueba": resumen_prueba(prueba),
    }
    if "3P%" in todo["metricas"]:
        todo["gancho"] = gancho(todo["metricas"]["3P%"])
    umbrales = {
        r["clave"]: {
            "unidad": r["unidad"],
            "m": r["liga"]["m"] if r["liga"]["distinguible"] else None,
            "ic90": [r["liga"]["m_bajo"], r["liga"]["m_alto"]],
            "n_07": r["liga"]["n_07"] if r["liga"]["distinguible"] else None,
            "m_puesto": r["puesto"]["m"] if r["puesto"]["distinguible"] else None,
            "media_liga": r["media_liga"],
            "tau": r["tau"],
        }
        for r in res
    }
    for nombre, datos in (("resultados", todo), ("umbrales", umbrales)):
        texto = json.dumps(_limpio(datos), ensure_ascii=False, indent=1)
        (salida / f"{nombre}.json").write_text(texto + "\n", encoding="utf-8")

    plano = [
        {
            "metrica": r["clave"], "unidad": r["unidad"], "umbral_05": r["liga"]["m"],
            "ic90_bajo": r["liga"]["m_bajo"], "ic90_alto": r["liga"]["m_alto"],
            "umbral_07": r["liga"]["n_07"], "partidos_05": r["partidos_05"],
            "partidos_07": r["partidos_07"], "umbral_05_puesto": r["puesto"]["m"],
            "ic90_bajo_puesto": r["puesto"]["m_bajo"], "ic90_alto_puesto": r["puesto"]["m_alto"],
            "llegan_05": r["llegan_05"], "llegan_07": r["llegan_07"],
            "media_liga": r["media_liga"], "tau": r["tau"],
            "jugadores_temporada": r["jugadores_temporada"],
        }
        for r in res
    ]  # fmt: skip
    tablas = {
        "umbrales": pd.DataFrame(plano),
        "sensibilidad": pd.DataFrame(
            [{"metrica": r["clave"], "oficial": r["liga"]["m"]} | r["sensibilidad"] for r in res]
        ),
        "curvas": pd.DataFrame([{"metrica": r["clave"]} | c for r in res for c in r["curva"]]),
        "prueba_predictiva": prueba,
        "entre_temporadas": pd.DataFrame(
            [{"metrica": r["clave"]} | r["entre_temporadas"] for r in res]
        ),
    }
    for nombre, t in tablas.items():
        t.round(6).to_csv(salida / "tablas" / f"{nombre}.csv", index=False)
    return todo


def main() -> None:
    d = cargar()
    guardar(analizar(d), d)
    print(f"outputs/ regenerado en {SALIDA}")


if __name__ == "__main__":
    main()
