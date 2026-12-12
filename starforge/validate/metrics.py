"""Accuracy metrics. OWNER: D. SCAFFOLD STUB for the aggregation; the small pure
functions below are real and tested so downstream code has a correct base.
"""
from __future__ import annotations

import math
from datetime import date
from statistics import NormalDist

import numpy as np


def _wilson(k: int, n: int, alpha: float) -> tuple[float, float]:
    z = NormalDist().inv_cdf(1.0 - alpha / 2.0)
    p = k / n
    den = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    return max(0.0, centre - half), min(1.0, centre + half)


def clopper_pearson(k, n, alpha=0.05) -> tuple[float, float]:
    """Exact binomial interval; (nan, nan) for n = 0."""
    k, n = int(k), int(n)
    if n <= 0:
        return float("nan"), float("nan")
    k = min(max(k, 0), n)
    try:
        from scipy.stats import beta

        lo = float(beta.ppf(alpha / 2.0, k, n - k + 1)) if k > 0 else 0.0
        hi = float(beta.ppf(1.0 - alpha / 2.0, k + 1, n - k)) if k < n else 1.0
        return lo, hi
    except ImportError:  # pragma: no cover - CI installs scipy
        return _wilson(k, n, alpha)


def is_recovered(cand_period, true_period, duration, t_span) -> bool:
    """Match a candidate to a true period (or 0.5x, 2x, 3x) within timing tolerance."""
    values = (cand_period, true_period, duration, t_span)
    if not all(np.isfinite(v) for v in values) or true_period <= 0 or t_span <= 0:
        return False
    for factor in (1.0, 0.5, 2.0, 3.0):
        predicted = factor * float(true_period)
        drift = abs(float(cand_period) - predicted) * (float(t_span) / predicted)
        if drift <= float(duration) / 2.0:
            return True
    return False


def _records(truth) -> list[dict]:
    if hasattr(truth, "to_dict"):
        return list(truth.to_dict("records"))
    return [dict(row) for row in truth]


def _metric(k: int, n: int) -> dict:
    lo, hi = clopper_pearson(k, n)
    return {"k": int(k), "n": int(n), "value": (k / n) if n else float("nan"),
            "ci": [lo, hi]}


def evaluate_accuracy(truth, results_by_star, null_sde, far=0.01) -> dict:
    """STUB aggregation: schema-correct but unmeasured. Real version is D's job."""
    rows = _records(truth)
    labels = [row.get("label") for row in rows]
    nulls = np.asarray(list(null_sde or []), dtype=float)
    nulls = nulls[np.isfinite(nulls)]
    threshold = (float(np.quantile(nulls, 1.0 - float(far)))
                 if nulls.size else float("nan"))
    empty = _metric(0, 0)
    return {
        "n_planets": labels.count("planet"),
        "n_eb": labels.count("eclipsing_binary_fp"),
        "n_quiet": labels.count("quiet"),
        "n_null": int(nulls.size),
        "far": float(far),
        "sde_threshold": threshold,
        "detector": "unknown",
        "generated": date.today().isoformat(),
        "recall": empty,
        "precision_at": {"10": empty, "20": empty},
        "period_accuracy": empty,
        "eb_rejected": empty,
        "quiet_false_alarm": empty,
        "stub": True,
    }


def injection_recovery(star_ids, mission, grid, pipeline_fn, n_per_cell=3, seed=0,
                       n_jobs=1, cache_dir="data/cache"):
    """STUB: empty list. Real version returns a DataFrame of recovery rows."""
    return []
