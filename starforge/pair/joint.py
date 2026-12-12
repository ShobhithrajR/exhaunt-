"""Joint two-signal fitting and the dP profile. OWNER: C. SCAFFOLD STUBS.

fill_joint/profile_dP/pair_lambda are placeholders so Layer 2 call sites and the
dashboard case-study page can be wired up. The real implementation uses celerite2
plus batman templates and calibrated injection controls.
"""
from __future__ import annotations

import time

import numpy as np

from ..contracts import FitResult, PairResult


def make_template(time, period, t0, duration, exposure_days=0.0204) -> np.ndarray:
    """Unit-peak trapezoid dip, smooth over a fraction of the duration."""
    time = np.asarray(time, dtype=float)
    period = float(period)
    if not np.isfinite(period) or period <= 0:
        return np.zeros_like(time)
    half = 0.5 * float(duration)
    ingress = max(0.12 * float(duration), 1e-5, float(exposure_days) / 2.0)
    flat = max(half - ingress, 1e-6)
    phase = ((time - float(t0) + 0.5 * period) % period) - 0.5 * period
    dist = np.abs(phase)
    shape = np.zeros_like(time)
    shape[dist <= flat] = 1.0
    edge = (dist > flat) & (dist < half)
    shape[edge] = 0.5 * (1.0 + np.cos(np.pi * (dist[edge] - flat) / ingress))
    return shape


def fit_joint(clean, noise, s1, s2, hypothesis, exposure_days=0.0204) -> FitResult:
    """STUB: signals reported as lost until the GLS fit is implemented."""
    return FitResult(
        hypothesis=hypothesis,
        params={"stub": True},
        depths=np.zeros(2, dtype=float),
        depth_cov=np.zeros((2, 2), dtype=float),
        loglike=float("nan"),
        signal_lost=True,
    )


def profile_dP(clean, noise, s1, s2, dP_grid, exposure_days=0.0204):
    """STUB: a flat profile. Returns a pandas DataFrame when pandas is available."""
    dP = np.asarray(dP_grid, dtype=float)
    rows = [{"dP": float(x), "loglike": 0.0, "signal_lost": True,
             "params_json": "{}"} for x in dP]
    try:
        import pandas as pd

        return pd.DataFrame(rows)
    except ImportError:  # pragma: no cover - CI installs pandas
        return rows


def pair_lambda(lc, s1, s2, cfg) -> PairResult:
    """STUB: Lambda = 0 and signal_lost=True. Never raises."""
    started = time.perf_counter()
    return PairResult(lam=0.0, dP_hat=0.0, signal_lost=True,
                      runtime_s=time.perf_counter() - started)
