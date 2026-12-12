# StarForge — Four Parallel Execution Prompts (reference copy)

> The operational, scaffold-aware prompts are in `prompts/`. This file is the original authored plan, kept for traceability. Where it says "create these files", the scaffold already contains them.


Team NINFINIX · SW-3 Exoplanet Signal Hunter · 12 h core build · companion to `StarForge_Revised_Plan.md`

**One main repo, three forks, zero shared files.** A owns the main repo (`upstream`). B, C and D fork it, work on branches in their own fork, and open pull requests into A's repo. Every file in the project has exactly one owner, the CI rejects a PR that touches anyone else's files, and the interfaces are frozen in `contracts.py` in the first hour. Nobody waits for anyone: each person codes against stubs that A drops in the bootstrap push.

---

## 0. Read this first (all four people)

### 0.1 Who owns what

| Owner | Role | Owns (edit only these) |
|---|---|---|
| **A** | Integrator | `starforge/__init__.py`, `contracts.py`, `pipeline.py`, `rank/`, `decide/`, `run_pipeline.py`, `run_case_study.py`, `configs/`, `fixtures/`, `tests/integration/`, `tests/rank/`, `README.md`, `requirements.txt`, `pytest.ini`, `AGENTS.md`, `CODEOWNERS`, `.github/`, `docs/` |
| **B** | Data and dashboard | `starforge/data/`, `dashboard/`, `tests/data/` |
| **C** | Detection and pair statistics | `starforge/detect/`, `starforge/pair/`, `tests/detect/`, `tests/pair/` |
| **D** | Vetting and validation | `starforge/vet/`, `starforge/validate/`, `tests/vet/`, `tests/validate/` |

Need a change in someone else's file? Write it in `NOTES.md` inside **your** folder, message the owner, and carry on against the frozen contract. For `contracts.py`: A makes a one-file PR within 10 minutes and everyone rebases at once. Do this at most once or twice.

### 0.2 Git commands (B, C, D)

    gh repo fork <A-user>/starforge --clone --remote    # origin = your fork, upstream = A's repo
    cd starforge && git fetch upstream
    git checkout -b <letter>/<topic> upstream/main       # e.g. c/detect-search

    # ... work with your AI tool, small commits ...

    git fetch upstream && git rebase upstream/main       # every time, before a PR
    pytest tests/<your folders>                          # must pass offline
    git diff --stat upstream/main                        # every path must be yours
    git push -u origin <letter>/<topic>
    gh pr create --repo <A-user>/starforge --base main --title "<letter>: <what>" --body "<what, how tested>"

    # after A merges (squash):
    git fetch upstream && git checkout -B main upstream/main && git checkout -b <letter>/<next-topic>

- **One PR about every hour**, 40 to 200 lines each. Small PRs merge in minutes and never conflict.
- **One AI tool per clone.** If you run a second tool, use `git worktree add ../wt-2 -b <letter>/<topic>-2` so two tools never write to the same folder.
- Never force-push anywhere except your own feature branch after a rebase. Never push to `upstream`.
- Merge order when several PRs are open: A's, then B's, C's, D's.

### 0.3 For A only: repository setup

    gh repo create <A-user>/starforge --public --clone     # public is simplest: nothing private goes in it
    # hour 0: push the bootstrap commit straight to main (the only direct push), then:
    #   Settings > Branches > protect main: require a PR, 1 approval, status checks "path-guard" and "tests",
    #   no force pushes, squash merging only, administrators may bypass (so A can merge A's own PRs)
    #   Settings > Actions > fork pull request workflows: require approval for first-time contributors
    #     (A must click "Approve and run" on each teammate's first PR)
    #   invite B, C, D as collaborators; put their GitHub logins into .github/owners.json
    #   Tell the team the repo URL. Private repos: confirm teammates can fork before the event.

### 0.4 Gates (A announces each in the group chat)

| Gate | Hour | Condition |
|---|---|---|
| G0 | 1 | Bootstrap merged. B, C, D each opened a first small PR. C knows whether the GP detector installs |
| G1 | 4 | `python run_pipeline.py` writes `results/candidates.json` for at least 5 real stars (fixture if the network fails). Dashboard renders it |
| G2 | 8 | `results/accuracy.json` and `results/null_table.parquet` exist from a real run. **If not, Layer 2 is cancelled** and C and D finish validation depth |
| G3 | 11 | Layer 2 has a result, an honest abstain, or is cut |
| Freeze | 12 | A tags `known-good-h12`. Demo runs from the tag. Hours 12 to 24 are recovery and rehearsal, no new features |

### 0.5 How to use the prompts

Open your own clone in your AI tool. Paste the **shared rules** (Appendix D, identical to `AGENTS.md`) into the tool's project rules or system-prompt field, then paste your role prompt below. OpenCode reads `AGENTS.md` from the repo root; for the other tools, check where project rules go. Give C the strongest model available: it is the most mathematical role. Before every commit run `git diff --stat` and undo anything outside your folders with `git checkout -- <path>`.

