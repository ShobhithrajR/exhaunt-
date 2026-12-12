# Role prompts

Every fork of this repository contains these files. Each teammate opens **their own**
prompt and pastes it into their AI tool's project-rules/system-prompt field, then also
pastes `00-shared-rules.md` (it is the same as the root `AGENTS.md`).

| File | Owner | Use |
|---|---|---|
| `00-shared-rules.md` | everyone | Paste into every AI tool. Same rules as `AGENTS.md`. |
| `A-integrator.md` | A | Contracts, pipeline, ranking, CI, docs, integration, repo setup |
| `B-data-dashboard.md` | B | lightkurve loader, wotan cleaning, Streamlit dashboard |
| `C-detection-pair.md` | C | TLS/BLS search, pair noise/joint fits, pair timing |
| `D-vetting-validation.md` | D | False-positive flags, truth set, injection, nulls, accuracy |

## Before the first prompt

1. Read `AGENTS.md` and `docs/SCAFFOLD.md`.
2. Check `.github/owners.json` has **your real GitHub login** (A fills these before
   sharing). If your login is still `REPLACE_*`, stop and tell A.
3. Confirm your AI tool has the repo root as its working directory and `AGENTS.md` is
   loaded. OpenCode reads it automatically; for other tools, put it in project rules.
4. Ask the tool to read `starforge/contracts.py` before writing code.

## What to tell the tool on the first turn

```text
Read AGENTS.md, docs/SCAFFOLD.md, starforge/contracts.py, and prompts/<MY-ROLE>.md.
The bootstrap tree already exists. Do not recreate or rename files.
Start with <my first small PR>. Edit only my owner paths.
```

## Prompt discipline

- One AI tool per clone. For a second tool, use a separate `git worktree`.
- The prompt is not permission to edit outside your paths, even to fix a bug.
- Commit small, rebase before every PR, and run your tests offline.
- If a requirement is ambiguous, write it in your `NOTES.md` and ask A; do not invent a
  contract change.
- Never paste hidden data, credentials, or private email into an AI tool.

## Original source

The full authored four-prompt plan is `docs/StarForge_Parallel_Prompts.md`. The files
here are the operational, scaffold-aware versions. If they disagree, the role prompt
here and `AGENTS.md` win.
