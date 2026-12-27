"""Shared chart styling."""
from pathlib import Path
import matplotlib.pyplot as plt

FIG = Path(__file__).resolve().parents[1] / "figures"
BLUE, ORANGE, AQUA, GREY, LIGHT = "#257de0", "#f47230", "#00b894", "#9a9a9a", "#dcdcdc"
INK, SUB = "#191919", "#666666"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c8c8c8", "axes.labelcolor": SUB,
    "xtick.color": SUB, "ytick.color": SUB, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#ececec", "grid.linewidth": .8, "axes.axisbelow": True, "legend.frameon": False,
    "figure.dpi": 100, "savefig.dpi": 180, "savefig.bbox": "tight", "savefig.facecolor": "white"})


def finish(fig, name, title, subtitle, source="Source: EFW 2023 Africa edition (World Bank and UNESCO, 2024); values read from the report's charts."):
    w, h = fig.get_size_inches()
    fig.tight_layout()
    fig.text(0.01, 1 + .36 / h, title, fontsize=13, fontweight="bold", va="bottom")
    fig.text(0.01, 1 + .09 / h, subtitle, fontsize=9.5, color=SUB, va="bottom")
    fig.text(0.01, -.06 / h, source, fontsize=7.5, color=SUB, va="top")
    fig.savefig(FIG / f"{name}.png")
    plt.show()
