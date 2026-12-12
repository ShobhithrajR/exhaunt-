"""Missing-file behaviour of the dashboard data helpers (no Streamlit needed)."""
import json

import pytest

from dashboard import data_access as da


@pytest.fixture
def results_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(da, "RESULTS_DIR", tmp_path)
    return tmp_path


def test_empty_results_fall_back_to_the_stub(results_dir):
    assert da.results_dir() == da.STUB_DIR
    assert da.is_stub()
    assert len(da.load_candidates()) >= 3


def test_missing_and_broken_json_never_raise(results_dir):
    # make results/ the source so a missing file is really missing
    (results_dir / "candidates.json").write_text(json.dumps([]))
    assert da.load_json("accuracy.json") is None
    assert da.load_json("accuracy.json", default={}) == {}
    (results_dir / "pair_summary.json").write_text("{not json")
    assert da.load_pair_summary() is None
    assert da.load_accuracy() is None


def test_missing_star_curve_returns_none(results_dir):
    # candidates.json makes results/ the source, but results/stars/ is absent
    (results_dir / "candidates.json").write_text(json.dumps(
        [{"star_id": "KIC 11904151", "period": 5.0, "t0": 1.2}]
    ))
    assert not da.is_stub()
    assert da.load_star_curve(da.load_candidates()[0]) is None


def test_missing_optional_table_returns_none(results_dir):
    (results_dir / "candidates.json").write_text(json.dumps([]))
    assert da.load_table("pair_profile.parquet") is None
