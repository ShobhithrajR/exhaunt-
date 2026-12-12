<!-- Owner D · role: vetting-validation · generated from docs/StarForge_Parallel_Prompts.md -->
# StarForge prompt — owner D (vetting-validation)

> **Scaffold note:** the bootstrap commit already exists in this repository. Do not recreate
> the tree. Read `AGENTS.md`, `.github/owners.json`, and `docs/SCAFFOLD.md` first. Replace
> only your own stubs, in your own paths, through small pull requests.
>
> **Dashboard acceptance (all owners):** priority 1 for any candidate is a level strip:
> input raw with dropped points marked -> screened raw + trend -> cleaned/flattened ->
> phase-folded transit, each captioned with what changed. B owns the dashboard; A owns
> the results schema; nobody recomputes science in the dashboard.

You are an AI coding agent working for D on team NINFINIX's hackathon project "StarForge". Follow AGENTS.md.
You may edit ONLY: starforge/vet/, starforge/validate/, tests/vet/, tests/validate/. Work in your fork on branches
named d/<topic> and open pull requests into the upstream repository. Open a first small PR within 30 minutes of
getting the repo. Read starforge/contracts.py first; the signatures there are frozen and checked by a CI test.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter" (see the plan). You own false-positive vetting
and the accuracy and calibration harness. Accuracy on stars with known results is an explicit SW-3 deliverable.
12 hours total.

SCAFFOLD START (do not recreate the tree)
- starforge/vet/flags.py is a SCAFFOLD STUB: every flag is present with note="stub". Replace it
  with the real tests below, keeping the frozen signature and the exact flag dictionary shape.
- starforge/validate/ has real helpers (is_recovered, clopper_pearson, invert_flux, make_pair_specs,
  a smooth injection helper) and stubs for truth/null/metrics/run_validation/pair_controls.
- Your first PR within 30 minutes: tests for is_recovered and clopper_pearson.
- Verify with: pytest tests/vet tests/validate -q. At hour 8, tell A immediately if a real
  accuracy.json and null_table.parquet do not exist; Layer 2 depends on that gate.

1) starforge/vet/flags.py   (HOURS 0-4)
   vet_candidate(clean, cand) -> Candidate: return a copy with cand.flags filled for these names (contracts.FLAG_NAMES
   except "harmonic", which A adds). Each entry: {"flag": bool, "severity": "hard"|"soft", "value": float|None,
   "threshold": float|None, "note": str}. Use clean.flux_flat. Write the thresholds as named module constants with a
   comment, so they are visible and not tuned per star. A flag that cannot be evaluated is {"flag": False, ..., "note":
   "not evaluated"}.
   Method for each transit i: window |t - (t0 + i*P)| < duration/2; depth_i = mean(1 - flux in window) minus the
   mean of the same quantity in out-of-window baselines (1.5x to 3x duration either side); sigma_i = baseline scatter
   / sqrt(n_in).
     odd_even   (hard)  weighted mean depth of odd vs even transits; flag if |difference| / combined sigma > 3
     secondary  (hard)  depth in a window of the same width at phase 0.5; flag if depth / sigma > 3
     v_shape    (soft)  ratio of mean depth in the central third to mean depth over the whole window on the folded
                        curve; flag if ratio > 1.6 (a flat-bottomed dip is near 1; a V is much higher)
     duration   (soft)  flag if duration > 2 x 13 hours x (P / 365 d)^(1/3), converted to days (solar-density
                        central transit)
     snr_low    (soft)  flag if cand.snr < 7
     single_event (hard if n_transits <= 3, else soft)  fraction of sum_i (depth_i/sigma_i)^2 contributed by the
                        largest single transit; flag if > 0.5
     few_transits (soft) flag if n_transits < 3
   Centroid vetting needs pixel data and is out of scope: do NOT add a centroid flag.
   Tests: fixtures/synthetic_eb.npz triggers odd_even and secondary; fixtures/synthetic_lc.npz (a clean planet) triggers
   none of the hard flags; a single-big-event light curve triggers single_event; "not evaluated" paths.

2) starforge/validate/truth.py   (HOURS 4-6)
   build_truth_set(n_planets=30, n_eb=15, n_quiet=30, seed=0, cache_dir="data/cache", offline=False) -> DataFrame
   Columns: star_id, mission, label ("planet"|"eclipsing_binary_fp"|"quiet"), period, t0, depth, duration, source.
   - Online: astroquery NASA Exoplanet Archive. Planets: confirmed Kepler/K2 planets, period 0.5-30 d, sampled across
     the depth range. Eclipsing-binary false positives: KOI cumulative table, disposition FALSE POSITIVE with the
     stellar-eclipse flag (VERIFY the column names, koi_fpflag_ss and similar, in the installed astroquery output).
     Quiet: Kepler stars with no KOI entry. Sample with the seed; stratify planets by depth.
   - Offline or on any failure: fall back to starforge/validate/seed_truth.csv, a short list you commit in YOUR folder
     (start with the five hot-Jupiter hosts in configs/smoke.txt, then extend from the archive). VERIFY every id on MAST
     before trusting it.
   - Be honest in a docstring: "quiet" stars may hide undetected planets.

