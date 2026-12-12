import numpy as np
import pytest

from starforge.contracts import Candidate
from starforge.rank.score import empirical_fap, fap_interval, score_and_rank


def make(period=5.0, sde=10.0, star="KIC 1"):
    return Candidate(star_id=star, period=period, t0=1.0, duration=0.1, depth=0.003,
                     snr=12.0, sde=sde, n_transits=5)


def test_empirical_fap_is_monotonic_and_bounded():
    null = np.arange(1.0, 10.0)
    low, high = empirical_fap(0.0, null), empirical_fap(20.0, null)
    assert 0.0 < high < low <= 1.0
    assert high == pytest.approx(1.0 / 10.0)


def test_empty_null_leaves_fap_nan():
    cand = make()
    ranked = score_and_rank([cand], None)
    assert np.isnan(ranked[0].fap)
    assert np.isnan(ranked[0].confidence)
    assert "no null sample" in ranked[0].notes


def test_fap_interval_never_zero_when_no_null_reaches_sde():
    lo, hi = fap_interval(200.0, np.arange(1.0, 101.0))
    assert lo == 0.0
    assert 0.0 < hi < 0.1


def test_tiers_rank_order_and_confidence():
    planet = make(period=5.0, sde=12.0)
    warning = make(period=7.0, sde=10.0)
    warning.flags = {"v_shape": {"flag": True, "severity": "soft", "value": 1.9,
                                 "threshold": 1.6, "note": "v"}}
    false_positive = make(period=3.2, sde=20.0)
    false_positive.flags = {"secondary": {"flag": True, "severity": "hard",
                                          "value": 8.0, "threshold": 3.0, "note": "eclipse"}}
    ranked = score_and_rank([false_positive, planet, warning], np.arange(1.0, 11.0))
    assert [c.tier for c in ranked] == ["candidate", "warning", "likely_fp"]
    assert [c.rank for c in ranked] == [1, 2, 3]
    assert all(0.0 <= c.confidence <= 1.0 for c in ranked)


def test_harmonic_flag_uses_same_star_only():
    first = make(period=5.0, sde=11.0, star="A")
    alias = make(period=10.0, sde=9.0, star="A")
    other_star = make(period=5.0, sde=8.0, star="B")
    ranked = score_and_rank([first, alias, other_star], np.arange(1.0, 11.0))
    by_star = {(c.star_id, c.period): c for c in ranked}
    assert by_star[("A", 5.0)].flags["harmonic"]["flag"] is True
    assert by_star[("B", 5.0)].flags["harmonic"]["flag"] is False
