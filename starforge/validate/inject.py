"""Transit injection. OWNER: D. SCAFFOLD STUB — replace with batman.

The scaffold uses a smooth trapezoid so recovery tests and the dashboard can run
without the batman dependency. It returns a NEW LightCurve and never mutates input.
"""
from __future__ import annotations

import numpy as np

from ..contracts import LightCurve


def _dip_shape(time, period, t0, duration, exposure_days=None) -> np.ndarray:
    time = np.asarray(time, dtype=float)
    period = float(period)
    if not np.isfinite(period) or period <= 0:
        return np.zeros_like(time)
    half = 0.5 * float(duration)
    ingress = max(0.15 * float(duration), 1e-5,
                  (float(exposure_days) / 2.0) if exposure_days else 0.0)
    flat = max(half - ingress, 1e-6)
    phase = ((time - float(t0) + 0.5 * period) % period) - 0.5 * period
    dist = np.abs(phase)
    shape = np.zeros_like(time)
    shape[dist <= flat] = 1.0
    edge = (dist > flat) & (dist < half)
    shape[edge] = 0.5 * (1.0 + np.cos(np.pi * (dist[edge] - flat) / ingress))
    return shape


def inject_transit(lc, period, t0, depth, duration, exposure_days=None) -> LightCurve:
    """Return a copy of lc with one smooth box transit multiplied into the flux."""
    # TODO(D): replace _dip_shape with a batman limb-darkened model.
    shape = _dip_shape(lc.time, period, t0, duration, exposure_days)
    flux = np.asarray(lc.flux, dtype=float) * (1.0 - float(depth) * shape)
    return LightCurve(
        star_id=lc.star_id, mission=lc.mission,
        time=np.asarray(lc.time, dtype=float).copy(),
        flux=flux,
        flux_err=np.asarray(lc.flux_err, dtype=float).copy(),
        meta={**lc.meta, "injected": True},
    )


def inject_pair(lc, period1, t01, depth1, duration1, period2, t02, depth2, duration2,
                exposure_days=None) -> LightCurve:
    """Return a copy of lc with both transits injected."""
    first = inject_transit(lc, period1, t01, depth1, duration1, exposure_days)
    return inject_transit(first, period2, t02, depth2, duration2, exposure_days)
