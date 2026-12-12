"""Planet-free null construction. OWNER: D. SCAFFOLD STUB.

invert_flux is real (the cheap trick: dips become bumps). build_null_table is a
placeholder that returns no rows until the validation harness is implemented.
"""
from __future__ import annotations

import numpy as np

from ..contracts import LightCurve


def invert_flux(lc) -> LightCurve:
    """Flip flux about 1 so real dips become bumps; time and errors are unchanged."""
    return LightCurve(
        star_id=lc.star_id, mission=lc.mission,
        time=np.asarray(lc.time, dtype=float).copy(),
        flux=2.0 - np.asarray(lc.flux, dtype=float),
        flux_err=np.asarray(lc.flux_err, dtype=float).copy(),
        meta={**lc.meta, "null_mode": "inverted"},
    )


def build_null_table(star_ids, mission, pipeline_fn, mode="inverted",
                     cache_dir="data/cache", n_jobs=1):
    """STUB: empty list. Real version returns a DataFrame of top-SDE null rows."""
    return []