### 0.6 Facts every prompt relies on

- **Detector chain.** First choice: TLS 2.0 with simultaneous GP detrending (`from transitleastsquares import gp`, `gp.search(t, flux, flux_err)`), installed from the TLS GitHub repo with the commit SHA pinned. Fallback: wotan biweight flatten plus `transitleastsquares` 1.32 from PyPI. C decides at hour 1 and records the result in `starforge/detect/NOTES.md`.
- **Confidence score** = 1 − empirical false-alarm probability from a planet-free null, always with an interval. It is not the probability that a planet exists.
- **No black-box ML, no unmeasured numbers.** If a script did not print it, it does not appear in code, docs or slides.
- **Privacy.** No manuscript, private email or unpublished file goes into the repo.

---

## 1. PROMPT A — Integrator (contracts, ranking, pipeline, verdict, CI, docs)

```text
You are an AI coding agent working for A, the integrator of team NINFINIX's hackathon project "StarForge".
Follow AGENTS.md (you create it in step 1). You may edit ONLY the paths listed under YOU OWN.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter": a pipeline that cleans Kepler/K2 light
curves without erasing transits, finds repeating dips (TLS/BLS, no ML), vets each candidate for
false-positive signatures, ranks candidates with an empirical false-alarm confidence, reports accuracy on
stars with known answers, and shows raw / cleaned / folded views per candidate. Layer 2 audits pairs of
near-equal-period signals on one star (showcase: EPIC 212700926, K2). Total build time: 12 hours.

YOU OWN
starforge/__init__.py, starforge/contracts.py, starforge/pipeline.py, starforge/rank/, starforge/decide/,
run_pipeline.py, run_case_study.py, configs/, fixtures/, tests/integration/, tests/rank/, README.md,
requirements.txt, pytest.ini, AGENTS.md, CODEOWNERS, .github/, docs/
You do NOT own: starforge/data, detect, pair, vet, validate, dashboard (B, C, D). After the bootstrap
commit, never edit them. Put requests in docs/NOTES-A.md and message the owner.

HOUR 0-1  BOOTSTRAP (one direct push to main; the only time anyone pushes to main directly)
1. Create these files exactly as given in the plan's Appendix: starforge/contracts.py (Appendix A),
   .github/owners.json (B; fill in the real GitHub logins), .github/workflows/ci.yml (C), AGENTS.md (D),
   requirements.txt and pytest.ini (E), tests/integration/test_signatures.py (F). CODEOWNERS: "* @<A-login>".
   Add empty __init__.py in every package folder.
2. Write STUB modules in every other owner's folder, once, in this commit only. Each stub must have the
   exact signature from contracts.EXPECTED_PARAMS and return a schema-correct dummy:
     data.loader.load_star        -> LightCurve built from fixtures/synthetic_lc.npz
     data.clean.clean_lightcurve  -> CleanLC with flux_flat = flux_raw, trend = ones
     detect.search.available_detectors -> ["tls"];  search_candidates -> SearchResult with two hard-coded Candidates
     vet.flags.vet_candidate      -> same Candidate with every flag {"flag": False, "severity": "soft", "value": None,
                                      "threshold": None, "note": "stub"}
     validate.* and pair.* and dashboard/app.py -> minimal dummies of the right type
   Do not write real logic in stubs.
3. fixtures/make_fixtures.py (seeded, reproducible) writes:
     fixtures/synthetic_lc.npz   ~3500 points, 29.4-min cadence, correlated noise plus ONE planet: P=5.0 d,
                                 depth 0.003, duration 0.12 d
     fixtures/synthetic_pair.npz two signals: P=9.4883 and 9.4835 d, depths 0.002 and 0.0015, phase offset ~175 deg
     fixtures/synthetic_eb.npz   primary plus secondary eclipse at phase 0.5, odd/even depth difference
     fixtures/truth.json         the injected parameters of all three
     fixtures/stub_results/      candidates.json (3 candidates, one per tier), accuracy.json, pair_summary.json,
                                 stars/<slug>.npz  -- B builds the dashboard from these on day one
   Arrays in the .npz files: time, flux, flux_err.
4. starforge/pipeline.py: process_star(lc, cfg, null_sde=None) -> StarResult. Steps: clean_lightcurve ->
   search_candidates -> if detector_used is not "tls_gp": clean_lightcurve again with protect=candidates and search
   again (second pass) -> vet_candidate on each -> score_and_rank. Record runtime_s.
5. run_pipeline.py CLI: --stars FILE --mission kepler|k2 --out results --detector auto --n-jobs N [--author X]
   [--null results/null_table.parquet] [--offline]. For every star: load_star, process_star, write
   results/stars/<slugify(id)>.npz (time, flux_raw, flux_flat, trend, flux_err, periods, power,
    time_in, flux_in, stage, n_quality, n_nan, n_clipped) and gather all
   candidates into results/candidates.json (list of to_jsonable(Candidate)), globally re-ranked by tier, then
   false-alarm probability ascending, then SDE descending. A star that fails is logged and skipped, never fatal.
6. configs/smoke.txt: five Kepler hot-Jupiter hosts, one id per line (VERIFY each on MAST before relying on it):
   KIC 11904151, KIC 6922244, KIC 8191672, KIC 5780885, KIC 10874614.
7. Verify: pytest passes; python run_pipeline.py --stars configs/smoke.txt --offline runs end to end on stubs.
   Commit, push to main. Then do the repo settings from the shared checklist (branch protection, invites).
   Post the repo URL. After this, ALL your changes go through pull requests like everyone else's.

HOUR 1-3  starforge/rank/score.py (+ tests/rank/)
  empirical_fap(sde, null_sde) -> (1 + #{null >= sde}) / (1 + len(null)).
  fap_interval(sde, null_sde, alpha=0.05) -> Clopper-Pearson interval on the count (scipy.stats.beta). When no
     null run reaches sde, the upper bound is what you display ("fap < 1/(N+1)"), never zero.
  score_and_rank(cands, null_sde) -> list[Candidate]: set fap, confidence = 1 - fap; add the "harmonic" flag
     (soft; period within 1% of 0.5x, 2x or 3x another candidate on the same star); tier = "likely_fp" if any
     flag with flag=True and severity="hard", else "warning" if any soft flag is True, else "candidate";
     sort by tier order, then fap ascending, then SDE descending; set rank 1..k. If null_sde is None or empty,
     leave fap and confidence as NaN and say so in notes.
  Tests: ties, empty null, all-flagged, tier ordering, monotonic fap.
  Also in this window: tests/integration/test_signatures.py and a stub end-to-end test.

HOUR 3-5  Integration. Replace stubs by real modules as PRs merge (you just run the pipeline; you do not edit
  their code). Fix YOUR side of any mismatch; if the other side is wrong, file it in NOTES and message the owner.
  Gate G1 at hour 4: 5 real stars through run_pipeline.py.

HOUR 5-9  CALIBRATE AND DECIDE
  1. Run D's validation CLI (python -m starforge.validate.run_validation) to build results/null_table.parquet;
     re-run run_pipeline.py with --null. Record wall-clock time per star in docs/RUNTIME.md (measured only).
  2. starforge/decide/verdict.py: decide(profile, controls, target_snr) -> Verdict.
       controls: DataFrame with columns kind ("null"|"alt"), split ("calibration"|"test"), dP_true, snr, lam,
       dP_hat, signal_lost, seed. profile: DataFrame with dP, loglike, signal_lost.
       lam_obs = 2*(max loglike - loglike at dP=0).
       threshold = 99th percentile of lam over null + calibration rows (ignore signal_lost rows).
       p_value = (1 + #{null+test with lam >= lam_obs}) / (1 + #null+test).
       power = fraction of alt + test rows (snr within +/-25% of target_snr, else all) with lam >= threshold.
       label: "abstain" if power < 0.8 or fewer than 100 null rows; "differential_supported" if p_value <= 0.01
       and power >= 0.8; "not_supported" if p_value > 0.05 and power >= 0.8; otherwise "abstain".
       Put counts and intervals in Verdict.notes. Include "sensitivity" in notes only if the caller supplies it; if
       it shows variants disagreeing, label "fragile". These rules are fixed BEFORE looking at the target.
  3. run_case_study.py --star "EPIC 212700926" --mission k2 --author EVEREST: load, run Layer 1, take the two
     candidates with near-equal periods (if Layer 1 does not recover both, search again with period_min=9.3,
     period_max=9.7, n_max=2 and say so in the output); S0 power check via pair.power; run_pair_controls with
     validate.pair_controls.make_pair_specs; decide; write results/pair_summary.json,
     pair_profile.parquet, pair_controls.parquet.
  Gate G2 at hour 8: tell the team whether accuracy.json exists. If not, cancel Layer 2.

HOUR 9-12  README.md (what it is, install, exact run commands, what we claim and do not claim, measured results
  only), docs/DEMO.md (a 5-minute script and a backup plan), final integration, pytest green on main.
  Hour 12: git tag known-good-h12. Demo from the tag.

MERGE DUTIES: review PRs in order A, B, C, D. For each, check only: (1) path-guard green, (2) tests green,
(3) no signature or contract change. Post a one-line status in the group chat after every merge:
"main: green, e2e OK" or "main: red, <cause>, owner <letter>". If main is red, nobody else merges until it is green.

DONE WHEN: pytest is green on main; run_pipeline.py and run_case_study.py run from a clean clone using only
the README; results/ holds candidates.json, accuracy.json, null_table.parquet and pair_summary.json from real runs.
```

