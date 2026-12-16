"""Drop transient notebook metadata and keep outputs and execution counts.

nbformat requires ``metadata`` on every cell and on ``display_data`` and
``execute_result`` outputs. Cells keep their metadata object, with transient
keys removed. Those outputs are rewritten to ``"metadata": {}`` so the
required key stays and transient output metadata does not. Stream and error
outputs must not have the key (their schema sets additionalProperties to false).

Usage: python scripts/strip_notebook_metadata.py notebooks/*.ipynb
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

CELL_META_DROP = ("execution", "widgets", "collapsed", "scrolled", "lines_to_next_cell")
NOTEBOOK_META_DROP = ("widgets", "varInspector", "celltoolbar")
OUTPUTS_REQUIRING_METADATA = ("display_data", "execute_result")


def _empty_metadata(node: dict) -> None:
    metadata = node.get("metadata")
    if not isinstance(metadata, dict):
        node["metadata"] = {}


def strip(path: Path) -> None:
    notebook = json.loads(path.read_text(encoding="utf-8"))
    _empty_metadata(notebook)
    metadata = notebook["metadata"]
    for key in NOTEBOOK_META_DROP:
        metadata.pop(key, None)
    language = metadata.get("language_info")
    if isinstance(language, dict):
        for key in ("codemirror_mode", "file_extension", "mimetype", "nbconvert_exporter", "pygments_lexer"):
            language.pop(key, None)
    for cell in notebook.get("cells", []):
        if not isinstance(cell, dict):
            continue
        _empty_metadata(cell)
        for key in CELL_META_DROP:
            cell["metadata"].pop(key, None)
        for output in cell.get("outputs") or []:
            if not isinstance(output, dict):
                continue
            if output.get("output_type") in OUTPUTS_REQUIRING_METADATA:
                # Required by the nbformat schema. Drop transient contents, keep the key.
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
