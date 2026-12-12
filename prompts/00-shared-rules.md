<!-- Generated from Appendix D of docs/StarForge_Parallel_Prompts.md -->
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
