"""Light-curve loader. OWNER: B. SCAFFOLD STUB — replace with lightkurve.

The stub reads fixtures/synthetic_lc.npz so the pipeline, tests and dashboard run
offline before the real loader lands. Keep the signature frozen.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from ..contracts import LightCurve

FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "synthetic_lc.npz"


def load_star(star_id, mission, cache_dir="data/cache", author=None, offline=False,
              max_points=None) -> LightCurve:
    """Return a LightCurve. STUB: every star_id resolves to the same fixture."""
    data = np.load(FIXTURE)
    time = np.asarray(data["time"], dtype=float)
    flux = np.asarray(data["flux"], dtype=float)
    flux_err = np.asarray(data["flux_err"], dtype=float)

    order = np.argsort(time)
    time, flux, flux_err = time[order], flux[order], flux_err[order]
    median = float(np.median(flux))
    flux = flux / median
    flux_err = flux_err / median

    if max_points is not None:
        time, flux, flux_err = time[:max_points], flux[:max_points], flux_err[:max_points]

    cadence = float(np.median(np.diff(time))) if time.size > 1 else float("nan")
    return LightCurve(
        star_id=star_id,
        mission=mission,
        time=time,
        flux=flux,
        flux_err=flux_err,
        meta={
            "product": "synthetic fixture (loader stub)",
            "author": author or "fixture",
            "cadence_days": cadence,
            "download_date": "fixture",
            "n_removed": 0,
            "is_stub": True,
        },
    )
