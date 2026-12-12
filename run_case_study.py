#!/usr/bin/env python3
"""Layer 2 case-study CLI. OWNER: A.

    python run_case_study.py --star "EPIC 212700926" --mission k2 --author EVEREST --offline

The scaffold runs the stub pair audit and writes an honest abstain. The real run
must never report a verdict without calibrated null and alternative controls.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from starforge.contracts import Config, PairConfig, to_jsonable
from starforge.decide.verdict import decide
from starforge.pair.joint import pair_lambda
from starforge.pipeline import process_star

DEFAULT_OUT = Path(__file__).resolve().parent / "results"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="StarForge paired-period case study")
    parser.add_argument("--star", required=True)
    parser.add_argument("--mission", default="k2", choices=["kepler", "k2", "tess"])
    parser.add_argument("--author", default=None)
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args(argv)

    from starforge.data.loader import load_star

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    lc = load_star(args.star, args.mission, author=args.author, offline=args.offline)
    result = process_star(lc, Config())
    cands = result.candidates

    pair = None
    for i, first in enumerate(cands):
        for second in cands[i + 1:]:
            if not (first.period > 0 and second.period > 0):
                continue
            if abs(first.period - second.period) / first.period < 0.01:
                pair = (first, second)
                break
        if pair:
            break

    summary = {
        "star_id": args.star,
        "mission": args.mission,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "n_candidates": len(cands),
        "pair_found": pair is not None,
        "stub": True,
    }
    if pair:
        first, second = pair
        pair_result = pair_lambda(lc, first, second, PairConfig())
        verdict = decide(None, None, first.snr)
        summary.update({
            "periods": [first.period, second.period],
            "lam": pair_result.lam,
            "dP_hat": pair_result.dP_hat,
            "signal_lost": pair_result.signal_lost,
            "verdict": to_jsonable(verdict),
            "note": "scaffold stub: no calibrated controls, so the verdict is abstain",
        })
    else:
        summary["note"] = "fewer than two near-equal-period candidates in this run"
    summary["seconds"] = round(time.perf_counter() - started, 3)
    path = out / "pair_summary.json"
    path.write_text(json.dumps(to_jsonable(summary), indent=2))
    print(f"wrote {path} ({summary.get('verdict', {}).get('label', 'no pair')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
