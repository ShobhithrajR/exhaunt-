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

Selecting a candidate shows the level strip in one view, each panel captioned with
what changed:

1. input raw with every dropped point still visible: quality/NaN drops as grey `x`,
   clipped positive outliers (flares) as orange `x`, plus the removal counts;
2. screened raw with the fitted trend overlaid;
3. cleaned/flattened flux (`flux_raw / trend`);
4. phase-folded transit, binned, with the in-transit window shaded;
5. first-pass periodogram with the candidate period marked;
6. the full flag table (including "not evaluated");
7. confidence = 1 - empirical FAP with the stored 95% interval.

Older star files without `time_in`/`flux_in`/`stage` fall back to the three-panel
view (raw + trend, cleaned, folded) with an information message, never an error.

Full checklist: `docs/DASHBOARD.md`.

## Adding a page

Keep loaders in `data_access.py` and figures in `plots.py`; `app.py` only arranges them.
Do not read `data/cache/`, call the pipeline, or re-clean a light curve here.

## Missing files

Every optional panel must show an information message, never a stack trace. The
leaderboard, quick check, accuracy and case study pages are independent.
