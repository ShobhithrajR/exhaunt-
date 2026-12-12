# StarForge — Exoplanet Signal Hunter

**Team NINFINIX · hackathon problem SW-3 · 12-hour build**

StarForge cleans Kepler/K2 light curves without erasing transits, finds repeating
dips, vets false-positive signatures, ranks candidates with an empirical false-alarm
calibration, reports accuracy on stars with known answers, and puts the evidence in
front of a human in one quick-check dashboard.

> **Scaffold status.** This repository is the bootstrap tree: frozen contracts,
> runnable stubs, committed fixtures, tests and a working dashboard shell. Every
> stub is labelled `SCAFFOLD STUB` in its docstring and is replaced by its owner.
> Stub results are display fixtures, **not measured scientific results**.

---

## What the finished project does

**Layer 1 — the main deliverable**

1. **Load** Kepler/K2 photometry (PDCSAP, stitched, cached, median-normalised).
2. **Clean** with a biweight trend, clipping positive outliers only and protecting
   known transit windows so the search does not erase its own evidence.
3. **Search** with TLS (GP-detrended first choice, flattened TLS fallback) or BLS;
   report period, epoch, duration, depth, SNR, SDE and transit count.
4. **Vet** each candidate: odd/even depth, secondary eclipse, V-shape, duration,
   low SNR, single-event dominance, few transits, harmonic relation.
5. **Rank** with an empirical FAP from a planet-free null and show a confidence
   interval. Confidence is `1 − FAP`; it is not the probability of a planet.
6. **Report accuracy** on a labelled truth set with Clopper–Pearson intervals.
7. **Display** a leaderboard and a per-candidate quick check: input raw with dropped
   points marked, screened raw + trend, cleaned flux, folded transit, periodogram and
   every flag with its threshold.

**Layer 2 — optional paired-period audit**

Two near-equal-period signals on one star (showcase EPIC 212700926, K2) are tested
with a joint model, a ΔP profile, injected null/alternative controls and a fixed
decision rule. If calibration is not finished by gate G2, Layer 2 is **cut**, not
faked; the dashboard shows an honest abstain.

---

## Quick start

Python 3.11 is the supported version.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. offline unit/integration tests
pytest -q

# 2. pipeline on the five-star smoke list (fixture-backed until B lands the loader)
python run_pipeline.py --stars configs/smoke.txt --mission kepler --offline

