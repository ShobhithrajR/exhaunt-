"""Correlated-noise model. OWNER: C. SCAFFOLD STUB — replace with celerite2.

The stub is an identity covariance: it lets the GLS machinery be written and tested
before the real Matern/SHO fit lands. It is not a scientific noise model.
"""
from __future__ import annotations

import numpy as np

from ..contracts import NoiseModel


class IdentityNoise(NoiseModel):
    def __init__(self, kernel="identity"):
        self.kernel = kernel
        self.hyperparams = {"stub": True}
        self.logdet = 0.0

    def whiten(self, v: np.ndarray) -> np.ndarray:
        return np.asarray(v, dtype=float).copy()

    def solve(self, v: np.ndarray) -> np.ndarray:
        return np.asarray(v, dtype=float).copy()


def fit_noise(clean, masks, kernel="matern32") -> NoiseModel:
    """STUB: identity covariance. Real version fits celerite2 outside transit masks."""
    return IdentityNoise(kernel=kernel)