---

## 2. PROMPT B — Data, cleaning and dashboard

```text
You are an AI coding agent working for B on team NINFINIX's hackathon project "StarForge". Follow AGENTS.md.
You may edit ONLY: starforge/data/, dashboard/, tests/data/. Work in your fork on branches named b/<topic>,
and open pull requests into the upstream repository (see the git commands in the plan). Open a first small PR
within 30 minutes of getting the repo.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter": clean Kepler/K2 light curves without
erasing transits, find repeating dips, vet and rank candidates with a calibrated confidence, report accuracy,
and show raw / cleaned / folded views per candidate. 12 hours total. Read starforge/contracts.py first.
Everything you write is checked against the frozen signatures there.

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
       results/stars/<slug>.npz  time, flux_raw, flux_flat, trend, flux_err, periods, power,
                              time_in, flux_in, stage, n_quality, n_nan, n_clipped  (slug = contracts.slugify)
                              stage: 0 used, 1 quality/NaN dropped, 2 clipped positive outlier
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
  H0-1   set up env, fork, first PR (a tiny test or the loader skeleton); build the dashboard shell on stub_results
  H1-2   loader + cache + tests -> PR
  H2-4   clean + protect + tests -> PR; print measured seconds per star so A can size the run
  H4-8   dashboard pages 1-2 on stub results, then on real results as they appear -> PRs
  H8-11  accuracy and case-study pages; polish; make sure nothing crashes on missing files
  H11-12 bug fixes only. No new features after hour 11.

WHEN BLOCKED: write it in starforge/data/NOTES.md, tell A, and continue against the stubs.
DONE WHEN: pytest tests/data passes offline; the dashboard renders both stub and real results with no crash.
```

