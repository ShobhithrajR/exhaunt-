"""Timing-precision forecasts for the paired-period audit. OWNER: C."""
from __future__ import annotations

import math


def _s(n_events: int) -> float:
    """S = N (N^2 - 1) / 12 for a linear ephemeris fit to N consecutive events."""
    if n_events < 2:
        return float("nan")
    return n_events * (n_events * n_events - 1.0) / 12.0


def expected_sigma_dP(n_events1, n_events2, sigma_t1, sigma_t2) -> float:
    """Expected uncertainty on a period difference from two ephemerides.

    Assumes N consecutive transits with equal per-event timing uncertainty and a
    linear ephemeris; sigma_P = sigma_t / sqrt(S). Returns sqrt(sigma_P1^2 + sigma_P2^2).
    NaN when either sequence has fewer than two events.
    """
    s1, s2 = _s(int(n_events1)), _s(int(n_events2))
    if not math.isfinite(s1) or not math.isfinite(s2):
        return float("nan")
    sp1 = float(sigma_t1) / math.sqrt(s1)
    sp2 = float(sigma_t2) / math.sqrt(s2)
    return math.sqrt(sp1 * sp1 + sp2 * sp2)


def required_timing_precision(n_events1, n_events2, delta_P, z_target=5.0) -> float:
    """Per-event timing precision needed to detect ``delta_P`` at ``z_target`` sigma.

    With equal timing error sigma_t on both signals,
    sigma_t = |delta_P| / (z_target * sqrt(1/S1 + 1/S2)).
    NaN for fewer than two events or a non-positive target significance.
    """
    s1, s2 = _s(int(n_events1)), _s(int(n_events2))
    if not math.isfinite(s1) or not math.isfinite(s2) or z_target <= 0:
        return float("nan")
    denom = float(z_target) * math.sqrt(1.0 / s1 + 1.0 / s2)
    return abs(float(delta_P)) / denom
