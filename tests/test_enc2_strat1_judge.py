# Known-answer tests for the ENC2/STRAT1 judge: no future row may move a forecast or a
# rebuilt IV, trade signs must match the payoff, constants are the pre-registered ones.
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_D = Path(__file__).resolve().parents[1] / "scripts" / "vol"


def _load(n):
    s = importlib.util.spec_from_file_location(n, _D / f"{n}.py")
    m = importlib.util.module_from_spec(s)
    sys.modules[n] = m
    s.loader.exec_module(m)
    return m


J, IV = _load("enc2_strat1_judge"), _load("iv30_from_trades")


def test_preregistered_constants():
    assert (J.VAL, J.TEST) == (("2025-01-23 21:00", "2025-10-21 00:00"), ("2025-10-21 02:00", "2026-06-16 00:00"))
    assert (J.MIN_COVERAGE, J.CONTROL_T, J.ALPHA, J.MATERIALITY) == (0.95, 3.0, 0.05, 0.95)
    assert (J.SLIP, J.FEE_LEG, J.FEE_CAP, J.EDGE, J.DEV_T, J.WARMUP_DAYS) == (0.07, 0.0003, 0.125, 0.23, 1.0, 60)
    assert len(J.FAMILY) == 5 and J.RESERVED_FROM == pd.Timestamp("2026-10-20", tz="UTC")
    assert (IV.WINDOW_H, IV.BAND, IV.MIN_TRADES, IV.TENOR) == (3, 0.01, 3, 30.0)


def _df(n=24 * 120, seed=0):
    r = np.random.default_rng(seed)
    x = pd.Series(r.normal(size=n)).rolling(24, min_periods=1).mean().values
    return pd.DataFrame({"y": -7 + 2 * x + r.normal(0, .1, n), "iv": x},
                        index=pd.date_range("2025-01-23", periods=n, freq="1h", tz="UTC"))


def test_expanding_forecast_ignores_everything_not_yet_realized():
    a = _df()
    t = a.index[24 * 90]
    b = a.copy()
    b.loc[b.index > t - pd.Timedelta(hours=J.H), "y"] = 99.0     # targets still open at t
    fa, fb = J.expanding(a, ["iv"]), J.expanding(b, ["iv"])
    pd.testing.assert_frame_equal(fa[fa.index <= t], fb[fb.index <= t])
    assert fa.index[0] >= a.index[0] + pd.Timedelta(days=54)
    assert np.corrcoef(fa["yhat"], a["y"].reindex(fa.index))[0, 1] > 0.9


def test_iv30_recovers_flat_vol_and_never_reads_later_trades():
    t0 = pd.Timestamp("2025-03-03 02:00", tz="UTC")
    ts = pd.date_range(t0 - pd.Timedelta(hours=2), periods=40, freq="5min")
    d = pd.DataFrame({"ts": ts, "exp": t0 + pd.Timedelta(hours=30), "m": 0.002, "iv": 50.0})
    late = d.assign(ts=d["ts"] + pd.Timedelta(hours=3), iv=300.0)   # a majority if ever read
    d.loc[d["ts"] > t0, "iv"] = 300.0
    d = pd.concat([d, late, late, late])
    assert IV.build(d, pd.DatetimeIndex([t0]))["iv30"].iloc[0] == pytest.approx(50.0)
    assert np.isnan(IV.interp_iv(np.array([100.0]), np.array([50.0])))
    # total variance is linear between the two expiries
    assert IV.interp_iv(np.array([20.0, 40.0]), np.array([60.0, 40.0])) == pytest.approx(
        np.sqrt((.36 * 20 + .16 * 40) / 2 / 30) * 100)


def test_straddle_price_and_signal_side():
    p = J.black_straddle(np.array([100.0]), np.array([100.0]), np.array([0.03]))[0]
    assert p == pytest.approx(0.03 * np.sqrt(2 / np.pi), rel=1e-3)
    ix = pd.date_range("2025-05-01 02:00", periods=3, freq="1D", tz="UTC")
    tr = pd.DataFrame({"iv": 0.0, "short": 1.0, "long": -1.0}, index=ix)
    fc = pd.DataFrame({"yhat": [-0.5, 0.0, 0.5], "s2": 0.0}, index=ix)
    r = J.signal_pnl(tr, fc)
    assert list(r) == [1.0, -1.0] and list(r.index) == [ix[0], ix[2]]


