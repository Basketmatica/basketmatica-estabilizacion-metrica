"""Figuras del artículo (paleta Basketmática: tinta, papel y teja).

Un único acento para lo que importa y gris para el contexto. Nunca verde/rojo. Todas las figuras se
dibujan solo con `resultados.json`, así que no pueden contradecir a las tablas.
"""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

INK, PAPER, RULE = "#1A1A1A", "#FAF8F3", "#D9D4C7"
ACENTO, ACENTO_TXT = "#BE7A2F", "#98642A"
GRIS = "#6B6B6B"
TEMPORADA = 34  # partidos de una liga regular de 18 equipos
MARCAS = [1, 2, 5, 10, 20, 34, 70, 150, 300]


def estilo() -> None:
    mpl.rcParams.update(
        {
            "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
            "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
            "xtick.color": INK, "ytick.color": INK, "grid.color": RULE,
            "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "IBM Plex Sans", "Helvetica Neue", "Arial", "DejaVu Sans"],
            "axes.spines.top": False, "axes.spines.right": False,
            "axes.titlelocation": "left", "axes.titleweight": "bold", "axes.titlesize": 13,
            "axes.grid": True, "axes.axisbelow": True, "grid.linewidth": 0.5,
            "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
        }
    )  # fmt: skip


def _coma(x: float, nd: int = 1) -> str:
    return f"{x:.{nd}f}".replace(".", ",").replace("-", "−")


def _partidos(x: float) -> str:
    return _coma(x, 1 if x < 9.95 else 0)


def _nota(fig: Figure, texto: str) -> None:
    lineas = texto.count("\n") + 1
    alto = fig.get_size_inches()[1]
    fig.tight_layout(rect=(0, (0.1 + 0.16 * lineas) / alto, 1, 1))
    fig.text(0.01, 0.06 / alto, texto, ha="left", va="bottom", fontsize=8, color=GRIS)


def _eje_partidos(ax, maximo: float) -> None:
    """Eje logarítmico en partidos, con la temporada completa marcada."""
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(FixedLocator([v for v in MARCAS if v <= maximo * 1.3]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax.axvline(TEMPORADA, color=INK, lw=1)
    ax.grid(axis="y", visible=False)


def _ordenadas(metricas: dict) -> list[dict]:
    """De más lenta a más rápida, para que la más rápida quede arriba."""
    return sorted(metricas.values(), key=lambda r: -(r["partidos_05"] or np.inf))


def fig_umbrales(metricas: dict) -> Figure:
    """Partidos de un jugador típico hasta fiabilidad 0,5 (con IC90) y 0,7."""
    estilo()
    filas = _ordenadas(metricas)
    fig, ax = plt.subplots(figsize=(7, 5.8))
    maximo = 0.0
    for y, r in enumerate(filas):
        v = r["n_por_partido"]
        lo, hi = r["liga"]["m_bajo"] / v, r["liga"]["m_alto"] / v
        ax.plot([lo, hi], [y, y], color=ACENTO, lw=2.5, solid_capstyle="round", zorder=2)
        ax.plot(r["partidos_05"], y, "o", ms=9, color=ACENTO, mec=PAPER, mew=1.5, zorder=4)
        ax.plot(r["partidos_07"], y, "o", ms=7, color=PAPER, mec=GRIS, mew=1.6, zorder=3)
        maximo = max(maximo, r["partidos_07"], hi)
        ax.text(1.015, y, _partidos(r["partidos_05"]), transform=ax.get_yaxis_transform(),
                va="center", fontsize=9.5, color=ACENTO_TXT, fontweight="bold")  # fmt: skip
    _eje_partidos(ax, maximo)
    ax.set_yticks(range(len(filas)), [r["clave"] for r in filas])
    ax.set_ylim(-0.7, len(filas) + 0.5)
    ax.text(TEMPORADA * 0.95, len(filas) - 0.1, "una temporada", ha="right", fontsize=8.5)
    ax.set_xlabel("Partidos de un jugador típico (escala logarítmica)")
    ax.set_title("Cuántos partidos pide cada métrica en la ACB")
    ax.plot([], [], "o", ms=9, color=ACENTO, label="Fiabilidad 0,5")
    ax.plot([], [], "o", ms=7, color=PAPER, mec=GRIS, mew=1.6, label="Fiabilidad 0,7")
    ax.legend(loc="lower left", fontsize=9)
    _nota(fig, "Línea: intervalo al 90% del umbral de 0,5. A la derecha, los partidos hasta 0,5.\n"
               "Liga regular ACB, 2016/17 a 2025/26.")  # fmt: skip
    return fig


def fig_curvas(metricas: dict, claves: list[str]) -> Figure:
    """Fiabilidad según los partidos jugados: modelo (línea) y correlación observada (puntos)."""
    estilo()
    fig, ax = plt.subplots(figsize=(7, 4.8))
    x = np.linspace(0, TEMPORADA, 200)
    ax.axhline(0.5, color=INK, lw=1)
    ax.text(19.5, 0.515, "tanta señal como ruido", ha="center", fontsize=8.5)
    for k, clave in enumerate(claves):
        r = metricas[clave]
        c = r["curva"]
        # partidos de esa cohorte: n es la media armónica, la que usa el contraste
        m = r["liga"]["m"] / np.mean([p["n"] / p["partidos"] for p in c])
        color, texto = (ACENTO, ACENTO_TXT) if k == 0 else (GRIS, INK)
        ax.plot(x, x / (x + m), color=color, lw=2.4 if k == 0 else 1.6)
        ax.plot([p["partidos"] for p in c], [p["r"] for p in c], "o", ms=6, color=color,
                mec=PAPER, mew=1, zorder=3)  # fmt: skip
        ax.text(TEMPORADA + 0.6, TEMPORADA / (TEMPORADA + m), clave, va="center", fontsize=10,
                color=texto, fontweight="bold")  # fmt: skip
    ax.set_xticks([0, 5, 10, 15, 20, 25, 30, 34])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "0,25", "0,5", "0,75", "1"])
    ax.set_xlim(0, TEMPORADA)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Partidos jugados")
    ax.set_ylabel("Fiabilidad")
    ax.set_title("El 3P% no llega a la mitad ni con la temporada completa")
    _nota(fig, "Línea: lo que predice el modelo. Puntos: correlación observada entre dos grupos de "
               "partidos del\nmismo jugador, con quienes jugaron 30 o más.")  # fmt: skip
    return fig