---

## 3. PROMPT C — Detection and pair statistics

```text
You are an AI coding agent working for C on team NINFINIX's hackathon project "StarForge". Follow AGENTS.md.
You may edit ONLY: starforge/detect/, starforge/pair/, tests/detect/, tests/pair/. Work in your fork on branches named
c/<topic> and open pull requests into the upstream repository. Open a first small PR within 30 minutes of getting
the repo. Read starforge/contracts.py first; the signatures there are frozen and checked by a CI test.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter" (see the plan). You own the detector (Layer 1)
and the paired-signal statistics (Layer 2). 12 hours total. Layer 1 comes first and is the priority until hour 5.

HOUR 0-1  DETECTOR INSTALL GATE (report the result to A by minute 60)
  Try: pip install git+https://github.com/hippke/tls  (then pin the exact commit SHA you installed into
  starforge/detect/NOTES.md). Check: from transitleastsquares import gp; run gp.search(t, flux, flux_err) on
  fixtures/synthetic_lc.npz and time it (first call includes numba compilation; time a second call too). Record in
  NOTES.md: SHA, field names on the result object (inspect it; do not guess), time of the second call, pass/fail.
  If it fails or takes more than about ten minutes on the fixture: reinstall transitleastsquares==1.32 and use the
  fallback path. Both paths are complete answers.

1) starforge/detect/search.py
   available_detectors() -> list[str]: subset of ["tls_gp", "tls", "bls"] that import successfully.
   search_candidates(clean, detector="auto", n_max=3, period_min=0.5, period_max=None, sde_min=7.0, n_jobs=1)
       -> SearchResult
   - detector="auto": tls_gp if available, else tls. "tls_gp" runs on clean.flux_raw (the GP models the variability).
     "tls" and "bls" run on clean.flux_flat. "bls" uses astropy BoxLeastSquares and a simple SDE-like normalisation
     (peak minus median over standard deviation of the spectrum); document the difference from TLS SDE.
   - period_max=None -> min(40, time span / 3), so every found candidate has at least three transits possible.
   - Loop: find the best peak, build a Candidate, then mask that candidate's in-transit points and search again, until
     SDE < sde_min or n_max candidates are found. For TLS use transitleastsquares.transit_mask(time, period,
     2*duration, T0). For the GP detector, deleting masked points is fine (irregular sampling is handled).
   - Candidate fields: period, period_err (use the detector's uncertainty if provided, else NaN), t0, duration (days),
     depth AS A POSITIVE FRACTION (TLS may report the flux level at the bottom, e.g. 0.998; convert to 0.002 and
     unit-test it against an injected transit), snr, sde, n_transits (count distinct epochs with at least one point
     inside the transit window; write count_transits() and test it), detector name. Leave flags empty.
   - SearchResult.periods and .power are the FIRST pass spectrum. Record runtime_s with time.perf_counter.
   - n_jobs maps to the detector's thread option. Never print progress bars. Return an empty candidate list (not an
     exception) when nothing passes sde_min.
   Tests (offline): fixtures/synthetic_lc.npz recovers P=5.0 within 1%; a pure-noise curve returns few or no
   candidates; two injected planets are both found; depth conversion; count_transits with gaps.

2) Layer 2, starforge/pair/  (start AFTER Layer 1 search tests pass, about hour 4-5; A cancels it at gate G2 if Layer 1
   validation is not done)
   power.py
     expected_sigma_dP(n_events1, n_events2, sigma_t1, sigma_t2) -> float. For N consecutive events a linear
       ephemeris fit gives sigma_P = sigma_t / sqrt(S), S = N (N^2 - 1) / 12. Return sqrt(sigma_P1^2 + sigma_P2^2).
       N < 2 -> NaN.
     required_timing_precision(n_events1, n_events2, delta_P, z_target=5.0) -> float (days). With equal timing error
       sigma_t on both: sigma_t = |delta_P| / (z_target * sqrt(1/S1 + 1/S2)). State the assumptions in the docstring.
   noise.py
     fit_noise(clean, masks, kernel="matern32") -> NoiseModel (class from contracts). Use celerite2:
       kernels "matern32" (Matern32Term plus a jitter term) and "sho" (SHOTerm plus jitter). Fit hyperparameters by
       maximum marginal likelihood with scipy.optimize (L-BFGS-B on log parameters, bounded, seeded start) using only
       points OUTSIDE the in-transit windows of the candidates in masks; then build the final GP on ALL points with
       those hyperparameters. solve(v) must return C^-1 v (celerite2 apply_inverse; check the installed API), logdet is
       log|C|. whiten() may raise NotImplementedError. Time one solve on 3500 points and print it; assume nothing.
       Use clean.flux_raw minus 1 as the data.
   joint.py
     make_template(time, period, t0, duration, exposure_days=0.0204) -> ndarray: a unit-peak positive dip shape
       s in [0, 1] built with batman: small rp (for example 0.05), a/R* from duration for a central circular transit,
       a_rs = (1 + rp) / sin(pi * duration / period); quadratic limb darkening (0.4, 0.25); supersample_factor=7 and
       exp_time=exposure_days so the shape is integrated over the 29.4-minute exposure; then s = (1 - f) / (1 - min f).
     fit_joint(clean, noise, s1, s2, hypothesis, exposure_days=0.0204) -> FitResult
       Model y = mu + d1*(-s1) + d2*(-s2) + GP + noise, with the GP integrated out (covariance C from noise).
       Design matrix X = [1, -t1, -t2]; solve the generalised least squares X^T C^-1 X beta = X^T C^-1 y using
       noise.solve. Constrain d1, d2 >= 0 by enumerating the four active sets (both free, d1 = 0, d2 = 0, both 0),
       solving each exactly and keeping the feasible one with the highest log-likelihood
       -0.5 r^T C^-1 r - 0.5 logdet - 0.5 N log(2 pi). signal_lost = True if either depth is 0 at the optimum.
       hypothesis "common": one shared period P, free T1, T2; "diff": free P1, P2, T1, T2. Optimise the nonlinear
       parameters on a local grid around the candidates, then refine with scipy; epoch step max(cadence/4, duration/10).
       Deterministic (seeded) results.
     profile_dP(clean, noise, s1, s2, dP_grid, exposure_days=0.0204) -> DataFrame
       Columns dP, loglike, signal_lost, params_json. Parametrise P1 = Pm + dP/2, P2 = Pm - dP/2; for each dP maximise
       over Pm, T1, T2 (depths solved in closed form).
     pair_lambda(lc, s1, s2, cfg) -> PairResult: clean the raw light curve with protect=[s1, s2] (call
       starforge.data.clean.clean_lightcurve), fit_noise, profile over a grid from cfg.dP_grid_halfwidth and
       cfg.dP_grid_n, lam = 2 * (max loglike - loglike at dP = 0), dP_hat = argmax, signal_lost = flag at the optimum,
       runtime_s. This is the single entry point D calls in the injection controls, so it must be robust: never
       raise on a bad fit; return lam = 0 with signal_lost = True.
   Tests: on fixtures/synthetic_pair.npz (or synthetic_lc plus an injected pair) the power functions match hand
   calculations; a shared-period pair gives lam near zero compared with an offset pair; templates are exposure-
   integrated (a smoothed edge); depths are never negative; runtimes are printed, not asserted.
   Pitfalls to document, not hide: a single negative outlier can fake a long-period peak (the vetting flag
   "single_event" covers it); the GP hyperparameters are fitted with candidates masked, so test the effect of
   leaving them unmasked once if time allows; lam must be calibrated by injections, never read from a chi-squared table.

TIMELINE
  H0-1   install gate; first PR (NOTES.md with the gate result plus a trivial test)
  H1-3   search.py with TLS fallback path and tests -> PR; add the GP path if the gate passed -> PR
  H3-5   multi-candidate loop, edge cases, tests -> PR. G1 (hour 4): A runs real stars through your code.
  H5-8   noise.py, joint.py (Layer 2), tests -> PRs
  H8-11  profile_dP, pair_lambda, power.py; hand a working pair_lambda to D by hour 9 for the controls
  H11-12 bug fixes only.

WHEN BLOCKED: starforge/detect/NOTES.md, tell A, continue against the stubs.
DONE WHEN: pytest tests/detect tests/pair passes offline; search_candidates recovers the fixture planet;
pair_lambda returns a PairResult on a real light curve without raising.
```

