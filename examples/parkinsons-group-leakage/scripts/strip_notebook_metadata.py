"""Drop transient notebook metadata and keep outputs and execution counts.

Usage: python scripts/strip_notebook_metadata.py notebooks/*.ipynb
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

CELL_META_DROP = ("execution", "widgets", "collapsed", "scrolled", "lines_to_next_cell")
NOTEBOOK_META_DROP = ("widgets", "varInspector", "celltoolbar")
# display_data and execute_result require metadata. stream and error forbid it.
OUTPUTS_REQUIRING_METADATA = ("display_data", "execute_result")


def strip(path: Path) -> None:
    notebook = json.loads(path.read_text(encoding="utf-8"))
    metadata = notebook.setdefault("metadata", {})
    for key in NOTEBOOK_META_DROP:
        metadata.pop(key, None)
    language = metadata.get("language_info")
    if isinstance(language, dict):
        for key in ("codemirror_mode", "file_extension", "mimetype", "nbconvert_exporter", "pygments_lexer"):
            language.pop(key, None)
    for cell in notebook.get("cells", []):
        cell_meta = cell.setdefault("metadata", {})
        for key in CELL_META_DROP:
            cell_meta.pop(key, None)
        for output in cell.get("outputs", []):
            if not isinstance(output, dict):
                continue
            if output.get("output_type") in OUTPUTS_REQUIRING_METADATA:
                if not isinstance(output.get("metadata"), dict):
                    output["metadata"] = {}
            else:
                output.pop("metadata", None)
    path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Pass one or more .ipynb paths.")
    for raw in sys.argv[1:]:
        strip(Path(raw))


if __name__ == "__main__":
    main()