def fig_puesto(metricas: dict) -> Figure:
    """Umbral frente a toda la liga y frente a los del mismo puesto."""
    estilo()
    filas = _ordenadas(metricas)
    fig, ax = plt.subplots(figsize=(7, 5.6))
    maximo = 0.0
    for y, r in enumerate(filas):
        a, b = r["partidos_05"], r["puesto"]["m"] / r["n_por_partido"]
        maximo = max(maximo, a, b)
        ax.plot([a, b], [y, y], color=RULE, lw=3, zorder=1)
        ax.plot(a, y, "o", ms=8, color=GRIS, mec=PAPER, mew=1.5, zorder=3)
        ax.plot(b, y, "o", ms=9, color=ACENTO, mec=PAPER, mew=1.5, zorder=4)
    _eje_partidos(ax, maximo)
    ax.set_yticks(range(len(filas)), [r["clave"] for r in filas])
    ax.set_ylim(-0.7, len(filas) + 0.5)
    ax.text(TEMPORADA * 0.95, len(filas) - 0.1, "una temporada", ha="right", fontsize=8.5)
    ax.set_xlabel("Partidos hasta fiabilidad 0,5 (escala logarítmica)")
    ax.set_title("Comparar dentro del puesto casi siempre pide más muestra")
    ax.plot([], [], "o", ms=8, color=GRIS, label="Frente a toda la liga")
    ax.plot([], [], "o", ms=9, color=ACENTO, label="Frente a los de su puesto")
    ax.legend(loc="lower left", fontsize=9)
    _nota(fig, "Puestos según acb.com: base, escolta, alero, ala-pívot y pívot.")
    return fig


def fig_prueba(prueba: dict, partidos: int = 10) -> Figure:
    """Error del dato en bruto y del corregido, con la media de la liga como 100."""
    estilo()
    filas = []
    for clave, por_n in prueba.items():
        p = por_n[str(partidos)]
        filas.append((clave, 100 * p["bruto"] / p["media"], 100 * p["corregido"] / p["media"]))
    filas.sort(key=lambda f: f[1])
    fig, ax = plt.subplots(figsize=(7, 5.6))
    ax.axvline(100, color=INK, lw=1)
    for y, (_, bruto, corregido) in enumerate(filas):
        ax.plot([bruto, corregido], [y, y], color=RULE, lw=3, zorder=1)
        ax.plot(bruto, y, "o", ms=8, color=GRIS, mec=PAPER, mew=1.5, zorder=3)
        ax.plot(corregido, y, "o", ms=9, color=ACENTO, mec=PAPER, mew=1.5, zorder=4)
    ax.set_yticks(range(len(filas)), [f[0] for f in filas])
    ax.set_ylim(-0.7, len(filas) + 0.5)
    ax.text(101.5, len(filas) - 0.1, "decir la media de la liga = 100", fontsize=8.5)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Error al predecir el resto de la temporada (menos es mejor)")
    peor = sum(f[1] > 100 for f in filas)
    ax.set_title(f"Tras {partidos} partidos, {peor} de {len(filas)} datos fallan más que la media")
    ax.plot([], [], "o", ms=8, color=GRIS, label="Dato en bruto")
    ax.plot([], [], "o", ms=9, color=ACENTO, label="Dato corregido")
    ax.legend(loc="lower right", fontsize=9)
    _nota(
        fig, "Error medio de diez temporadas. En cada una, la corrección se calibra con las otras."
    )
    return fig