---

## 4. PROMPT D — Vetting and validation

```text
You are an AI coding agent working for D on team NINFINIX's hackathon project "StarForge". Follow AGENTS.md.
You may edit ONLY: starforge/vet/, starforge/validate/, tests/vet/, tests/validate/. Work in your fork on branches
named d/<topic> and open pull requests into the upstream repository. Open a first small PR within 30 minutes of
getting the repo. Read starforge/contracts.py first; the signatures there are frozen and checked by a CI test.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter" (see the plan). You own false-positive vetting
and the accuracy and calibration harness. Accuracy on stars with known results is an explicit SW-3 deliverable.
12 hours total.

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
```

---

## Appendix A — `starforge/contracts.py` (A pastes exactly)

```python
"""StarForge contracts. OWNER: A. Frozen after the bootstrap push.
Change only through a one-file PR by A, merged within 10 minutes; everyone rebases at once.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Optional

import numpy as np

# --------------------------------------------------------------------------- data
@dataclass
class LightCurve:
    star_id: str                  # "KIC 11904151", "EPIC 212700926", "TIC 261136679"
    mission: str                  # "kepler" | "k2" | "tess"
    time: np.ndarray              # days, float64, ascending, finite
    flux: np.ndarray              # median-normalised (median == 1)
    flux_err: np.ndarray          # same normalisation, > 0
    meta: dict = field(default_factory=dict)  # product, author, cadence_days, download_date


@dataclass
class CleanLC:
    star_id: str
    time: np.ndarray
    flux_raw: np.ndarray          # normalised, flares clipped, NOT flattened (input for the GP detector)
    flux_flat: np.ndarray         # flux_raw / trend (input for BLS / TLS 1.32)
    flux_err: np.ndarray
    trend: np.ndarray             # multiplicative baseline
    n_removed: dict = field(default_factory=dict)  # {"quality": int, "nan": int, "positive_outliers": int}
    meta: dict = field(default_factory=dict)


# --------------------------------------------------------------------------- candidates
FLAG_NAMES = ("odd_even", "secondary", "v_shape", "duration", "snr_low",
              "single_event", "few_transits", "harmonic")
TIERS = ("candidate", "warning", "likely_fp")

# Every entry of Candidate.flags has this shape (written by D, read by A and B).
# D writes every flag except "harmonic", which needs the whole candidate list and is added by A in score_and_rank.
#   {"flag": bool, "severity": "hard" | "soft", "value": float | None,
#    "threshold": float | None, "note": str}
# A flag that could not be evaluated has "flag": False and note "not evaluated".


@dataclass
class Candidate:
    star_id: str
    period: float = float("nan")          # days
    period_err: float = float("nan")
    t0: float = float("nan")              # mid-transit, same time system as the light curve
    duration: float = float("nan")        # days
    depth: float = float("nan")           # fractional, 0.001 = 1000 ppm
    snr: float = float("nan")
    sde: float = float("nan")
    n_transits: int = 0
    detector: str = ""                    # "tls_gp" | "tls" | "bls"
    flags: dict = field(default_factory=dict)
    fap: float = float("nan")             # empirical false-alarm probability, set by A
    confidence: float = float("nan")      # 1 - fap, set by A
    tier: str = ""                        # one of TIERS, set by A
    rank: int = 0                         # 1 = best, set by A
    notes: str = ""


@dataclass
class SearchResult:
    candidates: list                      # list[Candidate], flags empty
    periods: np.ndarray                   # periodogram of the first pass
    power: np.ndarray                     # SDE spectrum of the first pass
    detector_used: str
    runtime_s: float = 0.0


@dataclass
class Config:
    detector: str = "auto"                # "auto" | "tls_gp" | "tls" | "bls"
    window_days: float = 1.0
    clip_sigma: float = 4.0
    period_min: float = 0.5
    period_max: Optional[float] = None    # None -> min(40, span / 3)
    n_max: int = 3
    sde_min: float = 7.0
    far: float = 0.01
    n_jobs: int = 1


@dataclass
class StarResult:
    star_id: str
    clean: CleanLC
    search: SearchResult
    candidates: list                      # vetted, scored, ranked list[Candidate]
    runtime_s: float = 0.0


PipelineFn = Callable[[LightCurve], StarResult]


# --------------------------------------------------------------------------- layer 2 (pair audit)
@dataclass
class PairConfig:
    kernel: str = "matern32"              # "matern32" | "sho"
    exposure_days: float = 0.0204         # 29.4 min long cadence
    dP_grid_halfwidth: float = 0.02       # days
    dP_grid_n: int = 41


@dataclass
class FitResult:
    hypothesis: str                       # "common" | "diff"
    params: dict
    depths: np.ndarray                    # shape (2,), constrained >= 0
    depth_cov: np.ndarray                 # shape (2, 2)
    loglike: float
    signal_lost: bool = False             # a depth went to zero


@dataclass
class PairResult:
    lam: float                            # Lambda = 2 * (max loglike over dP - loglike at dP = 0)
    dP_hat: float
    signal_lost: bool
    runtime_s: float = 0.0


@dataclass
class Verdict:
    label: str                            # "differential_supported" | "not_supported" | "fragile" | "abstain"
    lam: float
    p_value: float
    power: float
    notes: dict = field(default_factory=dict)


class NoiseModel:
    """Implemented by C in starforge/pair/noise.py. Duck-typed interface.
    solve() is required and is all the fit needs (s^T C^-1 y = s . solve(y)); whiten() is optional."""
    kernel: str
    hyperparams: dict
    logdet: float

    def whiten(self, v: np.ndarray) -> np.ndarray:  # optional: L^-1 v with C = L L^T
        raise NotImplementedError

    def solve(self, v: np.ndarray) -> np.ndarray:   # C^-1 v
        raise NotImplementedError


# --------------------------------------------------------------------------- helpers
def slugify(star_id: str) -> str:
    """"KIC 11904151" -> "kic_11904151". Used for cache and results file names by everyone."""
    return "".join(ch.lower() if ch.isalnum() else "_" for ch in star_id).strip("_")


def to_jsonable(obj: Any) -> Any:
    """Make dataclasses / numpy values JSON-serialisable (used by A when writing results)."""
    if hasattr(obj, "__dataclass_fields__"):
        return {k: to_jsonable(getattr(obj, k)) for k in obj.__dataclass_fields__}
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, float) and obj != obj:
        return None
    return obj


# --------------------------------------------------------------------------- frozen signatures
# "module:function" -> leading parameter names, in order. A's tests/integration/test_signatures.py checks these.
EXPECTED_PARAMS = {
    "starforge.data.loader:load_star": ["star_id", "mission", "cache_dir", "author", "offline", "max_points"],
    "starforge.data.clean:clean_lightcurve": ["lc", "window_days", "protect", "clip_sigma"],
    "starforge.detect.search:available_detectors": [],
    "starforge.detect.search:search_candidates": ["clean", "detector", "n_max", "period_min", "period_max", "sde_min", "n_jobs"],
    "starforge.vet.flags:vet_candidate": ["clean", "cand"],
    "starforge.rank.score:empirical_fap": ["sde", "null_sde"],
    "starforge.rank.score:fap_interval": ["sde", "null_sde", "alpha"],
    "starforge.rank.score:score_and_rank": ["cands", "null_sde"],
    "starforge.pipeline:process_star": ["lc", "cfg", "null_sde"],
    "starforge.validate.truth:build_truth_set": ["n_planets", "n_eb", "n_quiet", "seed", "cache_dir", "offline"],
    "starforge.validate.inject:inject_transit": ["lc", "period", "t0", "depth", "duration", "exposure_days"],
    "starforge.validate.inject:inject_pair": ["lc", "period1", "t01", "depth1", "duration1", "period2", "t02", "depth2", "duration2", "exposure_days"],
    "starforge.validate.null:invert_flux": ["lc"],
    "starforge.validate.null:build_null_table": ["star_ids", "mission", "pipeline_fn", "mode", "cache_dir", "n_jobs"],
    "starforge.validate.metrics:clopper_pearson": ["k", "n", "alpha"],
    "starforge.validate.metrics:is_recovered": ["cand_period", "true_period", "duration", "t_span"],
    "starforge.validate.metrics:evaluate_accuracy": ["truth", "results_by_star", "null_sde", "far"],
    "starforge.validate.metrics:injection_recovery": ["star_ids", "mission", "grid", "pipeline_fn", "n_per_cell", "seed", "n_jobs", "cache_dir"],
    "starforge.validate.pair_controls:run_pair_controls": ["base_star_ids", "mission", "specs", "pair_fn", "n_jobs", "cache_dir"],
    "starforge.validate.pair_controls:make_pair_specs": ["n_null", "n_alt", "dP_alt", "period1", "duration1", "duration2", "depth1", "depth2", "seed"],
    "starforge.pair.noise:fit_noise": ["clean", "masks", "kernel"],
    "starforge.pair.joint:make_template": ["time", "period", "t0", "duration", "exposure_days"],
    "starforge.pair.joint:fit_joint": ["clean", "noise", "s1", "s2", "hypothesis", "exposure_days"],
    "starforge.pair.joint:profile_dP": ["clean", "noise", "s1", "s2", "dP_grid", "exposure_days"],
    "starforge.pair.joint:pair_lambda": ["lc", "s1", "s2", "cfg"],
    "starforge.pair.power:expected_sigma_dP": ["n_events1", "n_events2", "sigma_t1", "sigma_t2"],
    "starforge.pair.power:required_timing_precision": ["n_events1", "n_events2", "delta_P", "z_target"],
    "starforge.decide.verdict:decide": ["profile", "controls", "target_snr"],
}
```

