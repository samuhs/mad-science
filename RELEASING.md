# Releasing

Pushing a `v*` tag runs `.github/workflows/release.yml`, which checks the repo and creates the GitHub Release. Version bumps and changelog edits land in a pull request before that tag.

## 1. Bump every manifest

Set the same `X.Y.Z` (no leading `v`) in:

- `.claude-plugin/plugin.json`
- `.cursor-plugin/plugin.json`
- `plugin.json`

`.claude-plugin/marketplace.json` has no `version` field. `python3 scripts/validate_plugin.py` fails if the three versions diverge.

## 2. Update the changelog

In `CHANGELOG.md`, finish the section as a Keep a Changelog heading:

```markdown
## [X.Y.Z] - YYYY-MM-DD
```

The workflow extracts the body under that heading, up to the next `## ` heading. The bracketed version must equal the manifest version. A heading that still says `Unreleased` fails the tag push. Date it before tagging.

## 3. Open a pull request

Put the manifest bump and the changelog update on a branch, open a pull request, and merge it to `main`.

## 4. Tag the merged commit

```bash
git checkout main
git pull
git tag vX.Y.Z
git push origin vX.Y.Z
```

The tag is `v` plus the manifest version. The workflow then checks every manifest, runs `python3 scripts/validate_plugin.py`, extracts the changelog section, and creates the GitHub Release with `GITHUB_TOKEN`.

## Dry run

In Actions, open **release** and choose **Run workflow**. Enter the tag, for example `vX.Y.Z`. The job runs the same checks and extracts the notes, and does not create a release. An `Unreleased` heading warns on this path and fails a real tag push.

The same gates locally:

```bash
python3 scripts/release_check.py --tag vX.Y.Z --only versions
python3 scripts/validate_plugin.py
python3 scripts/release_check.py --tag vX.Y.Z --dry-run --notes-file /tmp/release-notes.md
```
