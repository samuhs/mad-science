"""Chart style and helpers shared by the notebooks.

Needs matplotlib (requirements-notebooks.txt). The scripts do not import it.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

# Light against dark, circle against square: the pair also reads in greyscale.
PROTOCOL_STYLE = {
    "naive": {"color": "#E69F00", "marker": "o"},
    "honest": {"color": "#0072B2", "marker": "s"},
}
PROTOCOL_LABEL = {"naive": "Row split (naive)", "honest": "Subject split (honest)"}


def use_chart_style() -> None:
    plt.rcParams.update({
        "figure.dpi": 120,
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def plot_rates(ax, rates: dict[str, np.ndarray], pooled: dict[str, float], unit: str) -> None:
    """One dot per split, spread vertically only to separate them; black line = pooled rate."""
    for row, protocol in enumerate(("naive", "honest")):
        values = rates[protocol]
        low, high = values.min(), values.max()
        # Identical values need no spread; stacked, they would look like a bar.
        offsets = np.linspace(-0.25, 0.25, len(values)) if low < high else np.zeros(len(values))
        ax.scatter(values, row + offsets, s=30, alpha=0.7, edgecolors="white", linewidths=0.5,
                   **PROTOCOL_STYLE[protocol])
        if low < high:  # a line over identical values would hide them
            ax.plot(pooled[protocol], row, "|", color="black", markersize=30, markeredgewidth=2)
        spread = f"in every {unit}" if low == high else f"({unit}s: {low:.1f} to {high:.1f}%)"
        on_right = pooled[protocol] < 50
        ax.annotate(f"{pooled[protocol]:.1f}% {spread}", (high if on_right else low, row),
                    xytext=(10 if on_right else -10, 0), textcoords="offset points",
                    ha="left" if on_right else "right", va="center")
    ax.set_yticks([0, 1], [PROTOCOL_LABEL["naive"], PROTOCOL_LABEL["honest"]])
    ax.set_ylim(1.5, -0.5)
    ax.set_xlim(-2, 102)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