## Appendix B — `.github/owners.json` (A fills in the real GitHub logins)

```json
{
  "A": {"github": "REPLACE_A", "paths": ["starforge/__init__.py", "starforge/contracts.py", "starforge/pipeline.py", "starforge/rank/", "starforge/decide/", "run_pipeline.py", "run_case_study.py", "configs/", "fixtures/", "tests/integration/", "tests/rank/", "README.md", "requirements.txt", "pytest.ini", "AGENTS.md", "CODEOWNERS", ".github/", "docs/"]},
  "B": {"github": "REPLACE_B", "paths": ["starforge/data/", "dashboard/", "tests/data/"]},
  "C": {"github": "REPLACE_C", "paths": ["starforge/detect/", "starforge/pair/", "tests/detect/", "tests/pair/"]},
  "D": {"github": "REPLACE_D", "paths": ["starforge/vet/", "starforge/validate/", "tests/vet/", "tests/validate/"]}
}
```

## Appendix C — `.github/workflows/ci.yml`

The guard reads the ownership table from the **base** commit, so a PR cannot grant itself extra paths. Changes under `.github/` are A's alone, and A reads them.

```yaml
name: ci
on: pull_request

jobs:
  path-guard:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - name: Fail if the PR touches files outside the author's paths
        env:
          AUTHOR: ${{ github.event.pull_request.user.login }}
          BASE: ${{ github.event.pull_request.base.sha }}
        run: |
          python3 - <<'PY'
          import json, os, subprocess, sys
          # read the ownership table from the BASE commit, so a PR cannot grant itself paths
          owners = json.loads(subprocess.check_output(
              ["git", "show", os.environ["BASE"] + ":.github/owners.json"], text=True))
          author = os.environ["AUTHOR"]
          mine = next((v["paths"] for v in owners.values() if v["github"] == author), None)
          if mine is None:
              sys.exit(f"{author} is not listed in .github/owners.json")
          files = subprocess.check_output(
              ["git", "diff", "--name-only", os.environ["BASE"] + "...HEAD"], text=True).split()
          bad = [f for f in files if not any(f == p or f.startswith(p) for p in mine)]
          if bad:
              sys.exit("Outside your ownership:\n" + "\n".join(bad))
          print("OK:", len(files), "files, all inside", mine)
          PY

  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: pip
      - run: pip install -r requirements.txt
      - run: pytest -q
```

