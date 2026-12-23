"""Chart style and helpers shared by the notebooks.

Needs matplotlib (requirements-notebooks.txt). The scripts do not import it.
"""

from __future__ import annotations

import matplotlib.pyplot as plt

# Different lightness and marker, so the arms also read in greyscale.
ARM_STYLE = {
    "baseline": {"color": "#0072B2", "marker": "s"},
    "smote": {"color": "#E69F00", "marker": "o"},
    "random_oversampling": {"color": "0.6", "marker": "^"},
}
ARM_LABEL = {
    "baseline": "Original data",
    "smote": "SMOTE",
    "random_oversampling": "Random oversampling",
}


def use_chart_style() -> None:
    plt.rcParams.update({
        "figure.dpi": 120,
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def interval(ax, cell: dict, row: float, **style) -> None:
    """Estimate with its 95% interval on one row."""
    low, high = cell["estimate"] - cell["ci_low"], cell["ci_high"] - cell["estimate"]
    ax.errorbar(cell["estimate"], row, xerr=[[low], [high]], linestyle="none", capsize=3, markersize=6, **style)


def mark_gain(ax, min_gain: float) -> None:
    """Lines at no gain and at the minimum meaningful gain."""
    ax.axvline(0, color="0.6", linewidth=1)
    ax.axvline(min_gain, color="black", linewidth=1, linestyle="--")
    ax.annotate(f"minimum gain {min_gain:+.2f}", (min_gain, 1), xycoords=("data", "axes fraction"),
                xytext=(-4, -2), textcoords="offset points", ha="right", va="top")
