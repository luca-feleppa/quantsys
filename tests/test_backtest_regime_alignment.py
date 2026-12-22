# The directional backtest may read a regime hour only after that hour has closed.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("backtest03", ROOT / "scripts/03_backtest.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)
REG = pd.Series([0, 1, 2, 0], index=pd.date_range("2024-01-01", periods=4, freq="h", tz="UTC"))


def test_hourly_bars_read_their_own_row():
    assert B.align_regimes(REG, REG.index.tz_localize(None), 60).tolist() == [0, 1, 2, 0]


def test_minute_bars_never_see_the_hour_in_progress():
    t = pd.DatetimeIndex(["2024-01-01 00:59", "2024-01-01 01:00", "2024-01-01 01:58", "2024-01-01 01:59", "2024-01-01 02:30"])
    assert B.align_regimes(REG, t, 1).tolist() == [0, 0, 0, 1, 1]
    with pytest.raises(ValueError):
        B.align_regimes(REG, t[:1] - pd.Timedelta(hours=1), 1)


def test_order_of_the_decision_bars_is_kept():
    t = REG.index[[2, 0, 1]]
    assert np.array_equal(B.align_regimes(REG, t, 60), [2, 0, 1])