## Appendix D — `AGENTS.md` (paste into every AI tool's project rules)

```markdown
# Rules for any AI coding agent in this repo

You work for ONE human owner (named in your prompt). Obey strictly:

1. Edit ONLY files inside the owner's paths (see .github/owners.json). Never touch other
   folders, even to fix an obvious bug. Write the issue in NOTES.md inside your own folder
   and tell the human.
2. NEVER change dataclasses or function signatures in starforge/contracts.py. Implement
   the signatures exactly, with the same parameter names and order.
3. Do not add dependencies. Use only what is in requirements.txt.
4. No black-box ML and no LLM calls in any scientific decision. Plain numpy, scipy,
   celerite2, astropy, wotan, transitleastsquares, batman only.
5. Do not rename, move, or reformat files you do not own. No repo-wide formatters or refactors.
6. Every function you write gets a test in your own tests/ folder. Tests must run offline
   on fixtures/synthetic_lc.npz. Anything needing the network is marked
   @pytest.mark.network (skipped in CI).
7. Small commits, small PRs (aim for one per hour). Before a PR: git fetch upstream,
   git rebase upstream/main, pytest on your folder, git diff --stat upstream/main
   and confirm every path is yours.
8. Never write performance or accuracy numbers into code, docs or comments unless a
   script in the repo measured them. Print measured values only.
9. Never add any manuscript, private email, or file you were not given to the repo.
10. Read starforge/contracts.py and your prompt first.
```