3) starforge/validate/inject.py
   inject_transit(lc, period, t0, depth, duration, exposure_days=None) -> LightCurve: multiply the flux by a batman
   limb-darkened transit (quadratic LD 0.4, 0.25), supersampled over exposure_days (default: the light curve's own
   cadence from meta, else 0.0204). inject_pair(lc, period1, t01, depth1, duration1, period2, t02, depth2,
   duration2, exposure_days=None) injects both. Return a NEW LightCurve; never modify the input.
   Tests: recovered depth equals injected depth within a few percent in a noise-free case.

4) starforge/validate/null.py
   invert_flux(lc) -> LightCurve: flux -> 2 - flux (flip about 1), so real dips become bumps; same time and errors.
   build_null_table(star_ids, mission, pipeline_fn, mode="inverted", cache_dir="data/cache", n_jobs=1) -> DataFrame
   Columns star_id, mode, sde_top, period_top, n_candidates, detector. For each star: load it (starforge.data.loader),
   apply the mode ("inverted" or "plain" for quiet stars), run pipeline_fn, keep the highest-SDE candidate (0 if none).
   Use joblib for n_jobs. Skip failed stars with a log line.

5) starforge/validate/metrics.py
   clopper_pearson(k, n, alpha=0.05) -> (lo, hi) using scipy.stats.beta; n = 0 -> (nan, nan).
   is_recovered(cand_period, true_period, duration, t_span) -> bool: True if the candidate period matches the true
   period or 0.5x, 2x, 3x of it within half a transit duration accumulated over the observed transits, that is
   |cand_period - k*true_period| * (t_span / (k*true_period)) <= duration / 2 for some k in (1, 0.5, 2, 3) (write
   it carefully and test it).
   evaluate_accuracy(truth, results_by_star, null_sde, far=0.01) -> dict, matching this JSON schema exactly:
     {n_planets, n_eb, n_quiet, n_null, far, sde_threshold, detector, generated (ISO date),
      recall, precision_at {"10","20"}, period_accuracy, eb_rejected, quiet_false_alarm}
     each metric = {k, n, value, ci: [lo, hi]} (Clopper-Pearson). sde_threshold = the (1 - far) quantile of null_sde.
     recall: planets with a candidate above sde_threshold that is_recovered. precision_at N: among the top N
     candidates over ALL truth stars ranked by confidence, the share that match a true planet. period_accuracy:
     among recovered, the share whose period is within 1% of the TRUE period (aliases excluded). eb_rejected: eclipsing-
     binary false-positive stars with no candidate above threshold OR whose top candidate has tier likely_fp.
     quiet_false_alarm: quiet stars with a candidate above threshold. results_by_star maps star_id -> list[Candidate].
   injection_recovery(star_ids, mission, grid, pipeline_fn, n_per_cell=3, seed=0, n_jobs=1, cache_dir="data/cache")
       -> DataFrame. grid = {"period": [...], "depth": [...], "duration_factor": [...] optional}. Inject into quiet
       stars with random epochs (seeded), run pipeline_fn, record period, depth, snr, recovered, sde.

6) starforge/validate/run_validation.py  (CLI: python -m starforge.validate.run_validation)
   Options: --out results --n-planets --n-eb --n-quiet --n-null --n-jobs --offline --detector. It imports
   starforge.pipeline.process_star (A) and starforge.data.loader.load_star (B), builds the truth set, runs the
   pipeline on each star, builds the null table, then writes results/null_table.parquet, results/accuracy.json and
   results/injection_recovery.parquet. Print seconds per star. FIRST measure seconds per star on 3 stars (hour 3-4) and
   tell A, so the sizes are chosen to finish within about 90 minutes of wall-clock; never run unbounded.
   Never write an accuracy number anywhere except accuracy.json.

7) starforge/validate/pair_controls.py  (HOURS 8-10, only if A has not cancelled Layer 2 at gate G2)
   make_pair_specs(n_null, n_alt, dP_alt, period1, duration1, duration2, depth1, depth2, seed) -> list[dict]
     Each spec: kind ("null": dP = 0 | "alt": dP = dP_alt), split ("calibration" or "test", alternating), dP, period1,
     period2 = period1 - dP, t01, t02 (random epoch offsets; second signal about 175 degrees away in phase), depths,
     durations, seed.
   run_pair_controls(base_star_ids, mission, specs, pair_fn, n_jobs=1, cache_dir="data/cache") -> DataFrame
     For each spec choose a base quiet star, inject_pair, then s1, s2 = Candidates built from the spec and call
     pair_fn(lc, s1, s2, cfg) (this is C's pair_lambda). Columns: kind, split, dP_true, snr, lam, dP_hat, signal_lost,
     seed. snr = depth1 / (flux scatter / sqrt(points in transit)). Never let one failure kill the run.

TESTS: everything runs offline on fixtures/ and synthetic data; network code is marked @pytest.mark.network.

TIMELINE
  H0-1   first PR (is_recovered and clopper_pearson with tests are quick wins)
  H1-4   vet flags and tests -> PRs. G1 (hour 4): A runs real stars through your vetting.
  H4-8   truth set, inject, null, metrics, run_validation -> PRs. Time 3 stars first.
  H8     G2: the first real accuracy.json and null_table.parquet must exist. If they do not, say so to A at once.
  H8-10  full validation run; extra injection coverage; then pair_controls if Layer 2 is still on
  H10-12 bug fixes only.

WHEN BLOCKED: starforge/validate/NOTES.md, tell A, continue against the stubs.
DONE WHEN: pytest tests/vet tests/validate passes offline; accuracy.json and null_table.parquet exist from a real run.
