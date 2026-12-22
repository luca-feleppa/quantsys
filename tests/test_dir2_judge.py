# DIR2 (pre-reg 2026-12-22): frozen constants and a fill model that never flatters the strategy.
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/research"))
_s = importlib.util.spec_from_file_location("dir2_judge", ROOT / "scripts/research/dir2_judge.py")
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)


def test_preregistered_constants():
    assert (J.WAIT, J.MAKER, J.TAKER, J.GATE_T, J.ALPHA, J.M_FAMILY, J.MIN_FILLS) == (5, 0.0, 4e-4, 1.5, 0.05, 6, 200)
    assert J.RULES == ("M1_15", "M1_30", "M1_60", "M2_15", "M2_30", "H2_60")


def _flat(n=60, p=100.0):
    return np.full(n, p), np.full(n, p), np.full(n, p)


def test_touching_the_limit_is_not_a_fill():
    low, high, close = _flat()
    e = J.execute(low, high, close, np.array([10]), np.array([1.0]), 15)
    assert not e["filled"][0]
    low[13] = 99.8                                                     # trades through the bid
    e = J.execute(low, high, close, np.array([10, 10]), np.array([1.0, -1.0]), 15)
    assert e["filled"].tolist() == [True, False]
    low[13], low[11] = 100.0, 99.0                                     # the bar the price is read from does not count
    assert not J.execute(low, high, close, np.array([10]), np.array([1.0]), 15)["filled"][0]


def test_exit_pays_the_taker_fee_when_the_order_is_not_reached():
    low, high, close = _flat()
    low[13] = 99.8
    close[31:] = 99.0                                                  # price falls after the horizon
    high[27:] = 100.0
    e = J.execute(low, high, close, np.array([10]), np.array([1.0]), 15)
    assert e["exit_taker"][0] and np.isclose(e["gross"][0], np.log(99 / 100))
    s = J.stats_of(e, pd.DatetimeIndex(["2024-01-01"]), 15, J.MAKER, J.TAKER)
    assert np.isclose(s["net_bps"], (np.log(.99) - 4e-4) * 1e4)


def test_random_sides_lose_on_a_random_walk():
    g = np.random.default_rng(0)
    steps = g.normal(0, 2e-4, (60000, 10))
    path = 50000 * np.exp(np.cumsum(steps.ravel())).reshape(steps.shape)
    i = np.arange(10, 59000, 15)
    e = J.execute(path.min(1), path.max(1), path[:, -1], i, g.choice([-1.0, 1.0], len(i)), 15)
    assert 0.3 < e["filled"].mean() < 1 and e["gross"][e["filled"]].mean() < 0
