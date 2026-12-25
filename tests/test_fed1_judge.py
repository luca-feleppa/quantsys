# FED1: locked constants, an entry that cannot see the announcement day, the sign of the trade, three verdicts, locked files.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("fed1_judge", ROOT / "scripts" / "research" / "fed1_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)


def test_preregistered_constants():
    assert (K.SPAN, K.LATE, K.END) == (("2022-05-01", "2026-09-30"), "2024-09-01", "2026-10-21")
    assert (K.HOLD, K.MIN_MOVE, K.COST, K.ALPHA, K.MIN_TRADES, K.STRONG) == (4, 2.0, 4.0, 0.05, 24, 26.0)


@pytest.fixture
def world(monkeypatch):
    d = pd.bdate_range("2024-01-01", "2024-03-29")
    fx, y = pd.Series(0.0, index=d), pd.Series(400.0, index=d)
    monkeypatch.setattr(K, "meetings", lambda: pd.DatetimeIndex(["2024-01-31", "2024-03-20"]))
    monkeypatch.setattr(K, "dollar", lambda: fx)
    monkeypatch.setattr(K, "yields", lambda: y)
    return fx, y


def test_entry_is_the_day_after_and_exit_four_fixings_later(world):
    fx, y = world
    y.loc["2024-01-31":] += 10
    y.loc["2024-03-20":] += 1                                           # below the minimum move: no trade
    r = K.trades()
    assert list(r.index) == [pd.Timestamp("2024-01-31")] and r["signal"].iloc[0] == 10
    assert (r["entry"].iloc[0], r["exit"].iloc[0], r["before"].iloc[0]) == tuple(map(pd.Timestamp, ("2024-02-01", "2024-02-07", "2024-01-31")))


def test_higher_yields_sell_the_basket(world):
    fx, y = world
    y.loc["2024-01-31":] += 10
    fx.loc["2024-02-02":] -= 30                                         # the dollar strengthens after the entry
    assert K.profit(K.trades(), "entry", "exit").tolist() == [30.0]
    y.loc["2024-01-31":] -= 20
    assert K.profit(K.trades(), "entry", "exit").tolist() == [-30.0]


def test_three_verdicts():
    when = pd.date_range("2022-05-04", "2026-09-16", periods=29)
    x = np.tile([-60.0, 60.0], 15)[:29]
    assert K.judge(pd.Series(x + 60, index=when))["verdict"] == "PASS"
    assert K.judge(pd.Series(x - 10, index=when))["verdict"] == "REFUTED"
    assert K.judge(pd.Series(3 * x + 20, index=when))["verdict"] == "NOT_SHOWN"
    late = pd.Series(x + 90, index=when)
    late[late.index >= K.LATE] = -10.0
    assert K.judge(late)["verdict"] != "PASS"


def test_changed_files_stop_the_judge(tmp_path, monkeypatch):
    for n in K.SHA:
        (tmp_path / n).write_text("x")
    monkeypatch.setattr(K, "HOME", tmp_path)
    monkeypatch.setattr(K, "YIELDS", tmp_path / "gsw.csv")
    for stage in (K.count, K.read):
        with pytest.raises(SystemExit, match="registered"):
            stage()
