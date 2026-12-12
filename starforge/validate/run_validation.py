"""Validation CLI. OWNER: D. SCAFFOLD STUB.

Real command:
    python -m starforge.validate.run_validation --offline --n-jobs 4
writes results/null_table.parquet, results/accuracy.json and
results/injection_recovery.parquet from a real run.
"""
from __future__ import annotations

import argparse


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="StarForge validation harness (scaffold stub)")
    parser.add_argument("--out", default="results")
    parser.add_argument("--n-planets", type=int, default=30)
    parser.add_argument("--n-eb", type=int, default=15)
    parser.add_argument("--n-quiet", type=int, default=30)
    parser.add_argument("--n-null", type=int, default=100)
    parser.add_argument("--n-jobs", type=int, default=1)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--detector", default="auto")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    print("starforge.validate.run_validation is a scaffold stub.")
    print(f"requested: n_planets={args.n_planets} n_eb={args.n_eb} "
          f"n_quiet={args.n_quiet} n_null={args.n_null} detector={args.detector}")
    print("replace this module (OWNER: D) before claiming any accuracy number.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
