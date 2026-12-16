#!/usr/bin/env bash
# Regenerate the mad-science README assets from the example's committed results.
# Usage (from the repo root):
#   bash docs/assets/src/regenerate.sh
# Local only: never pushes, and never downloads the UCI dataset.
# `python run_experiment.py --summary-only` reads results/ and uses only the
# Python standard library.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ASSETS="$(cd "$HERE/.." && pwd)"
REPO="$(cd "$ASSETS/../.." && pwd)"
cd "$REPO"

EX="$REPO/examples/parkinsons-group-leakage"
VENV="${VENV:-$ASSETS/.venv}"
FONT_DIR="${FONT_DIR:-$ASSETS/fonts}"

# One-time setup (fonts stay in docs/assets/fonts/, which is gitignored;
# do not commit them unless the Geist OFL license is committed alongside):
#   python3 -m venv docs/assets/.venv
#   docs/assets/.venv/bin/pip install matplotlib fonttools
#   # Geist and Geist Mono variable fonts, then static instances matplotlib
#   # can select by weight (it cannot pick a weight from the variable font):
#   docs/assets/.venv/bin/fonttools varLib.instancer --static --update-name-table \
#     -o docs/assets/fonts/Geist-Regular.ttf Geist-VariableFont_wght.ttf wght=400
#   docs/assets/.venv/bin/fonttools varLib.instancer --static --update-name-table \
#     -o docs/assets/fonts/Geist-SemiBold.ttf Geist-VariableFont_wght.ttf wght=600
#   docs/assets/.venv/bin/fonttools varLib.instancer --static --update-name-table \
#     -o docs/assets/fonts/GeistMono-Regular.ttf GeistMono-VariableFont_wght.ttf wght=400
#   docs/assets/.venv/bin/fonttools varLib.instancer --static --update-name-table \
#     -o docs/assets/fonts/GeistMono-SemiBold.ttf GeistMono-VariableFont_wght.ttf wght=600
# Requires vhs 2.0.1, ttyd 1.7.7, and ffmpeg on PATH.

for tool in vhs ttyd ffmpeg python3 fc-cache; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing $tool on PATH." >&2
    exit 1
  fi
done
if [[ ! -x "$VENV/bin/python" ]]; then
  echo "Missing venv at $VENV (see the setup notes above)." >&2
  exit 1
fi
shopt -s nullglob
fonts=("$FONT_DIR"/*.ttf)
if [[ ${#fonts[@]} -eq 0 ]]; then
  echo "No fonts in $FONT_DIR (see the setup notes above)." >&2
  exit 1
fi

# vhs resolves "Geist Mono" through fontconfig. The files themselves stay
# outside the repo.
mkdir -p "${HOME}/.local/share/fonts/mad-science-geist"
cp "$FONT_DIR"/*.ttf "${HOME}/.local/share/fonts/mad-science-geist/"
fc-cache -f >/dev/null

# Sanity: the summary prints from saved results only.
( cd "$EX" && COLUMNS=80 python3 run_experiment.py --summary-only >/dev/null )

# GIF (records: python run_experiment.py --summary-only, inside the example).
vhs "$HERE/summary.tape"
ffmpeg -v error -y -sseof -0.1 -i "$ASSETS/summary.gif" -update 1 -frames:v 1 "$ASSETS/summary.png"

# Figure. Values come from mechanism_check.csv.
"$VENV/bin/python" "$HERE/make_figure.py" "$EX/results/mechanism_check.csv" "$ASSETS"

ls -la \
  "$ASSETS/summary.gif" \
  "$ASSETS/summary.png" \
  "$ASSETS/mechanism_nearest_neighbour.png" \
  "$ASSETS/mechanism_nearest_neighbour@2x.png" \
  "$ASSETS/mechanism_nearest_neighbour.svg"
