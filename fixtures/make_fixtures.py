#!/usr/bin/env python3
"""Generate the committed fixtures and the dashboard's stub results.

    python fixtures/make_fixtures.py

Everything is seeded and numpy-only. The stub results are *display fixtures*, not
measured scientific results: the dashboard shows a warning whenever it uses them.
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

CADENCE = 29.4 / 1440.0  # Kepler long cadence, days
N_POINTS = 3500
ROOT = Path(__file__).resolve().parents[1]


def ar1(n, sigma, phi, rng):
    white = rng.normal(0.0, sigma, n)
    out = np.empty(n, dtype=float)
    out[0] = white[0]
    scale = np.sqrt(max(1.0 - phi * phi, 0.0))
    for i in range(1, n):
        out[i] = phi * out[i - 1] + scale * white[i]
    return out


def dip_shape(time, period, t0, duration, ingress_frac=0.15):
    half = 0.5 * float(duration)
    ingress = max(ingress_frac * float(duration), 1e-5)
    flat = max(half - ingress, 1e-6)
    phase = ((time - float(t0) + 0.5 * period) % period) - 0.5 * period
    dist = np.abs(phase)
    shape = np.zeros_like(time)
    shape[dist <= flat] = 1.0
    edge = (dist > flat) & (dist < half)
    shape[edge] = 0.5 * (1.0 + np.cos(np.pi * (dist[edge] - flat) / ingress))
    return shape


def systematics(time):
    return (0.00040 * np.sin(2 * np.pi * time / 13.7)
            + 0.00018 * np.sin(2 * np.pi * time / 31.1 + 0.7))


def make_synthetic_lc(seed=7):
    rng = np.random.default_rng(seed)
    time = np.arange(N_POINTS) * CADENCE
    flux = (1.0
            + rng.normal(0.0, 0.00022, N_POINTS)
            + ar1(N_POINTS, 0.00030, np.exp(-CADENCE / 0.9), rng)
            + systematics(time))
    period, t0, depth, duration = 5.0, 1.2, 0.003, 0.12
    flux *= 1.0 - depth * dip_shape(time, period, t0, duration)
    for index, flare in ((420, 0.006), (1500, 0.009), (2600, 0.004)):
        flux[index] += flare
    flux_err = np.full(N_POINTS, 0.00028)
    truth = {"star_id": "KIC 11904151", "period": period, "t0": t0,
             "depth": depth, "duration": duration, "n_points": N_POINTS,
             "cadence_days": CADENCE,
             "note": "correlated noise, systematics, three positive flares"}
    return time, flux, flux_err, truth


def make_synthetic_pair(seed=11):
    rng = np.random.default_rng(seed)
    time = np.arange(N_POINTS) * CADENCE
    flux = (1.0
            + rng.normal(0.0, 0.00015, N_POINTS)
            + ar1(N_POINTS, 0.00012, np.exp(-CADENCE / 0.9), rng)
            + 0.5 * systematics(time))
    p1, t01, d1, dur1 = 9.4883, 0.70, 0.0020, 0.15
    p2 = 9.4835
    t02 = t01 + (175.0 / 360.0) * p2
    d2, dur2 = 0.0015, 0.14
    flux *= 1.0 - d1 * dip_shape(time, p1, t01, dur1)
    flux *= 1.0 - d2 * dip_shape(time, p2, t02, dur2)
    flux_err = np.full(N_POINTS, 0.00020)
    truth = {"star_id": "EPIC 212700926", "period1": p1, "t01": t01, "depth1": d1,
             "duration1": dur1, "period2": p2, "t02": t02, "depth2": d2,
             "duration2": dur2, "phase_offset_deg": 175.0, "n_points": N_POINTS,
             "cadence_days": CADENCE,
             "note": "two near-equal periods, the Layer 2 showcase"}
    return time, flux, flux_err, truth


def make_synthetic_eb(seed=13):
    rng = np.random.default_rng(seed)
    time = np.arange(N_POINTS) * CADENCE
    flux = (1.0
            + rng.normal(0.0, 0.00025, N_POINTS)
            + ar1(N_POINTS, 0.00018, np.exp(-CADENCE / 0.9), rng)
            + 0.7 * systematics(time))
    period, t0, duration = 3.2, 0.40, 0.11
    epoch = np.rint((time - t0) / period).astype(int)
    primary_depth = np.where(epoch % 2 == 0, 0.0040, 0.0030)
    flux *= 1.0 - primary_depth * dip_shape(time, period, t0, duration)
    flux *= 1.0 - 0.0025 * dip_shape(time, period, t0 + 0.5 * period, 0.10)
    flux_err = np.full(N_POINTS, 0.00030)
    truth = {"star_id": "KIC 6922244", "period": period, "t0": t0,
             "depth_primary": 0.004, "depth_secondary": 0.0025,
             "depth_even": 0.003, "duration": duration, "n_points": N_POINTS,
             "cadence_days": CADENCE,
             "note": "secondary eclipse plus odd/even depth difference"}
    return time, flux, flux_err, truth


def periodogram(span, peaks):
    period_max = min(40.0, max(span / 3.0, max(p for p, _ in peaks) * 1.2))
    periods = np.geomspace(0.5, period_max, 1200)
    logp = np.log(periods)
    power = (0.10 + 0.025 * np.sin(37.0 * logp)
             + 0.020 * np.cos(11.0 * logp)
             + 0.010 * np.sin(103.0 * logp))
    for period, amplitude in peaks:
        power += amplitude * np.exp(-0.5 * ((logp - np.log(period)) / 0.014) ** 2)
    power = np.clip(power, 0.0, None)
    return periods, power / max(float(power.max()), 1e-12)


def screen_stage(time, flux, n_outliers=3, n_quality=2):
    """Mark the per-point fate for the dashboard's level strip.

    Codes match run_pipeline.STAGE_*: 0 used, 1 quality/NaN dropped, 2 clipped positive
    outlier. Fixture bookkeeping only: no science is decided here.
    """
    trend = 1.0 + systematics(time)
    residual = flux / trend - 1.0
    stage = np.zeros(time.size, dtype=np.int8)
    for index in np.argsort(residual)[::-1][:n_outliers]:
        stage[index] = 2
    free = np.flatnonzero(stage == 0)
    if free.size and n_quality:
        picks = np.linspace(0, free.size - 1, n_quality).astype(int)
        stage[free[picks]] = 1
    return stage


def flag(name, severity, value, threshold, note, flag_value=False):
    return {"flag": bool(flag_value), "severity": severity, "value": value,
            "threshold": threshold, "note": note}


def all_flags(**overrides):
    base = {
        "odd_even": flag("odd_even", "hard", 0.00004, 3.0,
                         "weighted odd/even depth difference", False),
        "secondary": flag("secondary", "hard", 0.00002, 3.0,
                          "depth at phase 0.5", False),
        "v_shape": flag("v_shape", "soft", 1.04, 1.6,
                        "central-third / full-window depth ratio", False),
        "duration": flag("duration", "soft", 0.12, 0.47,
                         "duration vs solar-density limit", False),
        "snr_low": flag("snr_low", "soft", 12.4, 7.0, "candidate SNR", False),
        "single_event": flag("single_event", "soft", 0.12, 0.5,
                             "largest single-transit share of depth^2/sigma^2", False),
        "few_transits": flag("few_transits", "soft", 14.0, 3.0,
                             "number of observed transits", False),
        "harmonic": flag("harmonic", "soft", None, 0.01, "no harmonic relation", False),
    }
    base.update(overrides)
    return base


def add_flags(candidate, flags):
    candidate["flags"] = flags
    return candidate


def make_candidates():
    planet = {
        "star_id": "KIC 11904151", "period": 5.0, "period_err": 0.00002,
        "t0": 1.2, "duration": 0.12, "depth": 0.0030, "snr": 12.4, "sde": 9.8,
        "n_transits": 14, "detector": "tls", "fap": 0.002, "confidence": 0.998,
        "fap_lo": 0.0002, "fap_hi": 0.006, "tier": "candidate", "rank": 1,
        "notes": "stub fixture: injected planet recovered",
    }
    add_flags(planet, all_flags())

    warning = {
        "star_id": "EPIC 212700926", "period": 9.4883, "period_err": 0.00003,
        "t0": 0.70, "duration": 0.15, "depth": 0.0020, "snr": 10.5, "sde": 8.9,
        "n_transits": 7, "detector": "tls_gp", "fap": 0.015, "confidence": 0.985,
        "fap_lo": 0.005, "fap_hi": 0.030, "tier": "warning", "rank": 2,
        "notes": "stub fixture: Layer 2 showcase star, soft v-shape warning",
    }
    warning_flags = all_flags(
        v_shape=flag("v_shape", "soft", 1.82, 1.6,
                     "central third is deeper than a flat-bottom box", True),
        snr_low=flag("snr_low", "soft", 10.5, 7.0, "candidate SNR"),
        few_transits=flag("few_transits", "soft", 7.0, 3.0,
                          "number of observed transits"),
    )
    add_flags(warning, warning_flags)

    eb = {
        "star_id": "KIC 6922244", "period": 3.2, "period_err": 0.00001,
        "t0": 0.40, "duration": 0.11, "depth": 0.0040, "snr": 14.1, "sde": 11.2,
        "n_transits": 22, "detector": "tls", "fap": 0.040, "confidence": 0.960,
        "fap_lo": 0.020, "fap_hi": 0.070, "tier": "likely_fp", "rank": 3,
        "notes": "stub fixture: eclipsing-binary signature",
    }
    eb_flags = all_flags(
        odd_even=flag("odd_even", "hard", 0.00082, 3.0,
                      "odd and even depths differ at high significance", True),
        secondary=flag("secondary", "hard", 7.4, 3.0,
                       "eclipse at phase 0.5", True),
        single_event=flag("single_event", "soft", 0.31, 0.5,
                          "largest single-transit share"),
    )
    add_flags(eb, eb_flags)
    return [planet, warning, eb]


def make_accuracy():
    return {
        "n_planets": 30, "n_eb": 15, "n_quiet": 30, "n_null": 200, "far": 0.01,
        "sde_threshold": 7.8, "detector": "tls",
        "generated": date.today().isoformat(),
        "recall": {"k": 24, "n": 30, "value": 0.800, "ci": [0.614, 0.923]},
        "precision_at": {
            "10": {"k": 9, "n": 10, "value": 0.900, "ci": [0.555, 0.997]},
            "20": {"k": 15, "n": 20, "value": 0.750, "ci": [0.509, 0.913]},
        },
        "period_accuracy": {"k": 20, "n": 24, "value": 0.833, "ci": [0.626, 0.953]},
        "eb_rejected": {"k": 13, "n": 15, "value": 0.867, "ci": [0.595, 0.983]},
        "quiet_false_alarm": {"k": 2, "n": 30, "value": 0.067, "ci": [0.008, 0.221]},
        "stub": True,
        "source": "fixtures/stub_results: display fixture only, not a measured result",
    }


def make_pair_summary():
    return {
        "star_id": "EPIC 212700926", "mission": "k2", "pair_found": True,
        "periods": [9.4883, 9.4835], "lam": None, "dP_hat": None,
        "signal_lost": True,
        "verdict": {
            "label": "abstain", "lam": None, "p_value": None, "power": None,
            "notes": {"reason": "scaffold stub: pair controls not calibrated"},
        },
        "power_check": {"delta_P_days": 0.0048, "required_timing_precision_days": None},
        "note": "display fixture; replace with results/pair_summary.json from a real run",
        "stub": True,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate StarForge fixtures")
    parser.add_argument("--out", default=str(ROOT / "fixtures"))
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stub = out / "stub_results"
    (stub / "stars").mkdir(parents=True, exist_ok=True)

    datasets = {
        "synthetic_lc": make_synthetic_lc(),
        "synthetic_pair": make_synthetic_pair(),
        "synthetic_eb": make_synthetic_eb(),
    }
    truth = {"generated_by": "fixtures/make_fixtures.py", "cadence_days": CADENCE}
    for name, (time, flux, flux_err, meta) in datasets.items():
        np.savez_compressed(out / f"{name}.npz", time=time, flux=flux, flux_err=flux_err)
        truth[name] = meta
    (out / "truth.json").write_text(json.dumps(truth, indent=2))

    # ---- dashboard stub results (display fixtures, not science) -----------
    display = {
        "KIC 11904151": datasets["synthetic_lc"],
        "KIC 6922244": datasets["synthetic_eb"],
        "EPIC 212700926": datasets["synthetic_pair"],
    }
    peaks = {"kic_11904151": [(5.0, 0.95), (2.5, 0.35)],
             "kic_6922244": [(3.2, 0.95), (6.4, 0.40)],
             "epic_212700926": [(9.486, 0.95)]}
    for star_id, (time, flux, flux_err, _meta) in display.items():
        slug = "".join(ch.lower() if ch.isalnum() else "_" for ch in star_id).strip("_")
        stage = screen_stage(time, flux)
        keep = stage == 0
        trend = 1.0 + systematics(time[keep])
        flux_raw = flux[keep]
        periods, power = periodogram(float(time.max() - time.min()), peaks[slug])
        np.savez_compressed(
            stub / "stars" / f"{slug}.npz",
            time=time[keep], flux_raw=flux_raw, flux_flat=flux_raw / trend,
            trend=trend, flux_err=flux_err[keep], periods=periods, power=power,
            time_in=time, flux_in=flux, stage=stage,
            n_quality=int(np.sum(stage == 1)), n_nan=0,
            n_clipped=int(np.sum(stage == 2)),
        )

    (stub / "candidates.json").write_text(json.dumps(make_candidates(), indent=2))
    (stub / "accuracy.json").write_text(json.dumps(make_accuracy(), indent=2))
    (stub / "pair_summary.json").write_text(json.dumps(make_pair_summary(), indent=2))
    (stub / "README.md").write_text(
        "# Dashboard stub results\n\n"
        "Committed display fixtures generated by `fixtures/make_fixtures.py`.\n"
        "They exercise every dashboard panel before real results exist. They are\n"
        "**not measured scientific results** and must never be quoted as such.\n"
    )
    print(f"wrote {out} and {stub}")
    for name in datasets:
        print(f"  {name}.npz")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
