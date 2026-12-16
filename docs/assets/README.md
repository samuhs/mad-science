# Assets

Demo recording and mechanism figure for the Parkinson's group-leakage
example. Both are produced from the committed `results/` files. Regenerating
does not download the dataset: `python run_experiment.py --summary-only`
only reads `results/` and uses the Python standard library.

From the repo root:

```bash
bash docs/assets/src/regenerate.sh
```

Geist and Geist Mono are not in git. `regenerate.sh` expects static Regular
and SemiBold instances (from `fonttools varLib.instancer`) in the gitignored
`docs/assets/fonts/` directory, and a virtualenv at `docs/assets/.venv` with
matplotlib and fonttools. The script's header has the one-time setup.

## Snippets for the top README

Demo GIF, with the final frame as a static fallback:

```html
<picture>
  <source srcset="docs/assets/summary.gif" type="image/gif">
  <img src="docs/assets/summary.png" width="800" alt="Terminal reprint of the Parkinson's group-leakage summary.">
</picture>
```

The same demo in Markdown, linking the GIF and showing the PNG:

```markdown
[![Terminal reprint of the Parkinson's group-leakage summary.](docs/assets/summary.png)](docs/assets/summary.gif)
```

Or the GIF on its own:

```markdown
![Terminal reprint of the Parkinson's group-leakage summary.](docs/assets/summary.gif)
```

Mechanism figure (1600×900). `mechanism_nearest_neighbour@2x.png` (3200×1800)
and `mechanism_nearest_neighbour.svg` are the same drawing:

```markdown
![Share of test recordings whose nearest training neighbour is the same subject, naive row split versus honest subject-disjoint split.](docs/assets/mechanism_nearest_neighbour.png)
```
