"""Cleaning without erasing transits. OWNER: B. SCAFFOLD STUB — replace with wotan.

The stub returns the input unchanged so downstream modules can be developed
immediately. Real implementation: biweight trend, positive-outlier clipping only,
and transit protection for the second search pass.
"""
from __future__ import annotations

import numpy as np

from ..contracts import CleanLC, LightCurve


def clean_lightcurve(lc, window_days=1.0, protect=None, clip_sigma=4.0) -> CleanLC:
    """Return a CleanLC. STUB: trend = 1, flux_flat = flux_raw."""
    trend = np.ones_like(lc.flux, dtype=float)
    return CleanLC(
        star_id=lc.star_id,
        time=np.asarray(lc.time, dtype=float),
        flux_raw=np.asarray(lc.flux, dtype=float).copy(),
        flux_flat=np.asarray(lc.flux, dtype=float).copy(),
        flux_err=np.asarray(lc.flux_err, dtype=float).copy(),
        trend=trend,
        n_removed={"quality": 0, "nan": 0, "positive_outliers": 0},
        meta=dict(lc.meta),
    )


def depth_preservation_ratio(lc: LightCurve, period, t0, depth, duration) -> dict:
    """STUB: report both ratios as 1.0. Real version injects and recovers a box dip."""
    return {"protected": 1.0, "unprotected": 1.0, "is_stub": True}
