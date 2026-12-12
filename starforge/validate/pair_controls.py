"""Injection controls for the paired-period audit. OWNER: D. SCAFFOLD STUB for the
runner; make_pair_specs is a working deterministic generator.
"""
from __future__ import annotations

import numpy as np


def make_pair_specs(n_null, n_alt, dP_alt, period1, duration1, duration2, depth1,
                    depth2, seed) -> list[dict]:
    """Alternate null (dP=0) and alternative (dP=dP_alt) specs, calibration/test splits."""
    rng = np.random.default_rng(int(seed))
    specs = []
    total = int(n_null) + int(n_alt)
    for i in range(total):
        kind = "null" if i < int(n_null) else "alt"
        dP = 0.0 if kind == "null" else float(dP_alt)
        t01 = float(period1) * (0.15 + 0.7 * rng.random())
        # second signal about 175 degrees away in phase
        t02 = t01 + (175.0 / 360.0) * (float(period1) - dP)
        specs.append({
            "kind": kind,
            "split": "calibration" if i % 2 == 0 else "test",
            "dP": dP,
            "dP_true": dP,
            "period1": float(period1),
            "period2": float(period1) - dP,
            "t01": t01,
            "t02": float(t02),
            "depth1": float(depth1),
            "depth2": float(depth2),
            "duration1": float(duration1),
            "duration2": float(duration2),
            "seed": int(seed),
        })
    return specs


def run_pair_controls(base_star_ids, mission, specs, pair_fn, n_jobs=1,
                      cache_dir="data/cache"):
    """STUB: empty list. Real version injects each spec and records lambda."""
    return []
