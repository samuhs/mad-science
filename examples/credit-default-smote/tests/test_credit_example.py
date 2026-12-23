"""Offline checks of the committed results and notebooks. Nothing is downloaded or trained."""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import run_experiment as exp  # noqa: E402
from metrics import check_against_sklearn  # noqa: E402

PAYLOAD = json.loads((ROOT / "results" / "summary.json").read_text(encoding="utf-8"))
NOTEBOOKS = ("01_data_audit.ipynb", "02_experiment.ipynb", "03_verdict.ipynb")
MAX_COLUMNS = 80
MAX_OUTPUT_LINES = 20


class CreditExampleTest(unittest.TestCase):
    def test_summary_fits_80_columns_without_color(self) -> None:
        text = exp.format_summary(PAYLOAD)
        self.assertNotIn("\x1b", text)
        self.assertLessEqual(max(map(len, text.splitlines())), MAX_COLUMNS)

    def test_csv_matches_json(self) -> None:
        with (ROOT / "results" / "summary.csv").open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        cells = 0
        for setting in ("main", "low_prevalence"):
            for block in PAYLOAD[setting].values():
                cells += sum(len(metrics) for metrics in block["arms"].values())
        self.assertEqual(len(rows), cells)
        for row in rows:
            block = PAYLOAD[row["setting"]][row["model"]]
            cell = block["arms"][row["arm"]][row["metric"]]
            for column in ("estimate", "ci_low", "ci_high"):
                self.assertEqual(row[column], f"{cell[column]:.6f}")
            if row["arm"] != "baseline":
                gap = block["gaps"][row["arm"]][row["metric"]]
                for column, key in (("gap", "estimate"), ("gap_ci_low", "ci_low"), ("gap_ci_high", "ci_high")):
                    self.assertEqual(row[column], f"{gap[key]:.6f}")

    def test_decision_rule(self) -> None:
        self.assertEqual(exp.verdict(0.011, 0.02), "Hypothesis Supported")
        self.assertEqual(exp.verdict(-0.02, 0.009), "Hypothesis Refuted")
        self.assertEqual(exp.verdict(0.005, 0.02), "Inconclusive")

    def test_saved_verdict_follows_from_the_interval(self) -> None:
        gap = PAYLOAD["main"]["hist_gradient_boosting"]["gaps"]["smote"]["average_precision"]
        self.assertEqual(PAYLOAD["verdict"], exp.verdict(gap["ci_low"], gap["ci_high"]))

    def test_weighted_metrics_match_sklearn(self) -> None:
        check_against_sklearn()

    def test_notebooks_are_executed_with_short_outputs(self) -> None:
        for name in NOTEBOOKS:
            notebook = nbformat.read(ROOT / "notebooks" / name, as_version=4)
            nbformat.validate(notebook)
            code = [cell for cell in notebook.cells if cell.cell_type == "code"]
            self.assertEqual([cell.execution_count for cell in code], list(range(1, len(code) + 1)), name)
            for output in (output for cell in code for output in cell.outputs):
                self.assertNotEqual(output.output_type, "error", name)
                self.assertNotIn("text/html", output.get("data", {}), name)
                self.assertLessEqual(len(output.get("text", "").splitlines()), MAX_OUTPUT_LINES, name)


if __name__ == "__main__":
    unittest.main()
