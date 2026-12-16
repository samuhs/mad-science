"""Committed notebooks must carry aggregate outputs only.

This test reads the .ipynb JSON. It does not download data and does not execute
cells. CI can run it offline.
"""

from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = ROOT / "notebooks"
SUMMARY_CSV = ROOT / "results" / "summary.csv"
NOTEBOOKS = (
    "01_exploration.ipynb",
    "02_experiment.ipynb",
    "03_review_and_promotion.ipynb",
)
MAX_TABLE_ROWS = 8
MAX_NUMBERS_PER_LINE = 24
NUMBER_RE = re.compile(r"[-+]?\d+\.\d+")
FEATURE_LEAK = "locPctJitter"
VALUE_COLUMNS = (
    "estimate",
    "ci_low",
    "ci_high",
    "gap",
    "gap_ci_low",
    "gap_ci_high",
)


def _output_texts(cell: dict) -> list[str]:
    texts: list[str] = []
    for output in cell.get("outputs", []):
        if output.get("output_type") == "stream":
            text = output.get("text", "")
            texts.append("".join(text) if isinstance(text, list) else str(text))
        data = output.get("data") or {}
        for key in ("text/plain", "text/html"):
            if key in data:
                value = data[key]
                texts.append("".join(value) if isinstance(value, list) else str(value))
    return texts


def _canonical_metrics() -> dict[str, float]:
    with SUMMARY_CSV.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    payload: dict[str, float] = {}
    for row in rows:
        for column in VALUE_COLUMNS:
            key = ".".join(
                (row["dataset"], row["model"], row["metric"], row["protocol"], column)
            )
            payload[key] = float(row[column])
    return payload


class NotebookOutputTest(unittest.TestCase):
    def test_notebooks_are_executed_and_aggregate_only(self) -> None:
        for name in NOTEBOOKS:
            path = NOTEBOOK_DIR / name
            self.assertTrue(path.is_file(), name)
            notebook = json.loads(path.read_text(encoding="utf-8"))
            code_cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
            self.assertGreater(len(code_cells), 0, name)
            counts = []
            for cell in code_cells:
                count = cell.get("execution_count")
                self.assertIsInstance(count, int, f"{name} has an unexecuted code cell")
                counts.append(count)
                for output in cell.get("outputs", []):
                    self.assertNotEqual(
                        output.get("output_type"),
                        "error",
                        f"{name} cell {count} has an error output",
                    )
                for text in _output_texts(cell):
                    self._assert_aggregate_only(name, count, text)
            self.assertEqual(counts, list(range(1, len(counts) + 1)), name)

    def test_notebooks_pass_nbformat_validation(self) -> None:
        errors: list[str] = []
        for name in NOTEBOOKS:
            notebook = nbformat.read(NOTEBOOK_DIR / name, as_version=4)
            try:
                nbformat.validate(notebook)
            except nbformat.ValidationError as exc:
                errors.append(f"{name}: {exc}")
        self.assertEqual(errors, [], "\n".join(errors))

    def test_review_notebook_ends_with_summary_csv_metrics(self) -> None:
        notebook = json.loads(
            (NOTEBOOK_DIR / "03_review_and_promotion.ipynb").read_text(encoding="utf-8")
        )
        code_cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
        last = code_cells[-1]
        streams = []
        for output in last.get("outputs", []):
            if output.get("output_type") == "stream" and output.get("name") == "stdout":
                text = output.get("text", "")
                streams.append("".join(text) if isinstance(text, list) else str(text))
        self.assertEqual(len(streams), 1)
        payload = json.loads(streams[0])
        self.assertIsInstance(payload, dict)
        self.assertEqual(payload.keys(), _canonical_metrics().keys())
        for key, expected in _canonical_metrics().items():
            self.assertEqual(f"{payload[key]:.6f}", f"{expected:.6f}", key)

    def _assert_aggregate_only(self, name: str, count: int, text: str) -> None:
        self.assertNotIn(".head(", text, f"{name} cell {count}")
        self.assertNotIn(FEATURE_LEAK, text, f"{name} cell {count} prints feature values")
        self.assertNotIn("<table", text.lower(), f"{name} cell {count} has an HTML table")
        indexed_rows = [
            line
            for line in text.splitlines()
            if re.match(r"^\s*\d+\s+[-+]?\d", line)
        ]
        self.assertLessEqual(
            len(indexed_rows),
            MAX_TABLE_ROWS,
            f"{name} cell {count} looks like a dataframe ({len(indexed_rows)} rows)",
        )
        for line in text.splitlines():
            numbers = NUMBER_RE.findall(line)
            self.assertLessEqual(
                len(numbers),
                MAX_NUMBERS_PER_LINE,
                f"{name} cell {count} has a long numeric vector",
            )


if __name__ == "__main__":
    unittest.main()
