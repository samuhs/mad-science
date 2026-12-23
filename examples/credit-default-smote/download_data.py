"""Fetch the UCI zip, verify SHA-256, and extract the XLS into data/ (gitignored)."""

from __future__ import annotations

import hashlib
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

from config import DATA_DIR, DATA_URL, XLS_PATH, XLS_SHA256, ZIP_MEMBER, ZIP_PATH, ZIP_SHA256

USER_AGENT = "mad-science-credit-example/1.0"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _matches(path: Path, expected: str) -> bool:
    return path.exists() and sha256(path) == expected


def _require(path: Path, expected: str) -> None:
    if not _matches(path, expected):
        raise SystemExit(f"SHA-256 mismatch for {path.name}. The source file changed.")


def ensure_xls() -> Path:
    """Download and extract if needed. Return the XLS path."""
    if _matches(XLS_PATH, XLS_SHA256):
        return XLS_PATH
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not _matches(ZIP_PATH, ZIP_SHA256):
        print(f"Downloading {DATA_URL}", file=sys.stderr)
        partial = ZIP_PATH.with_suffix(".partial")
        request = urllib.request.Request(DATA_URL, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=120) as response, partial.open("wb") as handle:
            shutil.copyfileobj(response, handle)
        partial.replace(ZIP_PATH)
    _require(ZIP_PATH, ZIP_SHA256)
    with zipfile.ZipFile(ZIP_PATH) as archive, archive.open(ZIP_MEMBER) as source:
        with XLS_PATH.open("wb") as handle:
            shutil.copyfileobj(source, handle)
    _require(XLS_PATH, XLS_SHA256)
    return XLS_PATH


if __name__ == "__main__":
    ensure_xls()
    print("Dataset ready.", file=sys.stderr)
