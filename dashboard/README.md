# Dashboard (owner B)

```bash
streamlit run dashboard/app.py
```

Reads `results/` when it exists; otherwise `fixtures/stub_results/`, with a visible
STUB banner. It never recomputes science. Folding and binning are display operations.

## Files

| File | Role |
|---|---|
| `app.py` | Streamlit pages: leaderboard, candidate quick check, accuracy, case study |
| `data_access.py` | Pure numpy/stdlib loaders, fold, bin, confidence interval; unit-tested |
| `plots.py` | Matplotlib figures: raw+trend / cleaned / folded, periodogram, ΔP, controls |

## Quick check (the acceptance contract)

Selecting a candidate shows, in one view:

1. raw flux with the fitted trend;
2. cleaned/flattened flux;
3. phase-folded transit, binned, with the in-transit window shaded;
4. first-pass periodogram with the candidate period marked;
5. the full flag table (including “not evaluated”);
6. confidence = 1 − empirical FAP with the stored 95% interval.

Full checklist: `docs/DASHBOARD.md`.

## Adding a page

Keep loaders in `data_access.py` and figures in `plots.py`; `app.py` only arranges them.
Do not read `data/cache/`, call the pipeline, or re-clean a light curve here.

## Missing files

Every optional panel must show an information message, never a stack trace. The
leaderboard, quick check, accuracy and case study pages are independent.
