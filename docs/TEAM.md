# Team workflow: forks, PRs, and the 12-hour clock

Team NINFINIX has four owners: **A** (integrator, main repo), **B** (data + dashboard),
**C** (detection + pair), **D** (vetting + validation).

## One-time setup on A's machine

```bash
# 1. Fill real GitHub logins in .github/owners.json and CODEOWNERS.
# 2. Create the repository and push the bootstrap.
git init
git add .
git commit -m "bootstrap: StarForge scaffold with frozen contracts and dashboard"
git branch -M main
gh repo create <A-user>/starforge --public --source=. --remote=origin --push
```

Then in **Settings → Branches → Protect `main`**:

- require a pull request and 1 approval;
- require status checks `path-guard` and `tests`;
- no force pushes; squash merging only;
- allow administrators to bypass (A merges A's own PRs).

In **Settings → Actions → Fork pull request workflows**, require approval for
first-time contributors. Invite B, C and D. Post the repo URL.

## Each teammate (B, C, D)

```bash
gh repo fork <A-user>/starforge --clone --remote    # origin = your fork, upstream = A's
cd starforge && git fetch upstream
git checkout -b b/data-loader upstream/main         # letter/topic

# ... small commits with your AI tool ...

git fetch upstream && git rebase upstream/main      # before every PR
pytest tests/<your folders> -q
git diff --stat upstream/main                       # every path must be yours
git push -u origin b/data-loader
gh pr create --repo <A-user>/starforge --base main \
  --title "b: lightkurve loader with cache" \
  --body "what changed; exact test command; measured timings if any"
```

After A merges (squash):

```bash
git fetch upstream
git checkout -B main upstream/main
git checkout -b b/next-topic
```

## Conflict rules that actually prevent conflicts

1. **Disjoint paths.** The path guard rejects a PR that touches another owner's files.
   If you need a change there, write it in your own `NOTES.md` and message the owner.
2. **Frozen contracts.** Never edit dataclasses or signatures. A can make one small
   contract PR; everyone rebases at once. At most once or twice in the event.
3. **Code against stubs.** Do not wait for another owner to finish; the bootstrap stubs
   already satisfy the signatures.
4. **Small PRs.** One per hour, 40–200 lines. A 10-file PR is a merge conflict waiting
   to happen.
5. **Rebase before every PR.** Never merge `main` into your branch; rebase on it.
6. **Merge order.** A, then B, then C, then D. If `main` is red, nobody merges until A
   posts "main: green".
7. **One AI tool per clone.** For a second tool: `git worktree add ../wt-2 -b b/topic-2`.
8. **No direct pushes.** The bootstrap commit is the only direct push to `main`.

## 12-hour schedule and gates

| Hour | A | B | C | D |
|---|---|---|---|---|
| 0–1 | Push bootstrap, protect main, verify scaffold | First PR: loader skeleton test | TLS/GP install gate | First PR: `is_recovered` + `clopper_pearson` tests |
| 1–3 | rank/ tests, integration test | loader + cache | search.py fallback + tests | vet flags + tests |
| 3–4 | integrate PRs | clean + protect | multi-candidate loop | vet tests |
| **4 (G1)** | **5 real stars end to end; dashboard renders** | dashboard pages 1–2 | real search on 5 stars | vetting on 5 stars |
| 4–8 | calibration, runtime, decide | dashboard pages 3–4 | Layer 2 noise/joint | truth, inject, null, metrics |
| **8 (G2)** | **accuracy.json + null_table.parquet or cut Layer 2** | accuracy + case-study pages | pair_lambda for D | first real validation run |
| 8–11 | case study, README, demo | polish, missing-file robustness | pair controls | full validation + pair controls |
| **11 (G3)** | **Layer 2 result / abstain / cut** | freeze features | freeze features | freeze features |
| **12** | **tag `known-good-h12`; demo from the tag** |  |  |  |

If behind, cut in this order: paired-period audit → injection map → extra pages.
Never cut: real cleaning, real search, honest ranking, measured accuracy.

## First PR suggestions (so gate G0 is real, not ceremonial)

- **B:** a test that a synthetic cache round-trips, or the loader skeleton with a
  `@pytest.mark.network` download test.
- **C:** `starforge/detect/NOTES.md` with the TLS install result (SHA, second-call time)
  plus a trivial `count_transits` test.
- **D:** `is_recovered` and `clopper_pearson` with tests.

## Status reporting

After every merge A posts one line: `main: green, e2e OK` or
`main: red, <cause>, owner <letter>`. Dashboard data source is visible in the sidebar
(`results/` vs `STUB fixture results`).
