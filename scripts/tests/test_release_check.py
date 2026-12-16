"""Tests for scripts/release_check.py.

Run: python3 -m pytest scripts/tests -q
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import release_check  # noqa: E402
import validate_plugin  # noqa: E402

MANIFESTS = (
    ".claude-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
    "plugin.json",
)

DATED_CHANGELOG = """\
# Changelog

## [1.0.0] - 2026-12-20

### Added

- Release notes body

## [0.1.0] - 2026-01-01

### Added

- Initial release
"""

UNRELEASED_CHANGELOG = """\
# Changelog

## [1.0.0] - Unreleased

### Added

- Not dated yet

## [0.1.0] - 2026-01-01

### Added

- Initial release
"""


def write_manifests(root: Path, versions: dict[str, str] | None = None) -> None:
    chosen = {rel: "1.0.0" for rel in MANIFESTS}
    if versions:
        chosen.update(versions)
    for rel, version in chosen.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"name": "mad-science", "version": version}) + "\n",
            encoding="utf-8",
        )


def write_changelog(root: Path, text: str) -> None:
    (root / "CHANGELOG.md").write_text(text, encoding="utf-8")


def test_manifest_list_matches_validate_plugin() -> None:
    expected = tuple(
        path.relative_to(validate_plugin.ROOT).as_posix() for path in validate_plugin.MANIFESTS
    )
    assert tuple(path.as_posix() for path in release_check.MANIFESTS) == expected


def test_version_from_tag_strips_one_leading_v() -> None:
    assert release_check.version_from_tag("v1.2.3") == "1.2.3"
    assert release_check.version_from_tag("V1.2.3") == "1.2.3"
    assert release_check.version_from_tag("1.2.3") == "1.2.3"


def test_matching_versions_pass(tmp_path: Path) -> None:
    write_manifests(tmp_path)
    assert release_check.version_problems(tmp_path, "1.0.0") == []
    assert release_check.main(["--tag", "v1.0.0", "--root", str(tmp_path), "--only", "versions"]) == 0


def test_version_mismatch_lists_every_manifest(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write_manifests(
        tmp_path,
        {
            ".claude-plugin/plugin.json": "0.1.0",
            ".cursor-plugin/plugin.json": "0.2.0",
            "plugin.json": "9.9.9",
        },
    )
    problems = release_check.version_problems(tmp_path, "1.0.0")
    assert problems == [
        ".claude-plugin/plugin.json: found 0.1.0, expected 1.0.0",
        ".cursor-plugin/plugin.json: found 0.2.0, expected 1.0.0",
        "plugin.json: found 9.9.9, expected 1.0.0",
    ]
    code = release_check.main(["--tag", "v1.0.0", "--root", str(tmp_path), "--only", "versions"])
    output = capsys.readouterr().out
    assert code == 1
    assert "expected 1.0.0 in every manifest" in output
    for problem in problems:
        assert problem in output


def test_manifest_version_must_omit_the_leading_v(tmp_path: Path) -> None:
    write_manifests(tmp_path, {rel: "v1.0.0" for rel in MANIFESTS})
    problems = release_check.version_problems(tmp_path, release_check.version_from_tag("v1.0.0"))
    assert len(problems) == 3
    assert all("found v1.0.0, expected 1.0.0" in problem for problem in problems)


def test_missing_manifest_file_is_listed(tmp_path: Path) -> None:
    write_manifests(tmp_path)
    (tmp_path / "plugin.json").unlink()
    problems = release_check.version_problems(tmp_path, "1.0.0")
    assert problems == ["plugin.json: file not found"]


def test_extraction_returns_the_section_body(tmp_path: Path) -> None:
    write_changelog(tmp_path, DATED_CHANGELOG)
    errors, warnings, body = release_check.check_changelog(tmp_path, "1.0.0", dry_run=False)
    assert errors == []
    assert warnings == []
    assert body == "### Added\n\n- Release notes body"
    assert "Initial release" not in (body or "")


def test_extraction_ignores_text_after_the_bracketed_version() -> None:
    text = "## [1.0.0] - 2026-12-20\n\n- shipped\n"
    heading, body, unreleased = release_check.extract_changelog_section(text, "1.0.0")
    assert heading == "## [1.0.0] - 2026-12-20"
    assert body == "- shipped"
    assert unreleased is False


def test_missing_changelog_section_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write_manifests(tmp_path, {rel: "0.1.0" for rel in MANIFESTS})
    write_changelog(tmp_path, DATED_CHANGELOG)
    errors, warnings, body = release_check.check_changelog(tmp_path, "2.0.0", dry_run=False)
    assert body is None
    assert warnings == []
    assert len(errors) == 1
    assert "no section for 2.0.0" in errors[0]
    assert "2026-12-20" in errors[0] or "YYYY-MM-DD" in errors[0]

    code = release_check.main(["--tag", "v2.0.0", "--root", str(tmp_path), "--only", "changelog"])
    output = capsys.readouterr().out
    assert code == 1
    assert "no section for 2.0.0" in output


def test_missing_changelog_file_fails(tmp_path: Path) -> None:
    errors, warnings, body = release_check.check_changelog(tmp_path, "1.0.0", dry_run=True)
    assert body is None
    assert warnings == []
    assert errors == [
        "CHANGELOG.md not found. Add a '## [1.0.0]' section before releasing."
    ]


def test_dry_run_still_fails_when_the_section_is_missing(tmp_path: Path) -> None:
    write_changelog(tmp_path, DATED_CHANGELOG)
    code = release_check.main(
        ["--tag", "v9.9.9", "--root", str(tmp_path), "--only", "changelog", "--dry-run"]
    )
    assert code == 1


@pytest.mark.parametrize("word", ["Unreleased", "unreleased", "UNRELEASED"])
def test_unreleased_heading_fails_on_a_real_release(tmp_path: Path, word: str) -> None:
    write_changelog(tmp_path, UNRELEASED_CHANGELOG.replace("Unreleased", word))
    errors, warnings, body = release_check.check_changelog(tmp_path, "1.0.0", dry_run=False)
    assert warnings == []
    assert body == "### Added\n\n- Not dated yet"
    assert len(errors) == 1
    assert "still says Unreleased" in errors[0]
    assert "Date it first" in errors[0]
    assert "Initial release" not in body

    code = release_check.main(["--tag", "v1.0.0", "--root", str(tmp_path), "--only", "changelog"])
    assert code == 1


def test_unreleased_heading_warns_on_dry_run(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write_manifests(tmp_path)
    write_changelog(tmp_path, UNRELEASED_CHANGELOG)
    notes = tmp_path / "notes.md"
    errors, warnings, body = release_check.check_changelog(tmp_path, "1.0.0", dry_run=True)
    assert errors == []
    assert body == "### Added\n\n- Not dated yet"
    assert len(warnings) == 1
    assert "still says Unreleased" in warnings[0]
    assert "Date it first" in warnings[0]
    assert "Dry-run only warns" in warnings[0]

    code = release_check.main(
        [
            "--tag",
            "v1.0.0",
            "--root",
            str(tmp_path),
            "--dry-run",
            "--notes-file",
            str(notes),
        ]
    )
    output = capsys.readouterr().out
    assert code == 0
    assert "WARN " in output
    assert "FAIL " not in output
    assert notes.read_text(encoding="utf-8") == "### Added\n\n- Not dated yet\n"


def test_dated_heading_passes_when_the_body_mentions_unreleased(tmp_path: Path) -> None:
    write_changelog(
        tmp_path,
        """\