# 3. dashboard
streamlit run dashboard/app.py
```

`fixtures/` is committed. Regenerate it deterministically at any time:

```bash
python fixtures/make_fixtures.py
```

The dashboard automatically uses `results/` when it exists and falls back to
`fixtures/stub_results/`, with a visible STUB warning.

---

## Dashboard — the quick-check deliverable

Open **Candidate quick check** and select a candidate. One screen shows:

| Panel | What it answers |
|---|---|
| **Input raw** | What did we start with, and exactly which points were dropped or clipped? |
| **Screened raw + trend** | Do the survivors still contain the dip, and does the trend follow only the systematics? |
| **Cleaned flux** | Is the signal still there after flattening? |
| **Folded transit (binned)** | Is the dip periodic, flat-bottomed, and inside the shaded window? |
| **Periodogram** | Is the peak the reported period, and how strong is it? |
| **Flag table** | Which false-positive tests fired, with value and threshold. |
| **Confidence** | 1 − empirical FAP with a 95% interval, explicitly not a planet probability. |

The four curve panels form the level strip: each is captioned with what changed at that
level (`quality −a · NaN −b · clipped −c`, `trend fitted here`, `trend divided out`).

Other pages:

- **Leaderboard** — rank, tier, period, depth, duration, SNR, SDE, confidence with
  interval, transit count, detector, filterable by tier.
- **Accuracy** — recall, precision@10/20, period accuracy, EB rejection, quiet-star
  false alarms, each with counts and intervals.
- **Case study** — verdict box (including `abstain`), ΔP profile, null vs alternative
  Λ controls, and a fixed panel **What photometry cannot tell you**.

The dashboard never recomputes science. Folding and binning are display operations.
See `docs/DASHBOARD.md` for the acceptance checklist and the results schema.

---

## Repository map

```text
starforge/
├── starforge/                 # Python package
│   ├── contracts.py           # frozen dataclasses + signatures (A)
│   ├── pipeline.py            # clean -> search -> vet -> rank (A)
│   ├── rank/                  # empirical FAP + ranking (A)
│   ├── decide/                # Layer 2 decision rule (A)
│   ├── data/                  # loader + cleaning (B)
│   ├── detect/                # TLS/BLS search (C)
│   ├── pair/                  # noise, templates, ΔP profile (C)
│   └── vet/, validate/        # flags, truth, injection, metrics (D)
├── dashboard/                 # Streamlit app + display-only helpers (B)
├── fixtures/                  # seeded synthetic curves + stub results (A)
├── configs/smoke.txt          # five-star smoke list
├── tests/                     # integration/rank (A) and owner test folders
├── run_pipeline.py            # Layer 1 CLI
├── run_case_study.py          # Layer 2 CLI
├── prompts/                   # role prompts for A, B, C, D
├── docs/                      # scaffold, dashboard, team, demo, handbook
├── .github/                   # ownership table + path-guard/CI
├── AGENTS.md                  # rules every AI tool must follow
└── requirements.txt
```

---

## Ownership and conflict-free pull requests

One main repository (A's), three forks, **zero shared edit paths**.

| Owner | Role | Edits |
|---|---|---|
| **A** | integrator, contracts, ranking, pipeline, CI, docs | `starforge/contracts.py`, `pipeline.py`, `rank/`, `decide/`, `run_*.py`, `configs/`, `fixtures/`, `tests/integration/`, `tests/rank/`, root config, `.github/`, `docs/`, `prompts/` |
| **B** | data + dashboard | `starforge/data/`, `dashboard/`, `tests/data/` |
| **C** | detection + pair statistics | `starforge/detect/`, `starforge/pair/`, `tests/detect/`, `tests/pair/` |
| **D** | vetting + validation | `starforge/vet/`, `starforge/validate/`, `tests/vet/`, `tests/validate/` |

How conflicts are prevented:

1. Paths are disjoint, and CI's `path-guard` fails any PR that touches a file outside
   the author's paths (read from the **base** commit, so a PR cannot grant itself paths).
2. `starforge/contracts.py` is frozen after bootstrap and checked by a signature test.
3. Teammates code against committed stubs, so nobody waits for a dependency.
4. Small PRs (one per hour) rebased on `upstream/main`; merge order A, B, C, D.
5. Generated `results/` and `data/cache/` are git-ignored, so runs never collide.

**A's one-time GitHub setup** (after filling real logins):

```bash
# replace REPLACE_A..REPLACE_D in .github/owners.json and CODEOWNERS first
git init
git add .
git commit -m "bootstrap: StarForge scaffold with frozen contracts and dashboard"
git branch -M main
gh repo create <A-user>/starforge --public --source=. --remote=origin --push

