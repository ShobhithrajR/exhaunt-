# Five-minute demo

Run from the repository root. Demo from the `known-good-h12` tag, not an unpinned
working tree. Have a terminal and the dashboard open before you start.

## 0. Before the audience (5 minutes earlier)

```bash
source .venv/bin/activate
pytest -q
streamlit run dashboard/app.py
```

Confirm: the sidebar says `results/` (or `STUB fixture results` if no run yet), the
leaderboard loads, and the quick-check page renders all three panels.

## 1. The problem (45 s)

“Kepler watched ~200,000 stars. A transiting planet makes a tiny repeating dip —
often 1 part in 1,000, sometimes less. The hard part is not finding a dip; it is
cleaning the star’s own variability without deleting the dip, then proving the
candidate is not an eclipsing binary, a blend, or noise.”

## 2. The pipeline (60 s)

Show the README diagram / `starforge/pipeline.py`:

`load → clean (protect) → search → vet → empirical FAP → rank → dashboard`

Say explicitly: no ML, no LLM in any scientific decision.

## 3. Live run (60 s)

```bash
python run_pipeline.py --stars configs/smoke.txt --mission kepler --offline
```

Point at the printed per-star seconds and `results/candidates.json`. If the network or
dependencies misbehave, use `--offline`; the fixture-backed loader still runs.

## 4. Dashboard quick check (90 s)

Open **Candidate quick check** and walk left to right:

- **Input raw**: the marked points are exactly what cleaning removed (flares, bad
  samples); nothing vanishes without a label.
- **Screened raw + trend**: the trend followed the slow systematics, not the dips.
- **Cleaned**: the transit survives flattening.
- **Folded**: periodic, flat-bottomed, inside the shaded window.
- **Flags**: which false-positive tests fired, with threshold and value.
- **Confidence**: 1 − empirical FAP with a 95% interval; **not** a planet probability.

Then switch to the eclipsing-binary candidate and show the hard flags and
`likely_fp` tier. This is the difference between “a dip” and “a planet candidate”.

## 5. Accuracy and honesty (60 s)

Open **Accuracy**. Read a metric with its interval, e.g. recall `k/n` and
`[lo, hi]`. Say which command produced it and that quiet stars may hide planets.

If Layer 2 is done, open **Case study**: verdict, ΔP profile, null vs alternative Λ.
If it is not done, say so and show the **abstain** box. Abstaining is a result.

## 6. Close (15 s)

“We find, vet and rank candidates; we calibrate confidence against a planet-free null;
we show the raw, cleaned and folded evidence in one screen; and we state what
photometry cannot tell you.”

## Backup plan

| Failure | Fallback |
|---|---|
| Network / MAST down | `--offline`, committed fixtures |
| TLS install broken | `transitleastsquares==1.32` + wotan biweight (recorded in C's NOTES) |
| Dashboard port busy | `streamlit run dashboard/app.py --server.port 8502` |
| Real results missing | the dashboard automatically shows committed stub results, clearly labelled STUB |
| Layer 2 unfinished | show the abstain page; do not improvise a verdict |
| Projector-only | run the same script with `--out` to a temp directory and show the JSON |

Never present stub accuracy as measured. Never claim a planet.
