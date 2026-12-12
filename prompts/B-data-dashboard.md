<!-- Owner B · role: data-dashboard · generated from docs/StarForge_Parallel_Prompts.md -->
# StarForge prompt — owner B (data-dashboard)

> **Scaffold note:** the bootstrap commit already exists in this repository. Do not recreate
> the tree. Read `AGENTS.md`, `.github/owners.json`, and `docs/SCAFFOLD.md` first. Replace
> only your own stubs, in your own paths, through small pull requests.
>
> **Dashboard acceptance (all owners):** priority 1 for any candidate is a level strip:
> input raw with dropped points marked -> screened raw + trend -> cleaned/flattened ->
> phase-folded transit, each captioned with what changed. B owns the dashboard; A owns
> the results schema; nobody recomputes science in the dashboard.

You are an AI coding agent working for B on team NINFINIX's hackathon project "StarForge". Follow AGENTS.md.
You may edit ONLY: starforge/data/, dashboard/, tests/data/. Work in your fork on branches named b/<topic>,
and open pull requests into the upstream repository (see the git commands in the plan). Open a first small PR
within 30 minutes of getting the repo.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter": clean Kepler/K2 light curves without
erasing transits, find repeating dips, vet and rank candidates with a calibrated confidence, report accuracy,
and show raw / cleaned / folded views per candidate. 12 hours total. Read starforge/contracts.py first.
Everything you write is checked against the frozen signatures there.

SCAFFOLD START (do not recreate the tree)
- starforge/data/loader.py and clean.py are labelled SCAFFOLD STUB; replace them with the real
  lightkurve/wotan implementations described below, keeping the exact signatures.
- dashboard/app.py, dashboard/data_access.py and dashboard/plots.py already work against
  fixtures/stub_results/: leaderboard, quick check (raw+trend / cleaned / folded), periodogram,
  flags, accuracy and case study. Extend them; do not replace the quick-check contract.
- Your first PR within 30 minutes should be small: a loader/cache test, or a missing-file
  dashboard test. Then land the real loader and cleaning in separate PRs.
- Verify with: pytest tests/data -q and streamlit run dashboard/app.py (stub results must load).
- docs/DASHBOARD.md is the acceptance checklist. Folding/binning for display is allowed;
  re-cleaning or re-ranking in the dashboard is not.

YOU WRITE

1) starforge/data/loader.py
   load_star(star_id, mission, cache_dir="data/cache", author=None, offline=False, max_points=None) -> LightCurve
   - Use lightkurve. Kepler: long cadence, PDCSAP, stitch quarters. K2: author may be "EVEREST" or "K2SFF" (None ->
     lightkurve default). Check the installed lightkurve API with help(); keep all API-specific code inside ONE private
     function _download() so a version difference is a one-place fix.
   - Drop flagged and NaN points, convert to float64 arrays, sort by time, normalise by the median so median == 1.
     Scale flux_err the same way. Store meta: product, author, cadence_days, download_date, n_removed.
   - Cache to <cache_dir>/<slugify(star_id)>_<mission>_<author>.npz. offline=True reads only the cache and raises
     FileNotFoundError with a helpful message if it is missing. max_points keeps the first N rows after cleaning.
   - Print one line per download with seconds taken (measured), so everyone can size the star list.
   Tests (offline, no network): synthetic cache round-trip, offline error, normalisation, sorting. Mark any real
   download test @pytest.mark.network.

