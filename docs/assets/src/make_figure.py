#!/usr/bin/env python3
"""Static README figure: share of test recordings whose nearest training
neighbour is the same subject, naive vs honest split.

Usage (from the repo root, with the matplotlib venv):

  docs/assets/.venv/bin/python docs/assets/src/make_figure.py \
    examples/parkinsons-group-leakage/results/mechanism_check.csv \
    docs/assets

Reads the two percentages from mechanism_check.csv (never hard-codes them)
and writes mechanism_nearest_neighbour.png (1600x900),
mechanism_nearest_neighbour.svg and mechanism_nearest_neighbour@2x.png
(3200x1800) into the output directory.

Requires matplotlib and static Geist instances in docs/assets/fonts/
(Regular and SemiBold, produced with fonttools varLib.instancer). That
directory is gitignored.
"""
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "path"
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

ACCENT = "#0d7480"
INK = "#1b2a31"
MUTED = "#556870"
BG = "#f7f9fa"
TRACK = "#e3eaec"
RULE = "#d3dde0"

# Static instances of the Geist variable fonts (see regenerate.sh).
FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
SANS = "Geist"
MONO = "Geist Mono"


def _load_fonts() -> None:
    faces = sorted(FONT_DIR.glob("*.ttf"))
    if not faces:
        raise SystemExit(
            f"No .ttf files in {FONT_DIR}. Build static Geist instances "
            "with fonttools varLib.instancer (see docs/assets/src/regenerate.sh)."
        )
    for path in faces:
        font_manager.fontManager.addfont(str(path))
    expected = {
        (SANS, 400): "Regular",
        (SANS, 600): "SemiBold",
        (MONO, 400): "Regular",
        (MONO, 600): "SemiBold",
    }
    for (family, weight), style in expected.items():
        found = Path(
            font_manager.findfont(
                font_manager.FontProperties(family=family, weight=weight),
                fallback_to_default=False,
            )
        )
        if style.lower() not in found.name.lower():
            raise SystemExit(
                f"matplotlib resolved {family} weight {weight} to {found}, "
                f"which is not the {style} instance."
            )


def read_values(path: Path) -> dict[str, float]:
    with path.open(newline="") as fh:
        values = {
            row["protocol"]: float(row["same_subject_nearest_neighbour_pct"])
            for row in csv.DictReader(fh)
        }
    missing = [key for key in ("naive", "honest") if key not in values]
    if missing:
        raise SystemExit(f"{path} is missing protocol rows: {', '.join(missing)}")
    return values


def draw(vals: dict[str, float], out: Path) -> None:
    W, H = 1600, 900
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)

    def text(x, y, s, size, color=INK, weight=400, family=SANS, ha="left", va="baseline"):
        return fig.text(
            x / W,
            1 - y / H,
            s,
            fontsize=size * 0.72,
            color=color,
            fontfamily=family,
            fontweight=weight,
            ha=ha,
            va=va,
        )

    L, R = 110, 1490

    # Header
    text(L, 118, "Nearest training neighbour is the same person", 54, INK, 600)
    text(
        L,
        178,
        f"for {vals['naive']:.1f}% of test recordings in the naive row split, "
        f"{vals['honest']:.1f}% in the honest subject-disjoint split.",
        34,
        MUTED,
        400,
    )

    # Plot geometry
    label_x = L
    bar_x0 = 560
    bar_x1 = 1330
    span = bar_x1 - bar_x0
    top = 300
    row_h = 190
    bar_h = 84

    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    ax.set_facecolor("none")

    # Axis ticks 0..100
    axis_top = top - 30
    axis_bottom = top + row_h + bar_h + 34
    for t in (0, 25, 50, 75, 100):
        x = bar_x0 + span * t / 100
        ax.plot([x, x], [axis_top, axis_bottom], color=RULE, lw=1.5, zorder=1)
        text(x, axis_bottom + 40, f"{t}%", 24, MUTED, 400, MONO, ha="center")

    rows = [
        ("naive", "Naive split", ["random rows; the same", "subject can be in train and test"], ACCENT),
        ("honest", "Honest split", ["subject-disjoint; a subject", "is never on both sides"], MUTED),
    ]
    for i, (key, name, sub, color) in enumerate(rows):
        y = top + i * row_h
        v = vals[key]
        text(label_x, y + bar_h / 2 - 4, name, 38, INK, 600)
        for j, line in enumerate(sub):
            text(label_x, y + bar_h / 2 + 36 + j * 30, line, 22, MUTED, 400)
        # track
        ax.add_patch(
            FancyBboxPatch(
                (bar_x0, y),
                span,
                bar_h,
                boxstyle="round,pad=0,rounding_size=8",
                fc=TRACK,
                ec="none",
                zorder=2,
            )
        )
        w = span * v / 100
        if w > 0:
            ax.add_patch(
                FancyBboxPatch(
                    (bar_x0, y),
                    max(w, 8),
                    bar_h,
                    boxstyle="round,pad=0,rounding_size=8",
                    fc=color,
                    ec="none",
                    zorder=3,
                )
            )
        text(
            bar_x1 + 34,
            y + bar_h / 2 + 16,
            f"{v:.1f}%",
            52,
            color if v > 0 else INK,
            600,
            MONO,
        )

    # Source
    ax.plot([L, R], [800, 800], color=RULE, lw=1.5)
    text(
        L,
        846,
        "Source: results/mechanism_check.csv, examples/parkinsons-group-leakage (mad-science).",
        21,
        MUTED,
    )
    text(
        L,
        878,
        "Data: UCI Parkinson's Disease Classification (Sakar et al., 2018), CC BY 4.0. "
        "n = 756 recordings, 252 subjects; 10 repeats x 5 folds.",
        21,
        MUTED,
    )

    fig.savefig(out / "mechanism_nearest_neighbour.png", dpi=100, facecolor=BG)
    fig.savefig(out / "mechanism_nearest_neighbour.svg", facecolor=BG)
    fig.savefig(out / "mechanism_nearest_neighbour@2x.png", dpi=200, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(
            "usage: make_figure.py <path/to/results/mechanism_check.csv> <out_dir>"
        )
    _load_fonts()
    csv_path = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    draw(read_values(csv_path), out_dir)
