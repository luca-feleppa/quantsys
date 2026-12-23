# CONF1 (pre-reg 2026-12-23): frozen constants, no reading before its date, no reading on altered files.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("conf1_judge", ROOT / "scripts/vol/conf1_judge.py")
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)


def test_preregistered_constants():
    assert (J.START, J.END) == ("2026-10-22", "2027-10-22")
    assert (J.ALPHA, J.CLAIM, J.MATERIAL, J.MIN_COVERAGE, J.SAME) == (0.05, 0.95, 0.97, 0.90, 0.005)
    assert J.TESTS == {"H1": ("g3", "wls", 0.95), "H2": ("g3", "nn", 0.97), "H3": ("nn", "wls", 0.95)}


def test_the_reading_opens_only_when_its_last_label_is_realized():
    assert not J.due(pd.Timestamp("2027-10-23 06:00", tz="UTC"))
    assert J.due(pd.Timestamp("2027-10-23 07:00", tz="UTC"))


def test_a_changed_or_missing_file_stops_the_judge(tmp_path):
    (tmp_path / "a.pt").write_bytes(b"weights")
    ref = {"a.pt": J.sha(tmp_path / "a.pt")}
    J.assert_frozen(tmp_path, ref)
    (tmp_path / "a.pt").write_bytes(b"other")
    with pytest.raises(SystemExit):
        J.assert_frozen(tmp_path, ref)
    with pytest.raises(SystemExit):
        J.assert_frozen(tmp_path, {"b.pt": "0"})


def test_committed_hashes_cover_every_member():
    files = json.loads((ROOT / "results/vols/conf1_freeze.json").read_text(encoding="utf-8"))["files"]
    assert sum(n.startswith("network/best_model_") for n in files) == J.CM.SEEDS
    assert {"g2_trees.joblib", "reference.parquet", "layout.json", "network/pipeline_state.pkl"} <= set(files)


def test_labels_across_a_missing_candle_are_dropped():
    times = pd.date_range("2030-01-01", periods=600, freq="h").delete(300)
    t = pd.DatetimeIndex(times[150:560])
    kept = t[J.whole(times, t)]
    hole = pd.Timestamp("2030-01-01") + pd.Timedelta(hours=300)
    assert ((kept + pd.Timedelta(hours=30) < hole) | (kept - pd.Timedelta(hours=120) > hole)).all()
    assert len(t) - len(kept) == 150                      # 120 bars of window and 30 of target, minus the hole itself


def test_a_silent_funding_source_stops_the_judge():
    f = pd.DataFrame({"open_time": pd.date_range("2029-12-01", "2030-03-01", freq="8h", tz="UTC", inclusive="left")})
    J.assert_funding(f, "2030-01-01", "2030-03-01")
    with pytest.raises(SystemExit):
        J.assert_funding(f, "2030-01-01", "2030-03-03")
    with pytest.raises(SystemExit):
        J.assert_funding(f.drop(index=150), "2030-01-01", "2030-03-01")

def _frame(noise_g3, noise_nn, noise_wls, n=4368):
    g = np.random.default_rng(0)
    y = g.normal(-7, 1, n)
    f = pd.DataFrame({"y": y}, index=pd.date_range("2030-01-01", periods=n, freq="h"))
    for k, s in {"g3": noise_g3, "nn": noise_nn, "wls": noise_wls, "g2": noise_g3}.items():
        f[k] = y + g.normal(0, s, n)
    return f


def test_hypotheses_are_tested_in_order():
    outcomes = lambda r: [r[h]["outcome"] for h in ("H1", "H2", "H3")]      # noqa: E731
    assert outcomes(J.judge(_frame(.3, .4, .8))) == ["PASS", "PASS", "PASS"]
    assert outcomes(J.judge(_frame(.4, .4, .8))) == ["PASS", "FAIL", "NOT_TESTED"]
    r = J.judge(_frame(.8, .3, .8))                         # H3 alone would pass: it is not tested
    assert outcomes(r) == ["FAIL", "NOT_TESTED", "NOT_TESTED"] and r["H3"]["ratio"] < J.CLAIM and r["verdict"] == "FAIL"


def test_dropped_hours_are_listed_as_spans():
    grid = pd.date_range("2026-11-01", periods=48, freq="h")
    used = grid.delete([3, 4, 5, 20])
    assert J.dropped(grid, used) == [["2026-11-01 03:00:00", "2026-11-01 05:00:00", 3], ["2026-11-01 20:00:00", "2026-11-01 20:00:00", 1]]
    assert J.dropped(grid, grid) == []