def test_stage_is_refused_twice_and_test_needs_val_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(J, "OUT", tmp_path)
    (tmp_path / "enc2_enc2-val.json").write_text('{"verdict": "FAIL"}')
    with pytest.raises(SystemExit, match="read once"):
        J.run("enc2-val", Path("x"))
    with pytest.raises(SystemExit, match="not authorized"):
        J.run("enc2-test", Path("x"))


# Synthetic working directory: the real loaders, alignment and fits, no real data.
@pytest.fixture
def world(tmp_path, monkeypatch):
    (tmp_path / "data" / "iv_hist").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    t = pd.date_range("2024-06-01", "2026-10-30", freq="1h", tz="UTC")
    r = np.random.default_rng(1).normal(0, .004, len(t))
    raw = pd.DataFrame({"open_time": t, "close": 100 * np.exp(np.cumsum(r))})
    ticks = pd.date_range("2024-12-01", "2026-10-29", freq="1h", tz="UTC")
    pd.DataFrame({"tick": ticks, "iv30": 50.0}).to_parquet("data/iv_hist/iv30_trades.parquet")
    monkeypatch.setattr(J, "nn_forecast", lambda s: pd.Series(0.0, index=ticks))

    def write(df):
        df.to_parquet("data/raw_candles.parquet")
    write(raw)
    return raw, write


def test_frame_target_starts_at_the_tick_and_reserved_rows_are_out(world):
    raw, _ = world
    df = J.frame()
    c = raw.set_index("open_time")["close"]
    k = pd.Timestamp("2025-05-05 10:00", tz="UTC")
    fut = np.log(c / c.shift(1)).loc[k:k + pd.Timedelta(hours=J.H - 1)]
    assert len(fut) == J.H and df.loc[k, "y"] == pytest.approx(np.log((fut ** 2).sum()), abs=1e-6)
    assert df.index.max() + pd.Timedelta(hours=J.H) <= J.RESERVED_FROM


def test_har_c_uses_only_past_bars_and_is_fitted_on_train_only(world):
    raw, write = world
    a = J.frame()["harc"]
    k = pd.Timestamp("2025-02-10 00:00", tz="UTC")
    shocked = raw.copy()
    late = shocked["open_time"] >= k
    shocked.loc[late, "close"] *= np.exp(np.random.default_rng(2).normal(0, .1, late.sum()))
    write(shocked)
    b = J.frame()["harc"]
    pd.testing.assert_series_equal(a[a.index <= k], b[b.index <= k])
    assert abs(a[b.index > k + pd.Timedelta(days=2)] - b[b.index > k + pd.Timedelta(days=2)]).max() > .1


def test_carry_and_trend_decide_before_they_earn(world):
    t = pd.date_range("2024-06-01", "2025-06-01", freq="1h", tz="UTC")
    _, write = world
    px = pd.DataFrame({"open_time": t, "close": 100 * np.exp(np.arange(len(t)) * 1e-4 + .002 * np.sin(np.arange(len(t))))})
    fr = pd.DataFrame({"open_time": pd.date_range("2024-06-01", "2025-06-01", freq="8h", tz="UTC"), "funding_rate": 2e-4})
    pd.DataFrame({"fed_funds": [4.0]}, index=[pd.Timestamp("2024-05-01")]).to_parquet("data/macro_fred.parquet")
    sun = pd.Timestamp("2025-03-02", tz="UTC")
    assert sun.dayofweek == 6

    def run(p, f):
        write(p)
        f.to_parquet("data/funding_rate.parquet")
        return J.daily_long_history()
    base = run(px, fr)
    crash, bad = px.copy(), fr.copy()
    crash.loc[crash["open_time"] >= sun, "close"] *= 0.5            # Sunday close flips the 28d sign
    bad.loc[bad["open_time"] == sun, "funding_rate"] = -0.05        # flips the 7d mean
    hit = run(crash, bad)
    w = base.loc[sun, "trend"] / base.loc[sun, "mkt"]
    assert w > 0.1 and hit.loc[sun, "trend"] / hit.loc[sun, "mkt"] == pytest.approx(w)
    # it pays the whole shock, then the exit: a rule that saw it coming would not
    assert hit.loc[sun, "carry"] - base.loc[sun, "carry"] < (-0.05 - 2e-4) / 1.2
