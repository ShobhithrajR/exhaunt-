"""Ground-truth star sets. OWNER: D. SCAFFOLD STUB — replace with astroquery.

The real version builds a stratified set from the NASA Exoplanet Archive / KOI
table and falls back to a committed seed CSV. "Quiet" stars may still hide
undetected planets; say so in the docstring.
"""
from __future__ import annotations


def build_truth_set(n_planets=30, n_eb=15, n_quiet=30, seed=0, cache_dir="data/cache",
                    offline=False):
    """STUB: three labelled rows; the real version returns a pandas DataFrame."""
    rows = [
        {"star_id": "KIC 11904151", "mission": "kepler", "label": "planet",
         "period": 5.0, "t0": 1.2, "depth": 0.003, "duration": 0.12,
         "source": "fixture"},
        {"star_id": "KIC 6922244", "mission": "kepler", "label": "eclipsing_binary_fp",
         "period": 3.2, "t0": 0.4, "depth": 0.004, "duration": 0.11,
         "source": "fixture"},
        {"star_id": "KIC 8191672", "mission": "kepler", "label": "quiet",
         "period": float("nan"), "t0": float("nan"), "depth": float("nan"),
         "duration": float("nan"), "source": "fixture"},
    ]
    rows = (rows * ((int(n_planets) + int(n_eb) + int(n_quiet)) // len(rows) + 1))
    return rows[: max(1, int(n_planets) + int(n_eb) + int(n_quiet))]
