"""Layer 2 decision rule. OWNER: A. SCAFFOLD STUB.

Real version: lam_obs = 2 * (max loglike - loglike at dP=0); threshold from the
99th percentile of null+calibration rows; p-value and power from the fixed rule;
abstain when power < 0.8 or the null sample is too small.
"""
from __future__ import annotations

from ..contracts import Verdict


def decide(profile, controls, target_snr) -> Verdict:
    """Return an honest abstain until the calibration tables exist."""
    return Verdict(
        label="abstain",
        lam=float("nan"),
        p_value=float("nan"),
        power=float("nan"),
        notes={"reason": "scaffold stub: no pair calibration yet"},
    )