## Appendix E — `requirements.txt` and `pytest.ini`

```text
numpy
scipy
pandas
pyarrow
pyyaml
astropy
lightkurve
wotan
transitleastsquares==1.32
celerite2
batman-package
numba
joblib
matplotlib
plotly
streamlit
pytest
astroquery
```

```ini
[pytest]
addopts = -m "not network" -q
markers =
    network: needs internet access (skipped in CI)
```

If the TLS GitHub install works at hour 1, C records the commit SHA and A changes the `transitleastsquares` line in `requirements.txt` to `transitleastsquares @ git+https://github.com/hippke/tls@<SHA>` in one small PR.

## Appendix F — `tests/integration/test_signatures.py`

```python
import importlib
import inspect

import pytest

from starforge.contracts import EXPECTED_PARAMS


@pytest.mark.parametrize("key", sorted(EXPECTED_PARAMS))
def test_signature(key):
    mod_name, fn_name = key.split(":")
    fn = getattr(importlib.import_module(mod_name), fn_name)
    got = list(inspect.signature(fn).parameters)
    want = EXPECTED_PARAMS[key]
    assert got[: len(want)] == want, f"{key}: expected {want}, got {got}"
```

## Appendix G — what CI guarantees

- A PR that touches a file outside its author's paths fails `path-guard`.
- A PR that changes a function name or parameter order against `contracts.EXPECTED_PARAMS` fails `tests`.
- Tests never use the network. Anything online is marked `network` and skipped.
- The guard script was tested against five cases: own paths pass, someone else's path fails, an unknown author fails, A may edit `.github/`, and a PR that rewrites `owners.json` to grant itself paths fails.
