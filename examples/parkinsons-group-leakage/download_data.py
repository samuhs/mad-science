"""Fetch the UCI Parkinson's zip, verify SHA-256, and extract the CSV.

The archive on disk is a zip whose only member is a RAR. Extraction needs
``unar`` or ``7z``. The CSV is written under ``data/``, which is gitignored.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

from config import (
    CSV_PATH,
    CSV_SHA256,
    DATA_DIR,
    DATA_URL,
    RAR_SHA256,
    ZIP_MEMBER,
    ZIP_SHA256,
)

USER_AGENT = "mad-science-parkinsons-example/1.0"
ZIP_PATH = DATA_DIR / "parkinsons-disease-classification.zip"
RAR_PATH = DATA_DIR / ZIP_MEMBER


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".partial")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            with tmp.open("wb") as handle:
                shutil.copyfileobj(response, handle)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    tmp.replace(dest)


def _require_hash(path: Path, expected: str, label: str) -> None:
    got = sha256(path)
    if got != expected:
        path.unlink(missing_ok=True)
        raise SystemExit(f"SHA-256 mismatch for {label}: {got} != {expected}")


def _run_extract(argv: list[str]) -> None:
    result = subprocess.run(argv, capture_output=True, text=True)
    if result.returncode != 0:
        sys.stderr.write(result.stdout)
        sys.stderr.write(result.stderr)
        raise SystemExit(f"Extraction failed ({result.returncode}): {' '.join(argv[:2])}")


def _extract_rar(rar_path: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    if shutil.which("unar"):
        _run_extract(
            ["unar", "-quiet", "-force-overwrite", "-output-directory", str(dest), str(rar_path)]
        )
        return
    for binary in ("7z", "7zz"):
        if shutil.which(binary):
            _run_extract([binary, "x", "-y", "-bso0", "-bsp0", f"-o{dest}", str(rar_path)])
            return
    raise SystemExit(
        "The UCI zip contains a RAR. Install unar or 7z to extract "
        f"{rar_path.name}."
    )


def ensure_csv() -> Path:
    """Download and extract if needed. Return the CSV path."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not ZIP_PATH.exists() or sha256(ZIP_PATH) != ZIP_SHA256:
        print(f"Downloading {DATA_URL}", file=sys.stderr)
        _download(DATA_URL, ZIP_PATH)
    _require_hash(ZIP_PATH, ZIP_SHA256, "UCI zip")

    with zipfile.ZipFile(ZIP_PATH) as archive:
        names = archive.namelist()
        if names != [ZIP_MEMBER]:
            raise SystemExit(f"Unexpected zip members: {names}")
        # The member name is a single file. Reject anything that could escape.
        if Path(ZIP_MEMBER).name != ZIP_MEMBER:
            raise SystemExit(f"Refusing zip member {ZIP_MEMBER!r}.")
        archive.extract(ZIP_MEMBER, DATA_DIR)

    _require_hash(RAR_PATH, RAR_SHA256, "inner RAR")
    if not CSV_PATH.exists() or sha256(CSV_PATH) != CSV_SHA256:
        _extract_rar(RAR_PATH, DATA_DIR)
        extracted = list(DATA_DIR.rglob("pd_speech_features.csv"))
        if not extracted:
            raise SystemExit("Extraction finished but pd_speech_features.csv is missing.")
        if extracted[0].resolve() != CSV_PATH.resolve():
            shutil.move(str(extracted[0]), CSV_PATH)
        _require_hash(CSV_PATH, CSV_SHA256, "extracted CSV")
    print(f"CSV ready at {CSV_PATH}", file=sys.stderr)
    return CSV_PATH


def main() -> None:
    ensure_csv()


if __name__ == "__main__":
    main()
