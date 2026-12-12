"""False-positive vetting. OWNER: D. SCAFFOLD STUB — replace with the real flags.

Every flag is present with flag=False and note="stub" so A's ranker and B's
dashboard can render the complete flag table from day one.
"""
from __future__ import annotations

import copy

from ..contracts import FLAG_NAMES, Candidate

HARD_FLAGS = {"odd_even", "secondary"}


def vet_candidate(clean, cand) -> Candidate:
    """Return a copy of cand with every D-owned flag filled. STUB: all unevaluated."""
    out = copy.deepcopy(cand)
    out.flags = {
        name: {
            "flag": False,
            "severity": "hard" if name in HARD_FLAGS else "soft",
            "value": None,
            "threshold": None,
            "note": "stub",
        }
        for name in FLAG_NAMES if name != "harmonic"
    }
    return out