# protect main: require PR + 1 approval + path-guard + tests; squash only;
# allow administrators to bypass (A merges A's own PRs);
# require approval for first-time fork PRs; invite B, C, D; update CODEOWNERS.
```

Then each teammate forks and opens a first small PR. Full commands: `docs/TEAM.md`.

---

## 12-hour plan and gates

The plan is deliberately front-loaded: a working search + dashboard first, the
optional Layer 2 last.

| Gate | Hour | Condition |
|---|---|---|
| **G0** | 1 | Bootstrap pushed. B, C, D each opened a first small PR. C knows whether the GP detector installs. |
| **G1** | 4 | `run_pipeline.py` writes `results/candidates.json` for ≥5 real stars; dashboard renders it. |
| **G2** | 8 | Real `accuracy.json` and `null_table.parquet` exist. **If not, cancel Layer 2** and finish validation depth. |
| **G3** | 11 | Layer 2 has a result, an honest abstain, or is cut. |
| **Freeze** | 12 | Tag `known-good-h12`; demo from the tag. Hours 12–24 are recovery/rehearsal only. |

Priority order when behind: working search → cleaning that preserves transits →
calibrated ranking → dashboard → accuracy → case study.

Detailed role timelines are in `prompts/`.

---

## Contracts and result files

Written by A, read by B:

| Path | Contents |
|---|---|
| `results/candidates.json` | list of `Candidate` dicts: star, period, t0, duration, depth, SNR, SDE, transits, detector, `flags`, `fap`, `confidence`, `fap_lo`, `fap_hi`, tier, rank, notes |
| `results/stars/<slug>.npz` | `time`, `flux_raw`, `flux_flat`, `trend`, `flux_err`, `periods`, `power`, plus level-strip `time_in`, `flux_in`, `stage`, `n_quality`, `n_nan`, `n_clipped` |
| `results/accuracy.json` | counts, FAR, threshold, detector, date; each metric = `{k, n, value, ci}` |
| `results/null_table.parquet` | per-star null rows (`sde_top`, `period_top`, `n_candidates`, detector) |
| `results/injection_recovery.parquet` | optional recovery map (`period`, `depth`, `recovered`, `sde`) |
| `results/pair_summary.json` | verdict (`label`, `lam`, `p_value`, `power`, notes), power check |
| `results/pair_profile.parquet` | `dP`, `loglike`, `signal_lost` |
| `results/pair_controls.parquet` | `kind`, `split`, `dP_true`, `snr`, `lam`, `dP_hat`, `signal_lost`, `seed` |

`slugify("KIC 11904151") == "kic_11904151"` everywhere. NaN becomes `null` in JSON.

Note: `fap_lo` / `fap_hi` were added to `Candidate` in the bootstrap so the dashboard
can show a confidence **interval**. They are filled by `score_and_rank`.

---

## Tests

```bash
pytest -q                     # offline; network tests skipped
pytest tests/rank -q          # A
pytest tests/data -q          # B
pytest tests/detect tests/pair -q       # C
pytest tests/vet tests/validate -q      # D
pytest -m network -q          # only when network access is intended
```

CI runs `path-guard` and `tests` on every PR. Both must be green. If `main` is red,
nobody merges until A reports it green.

---

## What we claim and do not claim

**We claim** candidate periods/depths from a documented search, empirical false-alarm
confidence with intervals, accuracy on a labelled sample, and visible false-positive
flags. Every number must be reproducible by a command in this repository.

**We do not claim** that a candidate is a planet; that confidence is a planet
probability; that photometry alone can resolve blends, masses, radii or stability;
or any accuracy number from the stub fixtures.

---

## Documentation index

| File | Purpose |
|---|---|
| `docs/SCAFFOLD.md` | What is real vs stub, and what A must do before sharing |
| `docs/TEAM.md` | Fork/PR workflow, merge order, 12-hour schedule |
| `docs/DASHBOARD.md` | Quick-check acceptance checklist and data contract |
| `docs/DEMO.md` | Five-minute demo script and backup plan |
| `docs/RUNTIME.md` | Measured runtime table template |
| `docs/StarForge_Parallel_Prompts.md` | Original authored four-prompt plan (reference) |
| `docs/StarForge_Pipeline_Handbook.pdf` | Teaching handbook, pipeline stages and pitfalls |
| `prompts/` | Operational role prompts for A, B, C, D |

---

## Troubleshooting

- **Dashboard says STUB** — no `results/candidates.json` yet. Run the pipeline.
- **`offline=True` but no cache** — the scaffold loader is fixture-backed; B replaces it
  with lightkurve caching and a helpful `FileNotFoundError`.
- **TLS/GP install fails** — fall back to `transitleastsquares==1.32` + wotan biweight;
  record the decision and the commit SHA in `starforge/detect/NOTES.md`.
- **A page shows "not evaluated"** — the flag could not be computed. That is not a pass.
- **Missing parquet panel** — optional until a real validation/pair run writes it.
