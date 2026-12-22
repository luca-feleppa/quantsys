# Regression (2026-12-22): a market close must be visible only from the following day.
import sys
import types

import numpy as np
import pandas as pd

from quantsys import macro as M


def test_yfinance_close_is_available_the_day_after(monkeypatch):
    days = pd.date_range("2025-01-01", periods=10, freq="D")
    close = pd.DataFrame({"Close": np.arange(10.0)}, index=days)
    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(download=lambda *a, **k: close))
    monkeypatch.setattr(M.time, "sleep", lambda s: None)
    df = M.fetch_yfinance({"X": "x"}, start="2025-01-01")
    assert np.isnan(df.loc["2025-01-01", "x"])
    # any bar of 2025-01-05 sees the close of 01-04
    assert df.loc["2025-01-05", "x"] == close.loc["2025-01-04", "Close"]
    bars = pd.DataFrame({"open_time": pd.date_range("2025-01-05", periods=24, freq="h", tz="UTC")})
    assert (M.merge_macro_with_candles(bars, df).iloc[:, -1] == 3.0).all()
