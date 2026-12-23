# Changelog

All notable changes to mad-science are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project aims to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

The plugin manifests (`.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`, `plugin.json`)
declare `version: 1.2.0`. [1.2.0] was released on 2026-12-23.

## [Unreleased]

## [1.2.0] - 2026-12-23

### Added

- `examples/credit-default-smote/`: a second worked example. It runs the full flow on the UCI credit card default table and ends in a refuted hypothesis: SMOTE lowers average precision by 0.015. CI checks its saved results offline. (#22)

### Changed

- The Parkinson's example keeps its splitters and models in one module, `protocols.py`, used by the scripts and the notebooks. No reported number changed. (#21)
- Notebook 03 of the example tests every support rule of the contract, and reads the `/exp-review` and `/data-audit` verdicts from their documents. (#21)

### Fixed

- `/experiment-graph` reads dependencies written as `Experiment 3`, not only `E3`. Before, it drew those experiments with no edges and gave no warning. `/experiment-pipeline` now states the id format. (#23)
- The Parkinson's example checks the SHA-256 of the CSV on every load. Before, an edited CSV with the right shape was accepted. (#21)

## [1.1.0] - 2026-12-23

### Added

- `/data-science-charts`: guidelines for relevant, honest and readable charts in Python. `/let-it-rip` loads it before writing the first plot. Sources are in `docs/literature/2026-12-23_data-science-charts-python.md`. (#18)
- `CITATION.cff` (Citation File Format 1.2.0) for citing this repository.
- `examples/parkinsons-group-leakage/notebooks/`: exploration, experiment, and review notebooks that carry the phases before `run_experiment.py`. Committed outputs are aggregates only. (#14)
- `examples/parkinsons-group-leakage/docs/article/article.md`: a methodology demonstration article on subject leakage in the Parkinson's voice example. (#17)

### Changed

- `/exp-review` checks the rendered charts against `/data-science-charts`. A misleading chart is a blocker. (#19)
- `/exp-review` derives the approval status from the findings: any blocker means Needs Major Refactoring, any "should fix" means Requires Minor Revisions, and only optional items means Approved to Proceed. A labelled negative control is not a leakage blocker while its scores stay out of the conclusion. (#19)
- The charts in the Parkinson's example notebooks follow `/data-science-charts`. Notebook 03 now plots the primary result: the paired ROC AUC gap with its 95% interval against +0.02. No reported number changed. (#18, #19)

### Fixed

- The Parkinson's example notebooks pass nbformat validation, and CI validates the notebook schema. (#15)

## [1.0.0] - 2026-12-16

### Added

- `examples/parkinsons-group-leakage`: a runnable demonstration that a row-wise split of the UCI Parkinson's voice recordings leaks subject identity, and that `/data-audit` blocks that split.
- `.github/workflows/examples.yml`: CI builds the Parkinson's example image and checks `--summary-only` offline (80 columns, no ANSI color, figures match `results/summary.csv`).
- `docs/assets/`: a demo GIF of the Parkinson's `--summary-only` reprint (`summary.gif`, with `summary.png` as the still frame) and a nearest-neighbour mechanism figure (`mechanism_nearest_neighbour.png`, plus the `@2x` PNG and SVG).

First tagged release. It packages the current state of `main` as of 2026-12-16.

### The skill set: 16 skills

Main flow, from hypothesis to notebook:

- `/hypothesys`: an interview that sharpens a hypothesis until it is clear and falsifiable. At the end it confirms the hypothesis, premises, baseline, goal metrics, minimum meaningful gain and falsification/refutation criteria.
- `/to-doc`: writes the experiment contract to `docs/experiments-doc/<today_date>_<hypothesis>.md`.
- `/experiment-pipeline`: splits the doc into slices and tracks the experiment rounds.
- `/data-audit`: a gate before modeling. It checks schema, quality, PII, split integrity and leakage, runs a mandatory trivial baseline, and ends with `Go` or `Fix-before-modeling`.
- `/let-it-rip`: implements the experiment in a Jupyter notebook, following the expectation-driven rules.
- `/exp-review`: reviews the notebook on two axes in parallel sub-agents, `standards` and `quality`. The quality axis covers reproducibility, fixed seeds, data leakage (split, target and temporal) and security.
- `/eval-rigor`: a gate after the experiment. It checks uncertainty, paired significance tests, minimum meaningful gain, ablations, slice errors and generalization, and ends with `Hypothesis Supported`, `Inconclusive` or `Hypothesis Refuted`.

Discipline and reference:

- `/expectation-driven-science`: the hypothesis → prediction → verification discipline.
- `/developing-data-science-notebooks`: practices for production-grade notebooks.
- `/literature-research`: research on primary sources, saved to `docs/literature/`.
- `/to-article`: turns results and docs into a scientific or technical article.

Utilities:

- `/mad-science-setup`: sets up the repo layout and docs once.
- `/experiment-graph`: a read-only interactive graph of the pipeline doc.
- `/critic-review`: a critical review of the whole project against the state of the art.
- `/notify-gchat-human-wait`: sends a Google Chat card when the agent is waiting for a human.
- `/what-i-do`: the orientation map and canonical catalogue.

### Packaging and install

- A plugin for Claude Code, Codex and GitHub Copilot through the `samuhs` marketplace (`.claude-plugin/`), and for Cursor (`.cursor-plugin/plugin.json`).
- A portable manifest (`plugin.json`, agent-plugins.org) for Codex.
- Gemini CLI install through `gemini skills install`, and any agent supported by skills.sh through `npx skills add samuhs/mad-science`.

### Quality

- `scripts/validate_plugin.py` checks that the frontmatter `name` matches the folder, that every skill is catalogued in `what-i-do` and the README, that the manifests agree on name and version, and that no description has an unquoted `: `.
- CI (`.github/workflows/validate.yml`) runs the validator, the `notify-gchat-human-wait` tests and the `experiment-graph` model tests.
- `llms.txt` gives an LLM-readable map of the repo, and `assets/social-preview.png` (1280×640) is the social preview image.

## 2026-12-13: rigor gates and skill fixes

Merged in PR #3 and PR #4.

### Added

- `/data-audit`, a pre-modeling gate for data quality, PII, split integrity, leakage and a trivial baseline. It writes `docs/data-audit/<today_date>_<dataset>.md`. (#4)
- `/eval-rigor`, a post-experiment gate for statistical and empirical validity. It writes `docs/eval-rigor/<today_date>_<experiment>.md`. (#4)
- Both gates are registered in `what-i-do` (Main Flow, a new Rigor Gates table, and Flow Checks), in the README catalogue and quick guide, in `CLAUDE.md` and in `llms.txt`. The README skill count went from 14 to 16. (#4)

### Changed

- `/exp-review` now spells out the two parallel review axes, `standards` and `quality`. It gained an explicit Data Leakage checklist (train/val/test split leakage, target leakage, temporal leakage). It now reviews experimental notebooks ("Approved to Proceed") instead of production services. (#3)
- `/hypothesys` now confirms the baseline, minimum meaningful gain and falsification/refutation criteria, alongside the hypothesis, premises and goal metrics. (#3)
- `/literature-research` now uses an explicit evidence hierarchy (peer-reviewed venues and primary arXiv papers, standard benchmarks and datasets, evaluation protocols) and saves to `docs/literature/` by default. (#3)

### Fixed

- `/let-it-rip` step 2 said `.env` where it meant `.venv`, so agents could touch the secrets file instead of creating the Python virtual environment with `uv`. (#3)
- `/expectation-driven-science` pointed to a non-existent "code-review skill". It now points to `/exp-review`. (#3)
- `/mad-science-setup`: fixed "Docs Indice" → "Docs Index" and broken bold markdown, and added the `## Agent skills` template that steps 1 and 3 refer to. (#3)
- The `/to-doc` description in `CLAUDE.md` and the README now matches `skills/to-doc/SKILL.md`. The outdated issue-tracker claim was removed. (#3)
- `/experiment-graph` had pt-BR and company-specific wording ("pool anotado", "MR/issue/Backstage"). It now says "labeled pool" and "PR/issue/docs". (#3)

## 2026-11-11: maintainers

Merged in PR #2.

### Added

- A Maintainers section in the README, crediting @samuhs and @Lorenzuou. (#2)

## 2026-10-30: first public release as a multi-agent plugin

Initial commit `8b35743`, the fix `613c0e4`, and PR #1.

### Added

- The first public version, with 14 skills: `critic-review`, `developing-data-science-notebooks`, `exp-review`, `expectation-driven-science`, `experiment-graph`, `experiment-pipeline`, `hypothesys`, `let-it-rip`, `literature-research`, `mad-science-setup`, `notify-gchat-human-wait`, `to-article`, `to-doc` and `what-i-do`. (`8b35743`)
- Plugin packaging: `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (one `samuhs` marketplace shared by Claude Code, Codex and Copilot), `.cursor-plugin/plugin.json` for Cursor, and a portable `plugin.json`. (`8b35743`)
- Skill scripts resolve project files from the working directory, so they work when the plugin is installed outside the project. (`8b35743`)
- `scripts/validate_plugin.py` and the CI workflow `validate`, which check frontmatter, the catalogue and the manifests. (`8b35743`)
- A README with install steps for each agent, plus special thanks to Matt Pocock (`mattpocock/skills`) and Lauren Tan (`pstack`). (`8b35743`)
- MIT license. (`8b35743`)
- Discoverability work in PR #1: 9 skill descriptions rewritten with concrete actions and trigger phrases; a README intro, a *Why* section, an example session and an FAQ; `llms.txt`; `assets/social-preview.png` and `.svg` (1280×640); and more keywords in the manifests. (#1)

### Fixed

- The `experiment-graph` description had an unquoted `: `, which made its frontmatter invalid YAML, so strict parsers such as skills.sh could not read the skill. The validator now rejects that pattern. (`613c0e4`, documented in #1)

[1.2.0]: https://github.com/samuhs/mad-science/releases/tag/v1.2.0
[1.1.0]: https://github.com/samuhs/mad-science/releases/tag/v1.1.0
[1.0.0]: https://github.com/samuhs/mad-science/releases/tag/v1.0.0