2) starforge/data/clean.py
   clean_lightcurve(lc, window_days=1.0, protect=None, clip_sigma=4.0) -> CleanLC
   - Step 1: fit a biweight trend (wotan, return the trend) on the normalised flux.
   - Step 2: clip POSITIVE outliers only: iteratively drop points more than clip_sigma robust sigma ABOVE the trend
     and refit, until nothing more is clipped. Never clip negative points; they may be transits. Count removals in
     n_removed["positive_outliers"].
   - Step 3: protect. If protect (a list of Candidate) is given, mark in-transit points of every candidate
     (|time - transit centre| < 0.75 * duration) and compute the trend from the other points only, then interpolate the
     trend onto all times (np.interp). Use window = max(window_days, 3 * longest protected duration).
   - Output: flux_raw (normalised, flares clipped, NOT flattened), flux_flat = flux_raw / trend, trend, n_removed.
   - Provide a helper depth_preservation_ratio(lc, period, t0, depth, duration) in the same file that injects a transit
     with a simple box, cleans with and without protection, and returns recovered_depth / injected_depth for both.
     Print measured values in the test; do not hard-code any expected ratio.
   Tests on fixtures/synthetic_lc.npz: positive outliers removed, negative dips kept, protected trend stays flat
   under the transit while the unprotected trend dips, output arrays equal length and finite.

3) dashboard/app.py  (Streamlit; run with: streamlit run dashboard/app.py)
   - Read ONLY files under results/ (fall back to fixtures/stub_results/ if results/ is empty). Never recompute science.
     Folding a light curve by a given period and t0 and binning it for display is plotting, and is allowed.
   - Data you can rely on (written by A):
       results/candidates.json   list of Candidate dicts: star_id, period, t0, duration, depth, snr, sde, n_transits,
                                 detector, flags {name: {flag, severity, value, threshold, note}}, fap, confidence,
                                 tier, rank, notes. NaN is stored as null.
       results/stars/<slug>.npz  time, flux_raw, flux_flat, trend, flux_err, periods, power  (slug = contracts.slugify)
       results/accuracy.json     {n_planets, n_eb, n_quiet, n_null, far, sde_threshold, detector, generated, and the
                                 metrics recall, precision_at {"10","20"}, period_accuracy, eb_rejected,
                                 quiet_false_alarm; each metric = {k, n, value, ci: [lo, hi]}}
       results/injection_recovery.parquet  (optional) columns period, depth, recovered, sde
       results/pair_summary.json {verdict: {label, lam, p_value, power, notes}, power_check: {...}}
       results/pair_profile.parquet (dP, loglike), results/pair_controls.parquet (kind, split, lam, ...)
   - Page 1 Leaderboard: table sorted by rank with tier badge, period, depth, duration, SNR, SDE, confidence with its
     interval, detector, and the flag chips. Filter by tier. A caption states that confidence is 1 minus the empirical
     false-alarm probability, not the probability of a planet.
   - Page 2 Candidate detail: raw flux with the trend overlaid, cleaned flux, folded and binned transit with the
     in-transit window shaded, SDE spectrum with the peak marked, and the full flag table with values and thresholds.
     Flags that were not evaluated show "not evaluated", never a green tick.
   - Page 3 Accuracy: metrics as a table with intervals, plus the recovery map if the parquet exists.
   - Page 4 Case study: verdict box (including "abstain"), the dP profile with dP = 0 marked, null vs alternative
     histograms of Lambda with the observed value, and a fixed panel "What photometry cannot tell you": sky position
     of each dip, planet vs binary, masses and stability, the probability that a planet exists.
   - Missing files give an info message, never a stack trace. Light and dark readable. Add a dashboard/README note
     with the run command.
   Tests: a pure-function test of any data-loading helpers (no Streamlit needed).

TIMELINE
  H0-1   set up env, fork, first PR (a tiny test or the loader skeleton); verify the existing dashboard shell on stub_results
  H1-2   loader + cache + tests -> PR
  H2-4   clean + protect + tests -> PR; print measured seconds per star so A can size the run
  H4-8   dashboard pages 1-2 on stub results, then on real results as they appear -> PRs
  H8-11  accuracy and case-study pages; polish; make sure nothing crashes on missing files
  H11-12 bug fixes only. No new features after hour 11.

WHEN BLOCKED: write it in starforge/data/NOTES.md, tell A, and continue against the stubs.
DONE WHEN: pytest tests/data passes offline; the dashboard renders both stub and real results with no crash.
