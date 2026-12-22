# CM1 (pre-reg 2026-12-22): frozen constants, a macro scaler blind to val and test, disjoint seed groups.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("cm1_judge", ROOT / "scripts/vol/cm1_judge.py")
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)


def test_preregistered_constants():
    assert (J.SEEDS, J.GROUP, J.CLAIM, J.SCREEN, J.ALPHA) == (20, 5, 0.95, 0.97, 0.05)


def test_macro_scaler_does_not_see_days_after_training():
    g = np.random.default_rng(0)
    m = pd.DataFrame(g.normal(size=(500, 4)), index=pd.date_range("2023-01-01", periods=500))
    end = m.index[299]
    a = J.fit_scaler(m, end)
    late = m.copy()
    late.iloc[300:] *= 100
    b = J.fit_scaler(late, end)
    assert np.array_equal(a.center_, b.center_) and np.array_equal(a.scale_, b.scale_)


def test_market_block_uses_the_previous_day():
    days = pd.date_range("2024-01-01", periods=5)
    mf = pd.DataFrame({"cpi": np.arange(5.0), J.LAG.FIRST_MARKET: np.arange(5.0)}, index=days)

    class Same:
        transform = staticmethod(lambda x: x)
    t = pd.DatetimeIndex(["2024-01-04 00:00", "2024-01-04 23:00"])
    x = J.LAG.macro_block(mf, list(mf.columns), Same, t, 1)
    assert (x[:, 0] == 3).all() and (x[:, 1] == 2).all()


def test_aligned_windows_end_one_bar_later_with_the_same_rows():
    rows = np.arange(40.0)[:, None]
    w = np.stack([rows[i:i + 5] for i in range(30)])
    X = {"train": w[:18], "val": w[18:25], "test": w[25:]}
    a = J.align_windows(X)
    assert all(a[s].shape == X[s].shape for s in X)
    assert np.array_equal(np.concatenate(list(a.values()))[:-1], w[1:]) and np.array_equal(a["test"][-1], w[-1])
    X["val"] = np.delete(X["val"], 3, axis=0)                           # a hole is not tolerated outside training
    with pytest.raises(SystemExit):
        J.align_windows(X)


def test_an_unfinished_arm_stops_without_a_report(tmp_path, monkeypatch):
    monkeypatch.setattr(J, "SANDBOX", tmp_path)
    with pytest.raises(SystemExit):
        J.members("pit", "val")


def test_seed_groups_are_disjoint_and_complete():
    f = np.arange(20.0)[:, None]
    assert [float(x[0]) for x in J.groups(f)] == [2.0, 7.0, 12.0, 17.0]
