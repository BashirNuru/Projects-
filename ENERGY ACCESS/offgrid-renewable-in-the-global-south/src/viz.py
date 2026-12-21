"""viz.py - one consistent chart style for the project (matplotlib, static PNG, light mode)."""
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

FIG_DIR = Path(__file__).resolve().parents[1] / "figures"

# Categorical slots, always assigned in this fixed order (colour-blind validated order)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b4b4b4"
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e6e6e6"
SEQ = "#257de0"  # single-hue for magnitude bars

# Colour follows the entity everywhere in the project
TECH_COLORS = {"Solar energy": SERIES[0], "Bioenergy": SERIES[1],
               "Hydropower (excl. Pumped Storage)": SERIES[2], "Wind energy": SERIES[3]}
REGION_COLORS = {"Asia": SERIES[0], "Africa": SERIES[1], "South America": SERIES[2],
                 "Middle East": SERIES[3], "Central America and the Caribbean": SERIES[4],
                 "Oceania": SERIES[5]}


def setup():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "figure.facecolor": "white",
        "axes.facecolor": "white", "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
        "xtick.color": TEXT2, "ytick.color": TEXT2, "xtick.major.size": 0, "ytick.major.size": 0,
        "font.size": 10, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.titlepad": 24, "legend.frameon": False, "lines.linewidth": 2,
        "font.family": "DejaVu Sans",
    })


def title(ax, main, sub=None):
    ax.set_title(main, color=TEXT)
    if sub:
        ax.text(0, 1.015, sub, transform=ax.transAxes, color=TEXT2, fontsize=9.5, va="bottom")
    if ax.get_xlim()[0] > 1900:  # a time axis: whole years only
        ax.xaxis.set_major_locator(mtick.MaxNLocator(integer=True))


def end_labels(ax, items, x, min_gap_frac=0.045, **kw):
    """Direct labels at line ends, nudged apart so they never overlap.
    items: list of (label, y_value, color)."""
    lo, hi = ax.get_ylim(); gap = (hi - lo) * min_gap_frac
    items = sorted(items, key=lambda t: t[1])
    ys = []
    for _, y, _ in items:
        ys.append(max(y, ys[-1] + gap) if ys else y)
    for (lab, _, col), y in zip(items, ys):
        ax.text(x, y, lab, va="center", fontsize=8.5, color=col, **kw)


def source(fig, text="Source: IRENA (2025), Off-grid Renewable Energy Statistics 2025. Analysis: Bashir Omondi Nuru"):
    fig.text(0.01, 0.005, text, fontsize=7.5, color=TEXT2, ha="left", va="bottom")


def thousands(ax, axis="y"):
    fmt = mtick.FuncFormatter(lambda v, _: f"{v:,.0f}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


def save(fig, name):
    FIG_DIR.mkdir(exist_ok=True)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG_DIR / f"{name}.png", bbox_inches="tight", facecolor="white")
    return FIG_DIR / f"{name}.png"


def hbar(ax, labels, values, color=SEQ, fmt="{:,.0f}", highlight=None):
    """Horizontal ranked bar with value labels; optional highlight of one label."""
    cols = [SERIES[1] if (highlight and l == highlight) else color for l in labels]
    bars = ax.barh(labels, values, color=cols, height=0.65)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
    m = max(values) if len(values) else 1
    for b, v in zip(bars, values):
        ax.text(b.get_width() + m * 0.01, b.get_y() + b.get_height() / 2, fmt.format(v),
                va="center", fontsize=8.5, color=TEXT)
    ax.set_xlim(0, m * 1.15)
    return bars
