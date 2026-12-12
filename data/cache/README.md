# Light-curve cache

`starforge/data/loader.py` writes one `.npz` per star here:

```text
data/cache/<slug>_<mission>_<author>.npz
```

The cache is git-ignored. `offline=True` must read only this folder and raise a helpful
`FileNotFoundError` when a star is missing. Do not commit downloaded light curves; the
loader must be able to rebuild them from MAST when the network is available.

The scaffold loader is a fixture-backed stub and ignores this folder; B replaces it.
