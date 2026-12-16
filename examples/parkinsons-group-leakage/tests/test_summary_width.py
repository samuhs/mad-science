"""The screen-recording summary must fit in 80 columns without color."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_COLUMNS = 80


class SummaryWidthTest(unittest.TestCase):
    def test_summary_only_fits_in_80_columns(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "run_experiment.py"), "--summary-only"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("\x1b", proc.stdout)
        self.assertTrue(proc.stdout.endswith("\n"))
        lines = proc.stdout.splitlines()
        self.assertGreaterEqual(len(lines), 8)
        for number, line in enumerate(lines, start=1):
            self.assertLessEqual(
                len(line),
                MAX_COLUMNS,
                f"line {number} is {len(line)} columns: {line}",
            )
        self.assertIn("HistGradientBoosting", proc.stdout)
        self.assertIn("Logistic regression", proc.stdout)
        self.assertIn("naive", proc.stdout)
        self.assertIn("honest", proc.stdout)
        self.assertIn("Blocked by /data-audit:", proc.stdout)
        # The punch line is one row and is itself inside the column budget.
        blocked = [line for line in lines if line.startswith("Blocked by /data-audit:")]
        self.assertEqual(len(blocked), 1)
        self.assertLessEqual(len(blocked[0]), MAX_COLUMNS)


if __name__ == "__main__":
    unittest.main()
