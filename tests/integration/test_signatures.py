import importlib
import inspect

import pytest

from starforge.contracts import EXPECTED_PARAMS


@pytest.mark.parametrize("key", sorted(EXPECTED_PARAMS))
def test_signature(key):
    mod_name, fn_name = key.split(":")
    fn = getattr(importlib.import_module(mod_name), fn_name)
    got = list(inspect.signature(fn).parameters)
    want = EXPECTED_PARAMS[key]
    assert got[: len(want)] == want, f"{key}: expected {want}, got {got}"