## [1.0.0] - 2026-12-20

Previously Unreleased.

## [0.1.0] - 2026-01-01

- old
""",
    )
    errors, warnings, body = release_check.check_changelog(tmp_path, "1.0.0", dry_run=False)
    assert errors == []
    assert warnings == []
    assert body == "Previously Unreleased."


def test_notes_file_is_not_written_when_unreleased_fails(tmp_path: Path) -> None:
    write_changelog(tmp_path, UNRELEASED_CHANGELOG)
    notes = tmp_path / "notes.md"
    code = release_check.main(
        [
            "--tag",
            "v1.0.0",
            "--root",
            str(tmp_path),
            "--only",
            "changelog",
            "--notes-file",
            str(notes),
        ]
    )
    assert code == 1
    assert not notes.exists()


def test_release_workflow_is_tag_gated_and_dry_run_skips_publish() -> None:
    text = (validate_plugin.ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    permissions = re_permissions(text)
    assert permissions == "contents: write"
    assert "workflow_dispatch" in text
    assert '"v*"' in text
    assert "python3 scripts/validate_plugin.py" in text
    assert "python3 scripts/release_check.py" in text
    assert "gh release create" in text
    assert "--dry-run" in text
    assert "github.token" in text
    assert "github.event_name == 'push'" in text
    assert "secrets." not in text


def re_permissions(text: str) -> str:
    match = re.search(r"^permissions:\n(?P<body>(?:  .+\n)+)", text, re.MULTILINE)
    assert match is not None
    return match.group("body").strip()
