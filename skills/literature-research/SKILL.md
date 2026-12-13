---
name: literature-research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, or to find the state of the art on a hypothesis.
mode: true
icon: crown
color: blue
---


Spin up a background agent to do the research, so you keep working while it reads.

Its job:
- Investigate state-of-the-art literature on the internet using an explicit evidence hierarchy:
  1. **Peer-reviewed venues & primary papers** (e.g., NeurIPS, ICML, ICLR, ACL, KDD, JMLR, domain journals, and primary arXiv preprints — noting whether a preprint is peer-reviewed).
  2. **Standard benchmarks & datasets** widely adopted for the task.
  3. **Evaluation protocols** (data splits, metrics, baselines, and statistical validation procedures).
  Prefer primary sources over secondary summaries or blog posts; report concrete results and how each work solved the problem, with full references.
- Compare the findings against the input hypothesis, baseline, and methodology.
- Write the findings to a single Markdown file, citing each claim's source.
- Save it where the repo already keeps literature notes; match the existing convention, and if there is none, save it under `docs/literature/` (e.g., `docs/literature/<today_date>_<topic>.md`) and state the path.