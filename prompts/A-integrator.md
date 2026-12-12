<!-- Owner A · role: integrator · generated from docs/StarForge_Parallel_Prompts.md -->
# StarForge prompt — owner A (integrator)

> **Scaffold note:** the bootstrap commit already exists in this repository. Do not recreate
> the tree. Read `AGENTS.md`, `.github/owners.json`, and `docs/SCAFFOLD.md` first. Replace
> only your own stubs, in your own paths, through small pull requests.
>
> **Dashboard acceptance (all owners):** priority 1 for any candidate is a level strip:
> input raw with dropped points marked -> screened raw + trend -> cleaned/flattened ->
> phase-folded transit, each captioned with what changed. B owns the dashboard; A owns
> the results schema; nobody recomputes science in the dashboard.

You are an AI coding agent working for A, the integrator of team NINFINIX's hackathon project "StarForge".
Follow AGENTS.md (already in the repository). You may edit ONLY the paths listed under YOU OWN.

PROJECT
StarForge answers hackathon problem SW-3 "Exoplanet Signal Hunter": a pipeline that cleans Kepler/K2 light
curves without erasing transits, finds repeating dips (TLS/BLS, no ML), vets each candidate for
false-positive signatures, ranks candidates with an empirical false-alarm confidence, reports accuracy on
stars with known answers, and shows raw / cleaned / folded views per candidate. Layer 2 audits pairs of
near-equal-period signals on one star (showcase: EPIC 212700926, K2). Total build time: 12 hours.

YOU OWN
starforge/__init__.py, starforge/contracts.py, starforge/pipeline.py, starforge/rank/, starforge/decide/,
run_pipeline.py, run_case_study.py, configs/, fixtures/, tests/integration/, tests/rank/, README.md,
requirements.txt, pytest.ini, AGENTS.md, CODEOWNERS, .gitignore, .github/, docs/, prompts/
You do NOT own: starforge/data, detect, pair, vet, validate, dashboard (B, C, D). After the bootstrap
commit, never edit them. Put requests in docs/NOTES-A.md and message the owner.

HOUR 0-1  SHARE THE SCAFFOLD (one direct push to main; the only time anyone pushes to main directly)
The bootstrap tree already exists and is verified. Do not recreate it. The files listed in the original
plan's appendices are present: contracts.py, stubs for every owner, fixtures, tests, dashboard shell, CI,
README, prompts. Your job in this hour:
1. Replace REPLACE_A, REPLACE_B, REPLACE_C, REPLACE_D in .github/owners.json AND CODEOWNERS with the
   real GitHub logins. The path guard cannot work until this is done.
2. Verify locally: pytest -q passes; python run_pipeline.py --stars configs/smoke.txt --mission kepler
   --offline writes results/candidates.json; streamlit run dashboard/app.py renders the stub results.
3. git init, git add ., commit "bootstrap: StarForge scaffold with frozen contracts and dashboard",
   git branch -M main, create the public repo, push main.
4. Protect main: require a PR, 1 approval, status checks path-guard and tests, no force pushes,
   squash merging only, administrators may bypass (so you can merge your own PRs).
   Settings > Actions > fork pull request workflows: require approval for first-time contributors.
   Invite B, C, D and post the repo URL.
5. Gate G0 is real only when B, C and D have each opened a first small PR. Approve and run their first
   workflow, then review in merge order A, B, C, D.
6. After this, ALL your changes go through pull requests like everyone else's. Never push to main again.

HOUR 1-3  RANK REVIEW (the scaffold already has a working score.py and tests)
  Keep the frozen signatures. Review and extend only if a test is missing:
  empirical_fap(sde, null_sde) -> (1 + #{null >= sde}) / (1 + len(null)).
  fap_interval(sde, null_sde, alpha=0.05) -> Clopper-Pearson interval on the empirical tail probability
     P(null >= sde). When no null run reaches sde, the upper bound is displayed ("fap < upper"), never zero.
  score_and_rank(cands, null_sde) -> list[Candidate]: set fap, confidence = 1 - fap, fap_lo/fap_hi for the
     dashboard interval; add the "harmonic" flag (soft; period within 1% of 0.5x, 2x or 3x another candidate
     on the same star); tier = "likely_fp" if any flag with flag=True and severity="hard", else "warning" if
     any soft flag is True, else "candidate"; sort by tier order, then fap ascending, then SDE descending;
     set rank 1..k. If null_sde is None or empty, leave fap/confidence/interval as NaN and say so in notes.
  Tests: ties, empty null, all-flagged, tier ordering, monotonic fap, interval with zero null exceedances.
  Also in this window: keep tests/integration/test_signatures.py green and extend the stub end-to-end test.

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

HOUR 9-12  Update the scaffold README.md with measured results and exact commands; verify docs/DEMO.md
  (a 5-minute script and a backup plan), final integration, pytest green on main.
  Hour 12: git tag known-good-h12. Demo from the tag.

MERGE DUTIES: review PRs in order A, B, C, D. For each, check only: (1) path-guard green, (2) tests green,
(3) no signature or contract change. Post a one-line status in the group chat after every merge:
"main: green, e2e OK" or "main: red, <cause>, owner <letter>". If main is red, nobody else merges until it is green.

DONE WHEN: pytest is green on main; run_pipeline.py and run_case_study.py run from a clean clone using only
the README; results/ holds candidates.json, accuracy.json, null_table.parquet and pair_summary.json from real runs.
