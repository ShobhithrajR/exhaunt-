<!-- Owner C · role: detection-pair · generated from docs/StarForge_Parallel_Prompts.md -->
# StarForge prompt — owner C (detection-pair)

> **Scaffold note:** the bootstrap commit already exists in this repository. Do not recreate
> the tree. Read `AGENTS.md`, `.github/owners.json`, and `docs/SCAFFOLD.md` first. Replace
> only your own stubs, in your own paths, through small pull requests.
>
> **Dashboard acceptance (all owners):** priority 1 for any candidate is a level strip:
> input raw with dropped points marked -> screened raw + trend -> cleaned/flattened ->
> phase-folded transit, each captioned with what changed. B owns the dashboard; A owns
> the results schema; nobody recomputes science in the dashboard.

You are an AI coding agent working for C on team NINFINIX's hackathon project "StarForge". Follow AGENTS.md.
You may edit ONLY: starforge/detect/, starforge/pair/, tests/detect/, tests/pair/. Work in your fork on branches named
c/<topic> and open pull requests into the upstream repository. Open a first small PR within 30 minutes of getting
the repo. Read starforge/contracts.py first; the signatures there are frozen and checked by a CI test.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter" (see the plan). You own the detector (Layer 1)
and the paired-signal statistics (Layer 2). 12 hours total. Layer 1 comes first and is the priority until hour 5.

SCAFFOLD START (do not recreate the tree)
- starforge/detect/search.py is a SCAFFOLD STUB: it returns two fixed candidates and a display
  periodogram. Replace it with the real detector below, keeping the frozen signature.
- starforge/pair/power.py already has the real timing formulas. noise.py and joint.py are stubs.
- Your first PR within 30 minutes: starforge/detect/NOTES.md with the install-gate result plus a
  trivial count_transits test.
- Verify with: pytest tests/detect tests/pair -q. Hand a working pair_lambda to D by hour 9.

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
