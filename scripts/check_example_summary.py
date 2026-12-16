#!/usr/bin/env python3
"""Check a Parkinson's --summary-only transcript against results/summary.csv.

The printed summary is formatted from results/summary.json. This reads the
committed CSV instead, formats those figures the same way, and requires the
transcript to match. It also rejects ANSI escapes and lines longer than 80
columns. Stdlib plus the example's formatter. It does not train or download.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "parkinsons-group-leakage"
CSV_PATH = EXAMPLE / "results" / "summary.csv"

sys.path.insert(0, str(EXAMPLE))
import run_experiment as exp  # noqa: E402


def _rows() -> dict[tuple[str, str], dict[str, dict[str, str]]]:
    grouped: dict[tuple[str, str], dict[str, dict[str, str]]] = {}
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            grouped.setdefault((row["model"], row["metric"]), {})[row["protocol"]] = row
    return grouped


def _block_after(lines: list[str], header: str) -> list[str]:
    try:
        start = lines.index(header)
    except ValueError:
        raise SystemExit(f"missing header: {header}") from None
    body: list[str] = []
    for line in lines[start + 1 :]:
        if line == "":
            break
        body.append(line)
    return body


def expected_blocks(grouped: dict[tuple[str, str], dict[str, dict[str, str]]]) -> dict[str, list[str]]:
    blocks: dict[str, list[str]] = {}
    for model, title in exp.AUC_MODELS:
        naive = grouped[(model, "roc_auc")]["naive"]
        honest = grouped[(model, "roc_auc")]["honest"]
        gap_cols = ("gap", "gap_ci_low", "gap_ci_high")
        if any(naive[col] != honest[col] for col in gap_cols):
            raise SystemExit(f"CSV gap columns disagree for {model} roc_auc")
        header = f"{title} ROC AUC"
        blocks[header] = [
            exp._metric_line(
                "naive",
                float(naive["estimate"]),
                float(naive["ci_low"]),
                float(naive["ci_high"]),
            ),
            exp._metric_line(
                "honest",
                float(honest["estimate"]),
                float(honest["ci_low"]),
                float(honest["ci_high"]),
            ),
            exp._gap_line(
                float(naive["gap"]),
                float(naive["gap_ci_low"]),
                float(naive["gap_ci_high"]),
            ),
        ]
    bacc: list[str] = []
    for model, name in exp.BACC_MODELS:
        block = grouped[(model, "balanced_accuracy")]
        bacc.append(
            exp._bacc_line(
                name,
                float(block["naive"]["estimate"]),
                float(block["honest"]["estimate"]),
            )
        )
    blocks["Balanced accuracy"] = bacc
    return blocks


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} SUMMARY.txt")
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    if "\x1b" in text:
        raise SystemExit("ANSI escape found in summary output")
    if not text.endswith("\n"):
        raise SystemExit("summary does not end with a newline")
    lines = text.splitlines()
    for number, line in enumerate(lines, start=1):
        if len(line) > exp.MAX_COLUMNS:
            raise SystemExit(f"line {number} is {len(line)} columns: {line}")
    grouped = _rows()
    for header, expected in expected_blocks(grouped).items():
        got = _block_after(lines, header)
        if got != expected:
            raise SystemExit(f"{header} does not match {CSV_PATH.name}\n expected {expected}\n got {got}")
    print(f"summary matches {CSV_PATH.relative_to(ROOT)}")
    for line in _block_after(lines, "HistGradientBoosting ROC AUC"):
        print(line)


if __name__ == "__main__":
    main()
