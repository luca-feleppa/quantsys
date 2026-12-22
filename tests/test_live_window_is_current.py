# The live window must be the one training would label with the next bar.
# Until 2026-12-22 build() dropped the last `forecast_horizon` rows (no target yet)
# in inference too: every live forecast read a window 30h old, and live-replay parity
# passed because both sides shared the defect. These tests compare against
# create_windows, i.e. against what the model was trained on.
import numpy as np
import pandas as pd
import pytest

from quantsys.features import FeatureBuilder, create_windows
from quantsys.model.vol_forecaster import assert_window_is_current

H, W = 30, 48
COLS = ["log_ret", "vol_std_20", "body_ratio"]


def _candles(n=1500):
    rng = np.random.default_rng(0)
    c = 100 * np.exp(np.cumsum(rng.normal(0, .005, n)))
    o = np.r_[c[0], c[:-1]]
    v = rng.uniform(1, 2, n)
    t = pd.date_range("2025-01-01", periods=n, freq="1h", tz="UTC")
    return pd.DataFrame({"open_time": t, "close_time": t + pd.Timedelta("59min"), "open": o,
                         "high": np.maximum(o, c) * 1.001, "low": np.minimum(o, c) * .999, "close": c,
                         "volume": v, "quote_vol": v * c, "trades": 10, "taker_buy_vol": v / 2,
                         "taker_buy_quote_vol": v * c / 2})


def _builder():
    return FeatureBuilder(windows=[5, 10, 20, 60], forecast_horizon=H, interval_minutes=60)


def test_inference_window_equals_the_training_window_labelled_next_bar():
    raw = _candles()
    full = _builder().build(raw, normalize=False, fit=False)
    X, _, t = create_windows(full, COLS, window_size=W)
    cut = 1200                                       # last closed bar in the live view
    live = _builder().build(raw.iloc[:cut + 1], normalize=False, fit=False, keep_unlabeled=True)
    assert live["open_time"].iloc[-1] == raw["open_time"].iloc[cut]
    i = pd.DatetimeIndex(pd.to_datetime(t, utc=True)).get_loc(raw["open_time"].iloc[cut + 1])
    np.testing.assert_allclose(live[COLS].tail(W).to_numpy(np.float32), X[i], rtol=1e-5, atol=1e-7)


def test_training_path_is_unchanged_by_default():
    raw = _candles()
    a = _builder().build(raw, normalize=False, fit=False)
    b = _builder().build(raw, normalize=False, fit=False, keep_unlabeled=True)
    assert len(b) - len(a) == H and a["target_ret"].notna().all()
    pd.testing.assert_frame_equal(a, b.iloc[:len(a)])


def test_stale_holed_or_short_window_is_refused():
    t = pd.Series(pd.date_range("2025-01-01", periods=100, freq="1h", tz="UTC"))
    assert_window_is_current(t, t.iloc[-1], W, 60)
    for bad in (t.iloc[:-H], t.drop(index=80), t.tail(W - 1), t.iloc[:0]):
        with pytest.raises(RuntimeError, match="refused"):
            assert_window_is_current(bad, t.iloc[-1], W, 60)


# Call sites: the parameter protects nothing if an inference path forgets it.
@pytest.mark.parametrize("path", ["quantsys/model/vol_forecaster.py", "scripts/vol/vol_paper_replay.py",
                                  "scripts/04_live_signals.py", "scripts/99_replay_live_vs_training.py"])
def test_every_inference_path_keeps_the_unlabeled_bars(path):
    import ast
    from pathlib import Path
    tree = ast.parse((Path(__file__).resolve().parents[1] / path).read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "build"
             and any(k.arg == "fit" for k in n.keywords)]
    assert calls
    for c in calls:
        kw = {k.arg: getattr(k.value, "value", None) for k in c.keywords}
        assert kw.get("keep_unlabeled") is True


def test_forecast_refuses_a_builder_that_returns_a_stale_tail(monkeypatch):
    from types import SimpleNamespace
    from quantsys.model import vol_forecaster as V
    raw = _candles(200)
    f = object.__new__(V.VolForecaster)
    f.candles, f.funding, f.window_size, f._canonical = raw, None, W, ["close"]
    f.ps, f.cfg = SimpleNamespace(interval_minutes=60), {"data": {}}
    f.symbol, f._refresh_candles = "X", lambda: None
    f.fb = SimpleNamespace(build=lambda c, **k: c.iloc[:-H])
    monkeypatch.setattr(V, "fetch_funding_rate", lambda *a: None)
    with pytest.raises(RuntimeError, match="forecast refused"):
        f.forecast()


# The refresh asks for every candle missing since the last one held, not a fixed 48.
@pytest.mark.parametrize("hours,at_least", [(3, 48), (100, 101)])
def test_refresh_covers_the_whole_gap(monkeypatch, hours, at_least):
    from types import SimpleNamespace
    from quantsys.model import vol_forecaster as V
    now = pd.Timestamp.now(tz="UTC").floor("h")
    held = pd.DataFrame({"open_time": pd.date_range(end=now - pd.Timedelta(hours=hours), periods=200, freq="h"), "close": 1.0})
    f, asked = object.__new__(V.VolForecaster), []

    def fetch(symbol, interval, limit):
        asked.append(limit)
        return pd.DataFrame({"open_time": pd.date_range(end=now, periods=limit, freq="h"), "close": 2.0})
    f.candles, f.symbol, f.ps, f.cfg = held, "X", SimpleNamespace(interval_minutes=60), {"data": {"interval": "1h"}}
    monkeypatch.setattr(V, "fetch_klines", fetch)
    f._refresh_candles()
    assert asked[0] >= at_least
    assert (f.candles["open_time"].diff().dropna() == pd.Timedelta(hours=1)).all() and f.candles["open_time"].iloc[-1] < now
