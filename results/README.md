# Generated results

Everything in this folder is produced by a command and is git-ignored:

```bash
python run_pipeline.py --stars configs/smoke.txt --mission kepler --offline
python -m starforge.validate.run_validation --offline
python run_case_study.py --star "EPIC 212700926" --mission k2 --offline
```

Expected files:

- `candidates.json`
- `stars/<slug>.npz`
- `run_manifest.json`
- `accuracy.json`, `null_table.parquet`, `injection_recovery.parquet` (validation)
- `pair_summary.json`, `pair_profile.parquet`, `pair_controls.parquet` (case study)

When this folder has no `candidates.json`, the dashboard falls back to
`fixtures/stub_results/` and labels the data STUB. Never commit a measured result that
cannot be reproduced by a command; if a result matters, record the command in the README
or `docs/RUNTIME.md`.
