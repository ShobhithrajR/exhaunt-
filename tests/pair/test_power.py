"""Hand-calculation tests for the timing-precision formulas in starforge.pair.power."""
from __future__ import annotations

import math

import pytest

from starforge.pair.power import expected_sigma_dP, required_timing_precision


def test_s_constant_matches_n_n2_minus_1_over_12():
    # S = N (N^2 - 1) / 12 for N consecutive events.
    for n, s in ((2, 0.5), (3, 2.0), (4, 5.0), (5, 10.0)):
        sigma_p = expected_sigma_dP(n, n, 1.0, 1.0)
        assert sigma_p == pytest.approx(math.sqrt(2.0 / s))


def test_expected_sigma_dP_equal_sequences_hand_calculation():
    # sigma_P = 0.01 / sqrt(2) for each; combined = sqrt(2) * that = 0.01.
    assert expected_sigma_dP(3, 3, 0.01, 0.01) == pytest.approx(0.01)


def test_expected_sigma_dP_unequal_sequences():
    # 0.006/sqrt(5) and 0.002/sqrt(10), combined in quadrature.
    want = math.sqrt((0.006 ** 2) / 5.0 + (0.002 ** 2) / 10.0)
    assert expected_sigma_dP(4, 5, 0.006, 0.002) == pytest.approx(want)


@pytest.mark.parametrize("n1,n2", [(0, 3), (1, 3), (3, 1)])
def test_expected_sigma_dP_too_few_events_is_nan(n1, n2):
    assert math.isnan(expected_sigma_dP(n1, n2, 0.01, 0.01))


def test_required_timing_precision_hand_calculation():
    # sigma_t = |dP| / (z * sqrt(1/S1 + 1/S2)) = 0.001 / (5 * 1) = 0.0002 d.
    assert required_timing_precision(3, 3, 0.001, 5.0) == pytest.approx(0.0002)


def test_required_timing_precision_uses_absolute_delta_p():
    positive = required_timing_precision(4, 6, 0.004, 5.0)
    negative = required_timing_precision(4, 6, -0.004, 5.0)
    assert positive == pytest.approx(negative)
    assert positive > 0.0


@pytest.mark.parametrize("n1,n2,z", [(1, 3, 5.0), (3, 1, 5.0), (3, 3, 0.0), (3, 3, -2.0)])
def test_required_timing_precision_invalid_inputs_are_nan(n1, n2, z):
    assert math.isnan(required_timing_precision(n1, n2, 0.001, z))
