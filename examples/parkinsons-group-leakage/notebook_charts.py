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


def _spread(values: np.ndarray, width: float = 2.0, step: float = 0.045) -> np.ndarray:
    """Vertical offsets, centred on 0, so that no dot hides another."""
    if len(values) <= 10:
        return np.linspace(-0.3, 0.3, len(values))
    offsets = np.zeros(len(values))
    bins = np.round(values / width)
    for group in np.unique(bins):
        members = np.flatnonzero(bins == group)
        offsets[members] = (np.arange(len(members)) - (len(members) - 1) / 2) * step
    return offsets


def plot_rates(ax, rates: dict[str, np.ndarray], pooled: dict[str, float], unit: str) -> None:
    """One dot per split, equal values spread vertically; black triangle = pooled rate."""
    for row, protocol in enumerate(("naive", "honest")):
        values = rates[protocol]
        low, high = values.min(), values.max()
        # One value for every split needs no spread; stacked, the dots would look like a bar.
        offsets = _spread(values) if low < high else np.zeros(len(values))
        ax.scatter(values, row + offsets, s=30 if len(values) <= 10 else 12, edgecolors="none",
                   **PROTOCOL_STYLE[protocol])
        if low < high:  # above the dots, so it hides none of them
            ax.plot(pooled[protocol], row - 0.45, "v", color="black", markersize=6)
        spread = f"in every {unit}" if low == high else f"({unit}s: {low:.1f} to {high:.1f}%)"
        on_right = pooled[protocol] < 50
        ax.annotate(f"{pooled[protocol]:.1f}% {spread}", (high if on_right else low, row),
                    xytext=(10 if on_right else -10, 0), textcoords="offset points",
                    ha="left" if on_right else "right", va="center")
    ax.set_yticks([0, 1], [PROTOCOL_LABEL["naive"], PROTOCOL_LABEL["honest"]])
    ax.set_ylim(1.4, -0.6)
    ax.set_xlim(-2, 102)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
