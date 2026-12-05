# NMR training notebooks (Morning Star Missions)

Python notebooks for reading NMR stability data, using the public spectra behind three open papers
on molecules in concentrated sulfuric acid (the Venus cloud question). A small package, `nmrtrain`,
fetches and caches the spectra, labels them, runs the checks and saves the hand-in. The analysis
stays in the notebooks, in the field's own calls (nmrglue, scipy, numpy, matplotlib), and so does
the judgment: what to compare, what the peaks say, and the verdict.

> **Answer keys:** the notebooks compare a verdict only with calls the papers state (Ala-Ala and
> Gly-Gly in 98% acid). For every other case, members check their call against the paper's
> tables. There is no PyPI package; the notebooks install `nmrtrain` from this repository.

**Why it is a package.** Each notebook's setup cell runs `pip install` on this repository (see
Colab below), so `nmrtrain` is built as a normal Python package (hatchling) and installs anywhere
pip does. It supports Python 3.11 to 3.15; Colab currently runs 3.13.

## The notebooks

| # | Notebook | Where it is used | Time | Open in Colab |
|---|---|---|---|---|
| 01 | Do protein building blocks survive Venus's acid? Check the lab's answer yourself | Bootcamp (ONB-102): its three NMR steps, Parts 0 to 5 in order | 2 to 3 hours | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Rakiura-Inc/morning-star-nmr/blob/main/notebooks/01_capstone_ala_ala_vs_gly_gly.ipynb) |
| 02 | Does weaker acid change what survives? Test one small peptide at two acid strengths (you pick it) | NMR project (RES-102), step 1, after notebook 01 | 60 to 90 min | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Rakiura-Inc/morning-star-nmr/blob/main/notebooks/02_one_dipeptide_both_acids.ipynb) |
| 03 | Can a molecule change but not fall apart? Find the change in an amino acid's spectra | NMR project (RES-102), step 2 (Parts 1 to 4), and the Extra on serine (Part 5) | 60 to 105 min | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Rakiura-Inc/morning-star-nmr/blob/main/notebooks/03_amino_acid_side_chains.ipynb) |
| 04 | Can you trust the instrument's spectrum? Process the raw data yourself | NMR project (RES-102), step 3 | 30 min | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Rakiura-Inc/morning-star-nmr/blob/main/notebooks/04_process_raw_fids.ipynb) |
| 05 | Did the molecule really split in two? Count the peaks in a carbon spectrum | NMR project (RES-102), an Extra (optional) | 30 min | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Rakiura-Inc/morning-star-nmr/blob/main/notebooks/05_read_a_13c_series.ipynb) |

Each notebook has:

* a short introduction
* **predict, then reveal**: the reveal cell will not run until you enter a prediction
* worked cells that you run and read
* a **What you need** (or **What to look at**) cell before every question: the facts it rests on,
  and a figure or table where it helps. The teaching lives here; the steps on Rakiura are short
  tickets that link to the part they need
* a **RECORD YOUR ANSWER** box above every cell a member fills in: what gets saved, where to look,
  how to fill it in, and two fold-out hints; each recording cell confirms what it saved
* the verdict recorded one field at a time, next to the plot that answers it, then shown as one
  table before the hand-in (with a filled example row)
* trap checks next to the cells they apply to
* a hand-in cell that puts the notebook itself, the figures and the answers on the step on Rakiura

Cells carry tags (`context`, `setup`, `worked`, `predict`, `do`,
`reveal`, `check`, `handin`, `extra`); committed notebooks carry no outputs.

Executed copies are in `notebooks/executed/`: a first pass with blank answers, as a member first
sees it, with the traps firing.

Two pages in `docs/` go with the steps: [the triage score sheet](docs/triage-score-sheet.md) (the
bootcamp's three tests for a gas) and [Working in NMRium](docs/working-in-nmrium.md) (the same
spectra in the browser, without code, and what to hand in from there).

## Try it locally

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs the right
Python, the locked dependencies (`uv.lock`) and the Rakiura helper.

```sh
git clone https://github.com/Rakiura-Inc/morning-star-nmr.git
cd morning-star-nmr
make local          # uv sync, then opens Jupyter Lab on the notebooks
```

