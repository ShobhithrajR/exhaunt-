"""Transit search. OWNER: C. SCAFFOLD STUB — replace with TLS/BLS.

Two hard-coded candidates are returned so the pipeline and dashboard can be
developed end to end before the real detector installs. The signature is frozen.
"""
from __future__ import annotations

import time as _time

import numpy as np

from ..contracts import Candidate, SearchResult


def available_detectors() -> list[str]:
    """STUB: only the TLS path is advertised. Real version tests each import."""
    return ["tls"]


def _periodogram(span: float, best_period: float) -> tuple[np.ndarray, np.ndarray]:
    period_max = min(40.0, max(span / 3.0, best_period * 1.5))
    periods = np.geomspace(0.5, period_max, 1200)
    logp = np.log(periods)
    power = (0.10
             + 0.025 * np.sin(37.0 * logp)
             + 0.020 * np.cos(11.0 * logp)
             + 0.010 * np.sin(103.0 * logp))
    power += 0.95 * np.exp(-0.5 * ((logp - np.log(best_period)) / 0.012) ** 2)
    power += 0.45 * np.exp(-0.5 * ((logp - np.log(2.0 * best_period)) / 0.020) ** 2)
    power = np.clip(power, 0.0, None)
    power /= max(float(power.max()), 1e-12)
    return periods, power


def search_candidates(clean, detector="auto", n_max=3, period_min=0.5,
                      period_max=None, sde_min=7.0, n_jobs=1) -> SearchResult:
    """Return a SearchResult. STUB: fixed periods, depth taken from the dip minimum."""
    started = _time.perf_counter()
    time = np.asarray(clean.time, dtype=float)
    flux = np.asarray(clean.flux_flat, dtype=float)
    span = float(time.max() - time.min()) if time.size else 0.0

    # Locate the deepest sample to get a plausible epoch and depth for the demo.
    min_index = int(np.argmin(flux)) if flux.size else 0
    t0 = float(time[min_index]) if time.size else float("nan")
    depth = float(max(0.0, 1.0 - float(np.min(flux)))) if flux.size else 0.0

    if "EPIC 212700926" in clean.star_id:
        # Layer 2 showcase: two near-equal periods (the real detector must find both).
        best_period = 9.4883
        periods, power = _periodogram(span, best_period)
        candidates = [
            Candidate(star_id=clean.star_id, period=9.4883, t0=0.70, duration=0.15,
                     depth=0.0020, snr=10.5, sde=9.0, n_transits=7, detector="tls",
                     notes="scaffold stub candidate (showcase period 1)"),
            Candidate(star_id=clean.star_id, period=9.4835, t0=5.3099, duration=0.14,
                     depth=0.0015, snr=8.6, sde=8.8, n_transits=7, detector="tls",
                     notes="scaffold stub candidate (showcase period 2)"),
        ]
    else:
        best_period = 5.0
        periods, power = _periodogram(span, best_period)
        n_transits = int(max(1, np.floor(span / best_period))) if span > 0 else 0
        candidates = [
            Candidate(
                star_id=clean.star_id, period=best_period, t0=t0, duration=0.12,
                depth=float(depth if np.isfinite(depth) else 0.003), snr=12.0, sde=9.6,
                n_transits=n_transits, detector="tls",
                notes="scaffold stub candidate (fixture planet P=5.0 d)",
            ),
            Candidate(
                star_id=clean.star_id, period=12.3, t0=t0, duration=0.10,
                depth=0.0008, snr=7.6, sde=7.4, n_transits=max(1, n_transits // 2),
                detector="tls", notes="scaffold stub candidate (low-SDE decoy)",
            ),
        ]
    candidates = [c for c in candidates if c.sde >= sde_min][:n_max]
    return SearchResult(
        candidates=candidates, periods=periods, power=power,
        detector_used="tls", runtime_s=_time.perf_counter() - started,
    )
