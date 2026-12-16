#!/usr/bin/env python3
"""Check that a release tag matches every manifest, and extract its changelog.

    python3 scripts/release_check.py --tag v0.1.0
    python3 scripts/release_check.py --tag v0.1.0 --only versions
    python3 scripts/release_check.py --tag v1.0.0 --dry-run --notes-file notes.md

The version compared to manifests is the tag with one leading ``v`` removed.
``CHANGELOG.md`` must contain a Keep a Changelog heading ``## [<version>]``.
The notes are the body under that heading, up to the next ``## `` heading.
Anything after the bracketed version on the heading line is ignored when
matching. A heading that still says Unreleased fails a real release and warns
on ``--dry-run``.

Manifests with a version (``.claude-plugin/marketplace.json`` has none):

- ``.claude-plugin/plugin.json``
- ``.cursor-plugin/plugin.json``
- ``plugin.json``

Stdlib only. Exits non-zero on failure. Prints ``FAIL`` / ``WARN`` / ``ok`` lines.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Keep in sync with scripts/validate_plugin.py MANIFESTS.
MANIFESTS = (
    pathlib.Path(".claude-plugin/plugin.json"),
    pathlib.Path(".cursor-plugin/plugin.json"),
    pathlib.Path("plugin.json"),
)
CHANGELOG = pathlib.Path("CHANGELOG.md")

_SECTION_HEADING = re.compile(r"^## \[([^\]]+)\](.*)$", re.MULTILINE)
_NEXT_H2 = re.compile(r"^## ", re.MULTILINE)
_UNRELEASED = re.compile(r"\bunreleased\b", re.IGNORECASE)


def version_from_tag(tag: str) -> str:
    """Return the manifest version for a tag: strip one leading ``v`` or ``V``."""
    cleaned = tag.strip()
    if not cleaned:
        raise ValueError("tag is empty")
    if any(char.isspace() for char in cleaned):
        raise ValueError(f"tag {tag!r} contains whitespace")
    if cleaned[0] in ("v", "V"):
        cleaned = cleaned[1:]
    if not cleaned:
        raise ValueError(f"tag {tag!r} has no version after the leading v")
    return cleaned


def version_problems(root: pathlib.Path, version: str) -> list[str]:
    """Lines describing manifests whose version is not ``version``.

    Empty when every manifest file exists, parses, and equals ``version``.
    """
    problems: list[str] = []
    for rel in MANIFESTS:
        label = rel.as_posix()
        path = root / rel
        if not path.is_file():
            problems.append(f"{label}: file not found")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            problems.append(f"{label}: invalid JSON ({exc.msg})")
            continue
        found = data.get("version") if isinstance(data, dict) else None
        if not isinstance(found, str) or not found.strip():
            problems.append(f"{label}: missing a version string")
            continue
        found = found.strip()
        if found != version:
            problems.append(f"{label}: found {found}, expected {version}")
    return problems


def extract_changelog_section(text: str, version: str) -> tuple[str, str, bool] | None:
    """Return ``(heading, body, unreleased)`` for ``version``, or None.

    Matches the first ``## [version]`` heading. The body is the text after that
    line up to the next ``## `` heading, with surrounding whitespace stripped.
    ``unreleased`` is true when the heading suffix contains the word Unreleased
    (any case). The suffix is not part of the version match.
    """
    normalized = text.replace("\r\n", "\n")
    for match in _SECTION_HEADING.finditer(normalized):
        if match.group(1).strip() != version:
            continue
        heading = match.group(0).strip()
        rest = normalized[match.end() :]
        if rest.startswith("\n"):
            rest = rest[1:]
        nxt = _NEXT_H2.search(rest)
        body = (rest[: nxt.start()] if nxt else rest).strip()
        unreleased = _UNRELEASED.search(match.group(2)) is not None
        return heading, body, unreleased
    return None


def check_changelog(
    root: pathlib.Path, version: str, *, dry_run: bool
) -> tuple[list[str], list[str], str | None]:
    """Return ``(errors, warnings, body)`` for the ``version`` changelog section.

    A missing file or a missing section is an error in both modes. A heading
    that still says Unreleased is an error unless ``dry_run`` is set, in which
    case it is a warning and the body is still returned.
    """
    path = root / CHANGELOG
    if not path.is_file():
        return [
            f"CHANGELOG.md not found. Add a '## [{version}]' section before releasing."
        ], [], None
    extracted = extract_changelog_section(path.read_text(encoding="utf-8"), version)
    if extracted is None:
        return [
            (
                f"CHANGELOG.md has no section for {version}. "
                f"Add a heading like '## [{version}] - YYYY-MM-DD'."
            )
        ], [], None
    heading, body, unreleased = extracted
    if not unreleased:
        return [], [], body
    message = (
        f"CHANGELOG.md heading for {version} still says Unreleased ({heading}). "
        f"Date it first (for example '## [{version}] - YYYY-MM-DD')."
    )
    if dry_run:
        warning = message + " Dry-run only warns; a tag push will fail until it is dated."
        return [], [warning], body
    return [message], [], body


def _write_notes(path: pathlib.Path, body: str) -> None:
    text = body
    if text and not text.endswith("\n"):
        text += "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Release tag, for example v0.1.0")
    parser.add_argument(
        "--root",
        type=pathlib.Path,
        default=ROOT,
        help="Repository root (default: this repo)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Warn instead of failing when the changelog heading still says Unreleased",
    )
    parser.add_argument(
        "--only",
        choices=("all", "versions", "changelog"),
        default="all",
        help="Which checks to run (default: all)",
    )
    parser.add_argument(
        "--notes-file",
        type=pathlib.Path,
        help="Write the extracted changelog section to this path",
    )
    args = parser.parse_args(argv)

    try:
        version = version_from_tag(args.tag)
    except ValueError as exc:
        print(f"FAIL {exc}")
        return 1

    failed = False
    notes: str | None = None
    checked_changelog = args.only in ("all", "changelog")

    if args.only in ("all", "versions"):
        problems = version_problems(args.root, version)
        if problems:
            failed = True
            print(
                f"FAIL manifest versions do not match tag {args.tag.strip()} "
                f"(expected {version} in every manifest):"
            )
            for problem in problems:
                print(f"FAIL   {problem}")
        else:
            print(f"ok: manifests match {version}")

    if checked_changelog:
        errors, warnings, notes = check_changelog(args.root, version, dry_run=args.dry_run)
        for warning in warnings:
            print(f"WARN {warning}")
        if errors:
            failed = True
            for error in errors:
                print(f"FAIL {error}")
        else:
            print(f"ok: changelog section for {version} extracted")

    if args.notes_file is not None:
        if not checked_changelog:
            print("FAIL --notes-file requires the changelog check (--only all or --only changelog)")
            return 1
        if not failed and notes is not None:
            _write_notes(args.notes_file, notes)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