`make local` installs the Rakiura notebook helper from
[Rakiura-Inc/rakiura-py](https://github.com/Rakiura-Inc/rakiura-py), at the commit in `uv.lock`.
To try a local checkout of the helper instead, run
`uv run --with /path/to/rakiura-py jupyter lab notebooks`. Without the helper (or without a key),
the notebooks run in offline mode. Other targets:

```sh
make test           # pytest, in parallel and in random order (about 10 s; no network)
make lint           # ruff on the package, scripts, tests and notebooks
make hooks          # every git hook CI runs (uvx prek run --all-files)
make run            # execute all five notebooks headless into notebooks/executed/ (blank answers)
```

Without make, the same commands are `uv sync`, `uv run pytest`, `uv run ruff check .` and
`uv run scripts/run_notebooks.py`. To run the hooks on every commit: `uvx prek install`.

Dependencies are kept current by Renovate (`renovate.json5`): it opens pull requests for new
releases and refreshes `uv.lock` weekly.

**Data.** The first run of each notebook downloads only the spectra it needs (2 to 5 MB) from
Zenodo: one partial download per spectrum, at most about two requests a second, each checked
against its CRC and cached in `notebooks/nmr_data/`. If you are offline or already have the
archives, point `NMRTRAIN_LOCAL` at the folders that hold them (separated by `:`) and nothing is
downloaded:

```sh
NMRTRAIN_LOCAL=/path/to/zenodo/archives make local
```

If Zenodo refuses partial downloads, the package falls back to the whole archive once (100 to 270
MB, cached), and to `NMRTRAIN_MIRROR` (a base URL serving the inner zips) when one is set.

## Colab

The badges above open each notebook from GitHub. The setup cell installs the package and the
Rakiura helper (about 30 s):

```python
%pip install -q "nmrtrain @ git+https://github.com/Rakiura-Inc/morning-star-nmr@main"
%pip install -q "rakiura @ git+https://github.com/Rakiura-Inc/rakiura-py@main"
```

Pin `nmrtrain` to a release commit with `scripts/set_repo.py OWNER/NAME --pin <sha>`. A member
connects by running the Connect to Rakiura cell under the setup cell and clicking Allow on the link
it prints, again in each new Colab session (or adds a `RAKIURA_KEY` secret in Colab's Secrets panel). A hand-in
cell that runs before the member connects asks them to connect first. Offline outside Colab, it keeps a backup
in `handin/` on the computer.

## Connecting to Rakiura

`nmrtrain.portal` uses the Rakiura helper
([`rakiura`](https://github.com/Rakiura-Inc/rakiura-py)) when it is installed. When it is not, offline mode makes the same calls locally.

| Call in the notebook | Live (helper installed and connected) | Offline |
|---|---|---|
| `nt.portal.connect(NOTEBOOK)` | `rakiura.start(notebook=..., repo=...)`: opens a run with the notebook path, repository, commit and where it runs; prints "Connected to Rakiura as <name>." | prints "Not connected to Rakiura. ..." |
| `nt.portal.connect(NOTEBOOK, sign_in=True)` | the Connect cell: the same, and signs in with one click if no key is saved (prints a link) | as above |
| `nt.portal.done(part, figures, numbers)` | `rakiura.done(...)`: ticks the checklist item linked to that part, stages figures and up to 20 numbers | logs to `handin/rakiura_progress.json` |
| `nt.record.handin(part, ...)` | connects first if needed; the above, plus the answers as `<part> results.md` (a table) and `<part> verdict.json` on the part's step, and `rakiura.hand_in(part)`, which puts the notebook itself, outputs included, on the step | outside Colab, a backup of the PNGs and `verdict.json` in `handin/<part>/` |
| `nt.portal.submit()` | `rakiura.submit()`: sends the step for review; never automatic | says nothing was sent |

Live mode starts on its own when the helper is installed and a key is available without a click
(`RAKIURA_KEY`, Colab Secrets, or a key saved by an earlier sign-in). The Connect cell
(`sign_in=True`, also `nt.portal.go_live()` or `RAKIURA_LIVE=1`) signs in with one click; the setup
cell never waits for one. `RAKIURA_LIVE=0` forces offline, Connect cell included.

**Part names** (link each to a checklist item in Rakiura under Settings > Notebook links; the
notebooks carry no Rakiura ids). Full list with descriptions: `notebooks/rakiura_steps.json`.

| Notebook | Project | Parts |
|---|---|---|
| 01 | ONB-102 | `capstone-predict`, `alanine-verdict`, `capstone-stack`, `capstone-compare`, `capstone-verdict`; `glygly-reading` (the RES-102 Extra on Gly-Gly) |
| 02 | RES-102 | `dipeptide-stack`, `dipeptide-verdict` |
| 03 | RES-102 | `amino-acid-stack`, `amino-acid-verdict`, `serine-verdict` |
| 04 | RES-102 | `raw-overlay` |
| 05 | RES-102 | `c13-verdict` |

**Step ids** are needed only to stage the verdict file. Each part in `notebooks/rakiura_steps.json`
names its step (for example `"capstone-verdict": {"step": "ONB-102-D7", ...}`); a `"step"` beside
`"parts"` (the older format) still covers every part that names none. `RAKIURA_STEP` overrides both
for one session, and `NMRTRAIN_STEPS` points at another file. The file ships inside the package, so
Colab finds it. A part with no step: members attach `verdict.json` by hand.
Research projects still close other members' threads on first approval (D19), so notebooks 02
to 05 need per-member mode before many members hand in on one step.

## Checks and answer keys

Trap checks run in every notebook and never stop it. They flag:

* a mirrored ppm axis (the acid peak must sit near 11.4 to 11.5 ppm in 98% acid, 11.7 to 12.1 in 81%)
* spectra out of time order (by label and by acquisition date)
* acid-peak drift over 0.2 ppm
* traces scaled to the acid peak
* broad early peaks
* fading NH signals
* signal loss with nothing new (possible precipitation)

Feedback compares a call with a published call where the key has one (Ala-Ala and Gly-Gly in
98% acid; Petkowski et al. 2024, *Scientific Reports* 14, 17083). For any other dipeptide case it
says: check your call against Table 1 (81%) and Table 2 (98%) of the paper. For the amino acids:
check it against Table 1 of M. D. Seager et al. 2024, *Astrobiology* 24, 386. It never grades.
"Unsure" is always accepted.

**Spectra are never re-referenced to the acid peak by default.** That peak drifts (about 0.07 ppm
over four months, in Ala-Ala and in Gly-Gly alike), and aligning on it distorts every comparison. Keep the instrument's ppm scale.

The keys and their sources: [`nmrtrain/answer_keys/README.md`](nmrtrain/answer_keys/README.md).

## Shared results table

`replication/` holds the schema, an empty `replications.csv`, and `update_table.py`. A maintainer
runs the script on the lines from approved notebook 02 hand-ins to append them and regenerate the
20 x 2 grid. See
[`replication/README.md`](replication/README.md).

## Data and attribution

Most spectra are not in this repository. They are fetched at run time from Zenodo, all
**CC BY 4.0**. Two exceptions, unchanged copies under the same licence: the three alanine practice
files in [`data/alanine/`](data/alanine/) (Zenodo 8381013; the notebooks load them from here
first and fall back to Zenodo) and one test fixture in `tests/fixtures/` (Zenodo 11223995).

* Petkowski, J. J., Seager, M. D., Bains, W., Seager, S. (2024). Supplementary datasets for
  *General instability of dipeptides in concentrated sulfuric acid as relevant for the Venus cloud
  habitability*, Zenodo, [10.5281/zenodo.11223995](https://doi.org/10.5281/zenodo.11223995).
  Paper: *Scientific Reports* 14, 17083 (2024), doi:10.1038/s41598-024-67342-w.
* Seager, M. D., Seager, S., Bains, W., Petkowski, J. J. (2023). Supplementary datasets for
  *Stability of 20 biogenic amino acids in concentrated sulfuric acid*, Zenodo,
  [10.5281/zenodo.8381013](https://doi.org/10.5281/zenodo.8381013). Paper: *Astrobiology* 24, 386 (2024).
* Petkowski, J. J., Seager, M. D., Bains, W., Grimes Jr, J. H., Seager, S. (2024). Supplementary
  datasets for *Mechanism for peptide bond solvolysis in 98% w/w concentrated sulfuric acid*,
  Zenodo, [10.5281/zenodo.11122291](https://doi.org/10.5281/zenodo.11122291).

`fetch` prints the citation every time it runs. Machine-readable: [`CITATION.cff`](CITATION.cff).

## Licence

MIT, copyright 2026 Rakiura Inc.: see [`LICENSE`](LICENSE). The licence does not cover the data:
the spectra (including `data/alanine/` and the test fixture in `tests/fixtures/`) stay under their
authors' CC BY 4.0, credited above under "Data and attribution".

## Publishing

From the repository folder:

```sh
gh repo create Rakiura-Inc/morning-star-nmr --public --source . --push
# optional: pin the notebooks' install line to the pushed commit, then push again
uv run scripts/set_repo.py Rakiura-Inc/morning-star-nmr --pin "$(git rev-parse HEAD)"
git commit -am "Pin notebooks to the package commit" && git push
```

`scripts/set_repo.py NEW_OWNER/NEW_NAME` renames the repository everywhere it appears (Colab
links, install lines, `CITATION.cff`, `nmrtrain/portal.py`, `nmrtrain/data.py`) if it ever moves.

## Layout

```
nmrtrain/        data (Zenodo fetch, records.json, manifests/), io, process, peaks, plot, checks, answers,
                 record, portal; answer_keys/ holds published calls only (JSON)
notebooks/       01 to 05, rakiura_steps.json, executed/
docs/            triage-score-sheet.md, working-in-nmrium.md
data/alanine/    the three alanine practice spectra (CC BY 4.0, Zenodo 8381013)
replication/     schema.json, replications.csv, update_table.py
scripts/         build_manifest.py, run_notebooks.py, set_repo.py
tests/           pytest, with one fixture spectrum
```
