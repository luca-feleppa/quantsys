# PAN1: locked constants, causal inputs, panel statistic.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("pan1_judge", ROOT / "scripts" / "vol" / "pan1_judge.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
LAY = {"builder": dict(vp_bins=30, vp_lookback=240, windows=[5, 10, 20, 60], lag_periods=5, vp_stride=5, frac_diff_d=0.4,
                       forecast_horizon=30, use_revin=False, use_har_cj=False),
       "features": ["close", "log_ret", "vol_std_20", "funding_rate"], "n_dynamic": 3}


def candles(n=2500, seed=0, start="2024-11-01"):
    g = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(g.normal(0, 0.005, n)))
    o = np.r_[100, c[:-1]]
    v = g.uniform(10, 20, n)
    t = pd.date_range(start, periods=n, freq="h", tz="UTC")
    return pd.DataFrame({"open_time": t, "close_time": t + pd.Timedelta("59min"), "open": o, "high": np.maximum(o, c) * 1.001,
                         "low": np.minimum(o, c) * 0.999, "close": c, "volume": v, "quote_vol": v * c, "trades": 100,
                         "taker_buy_vol": v / 2, "taker_buy_quote_vol": v * c / 2})


def funding():
    t = pd.date_range("2024-10-01", periods=500, freq="8h", tz="UTC")
    return pd.DataFrame({"open_time": t, "funding_rate": np.random.default_rng(1).normal(1e-4, 1e-5, len(t))})


def test_preregistered_constants():
    assert P.COINS == ("ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT", "ADAUSDT", "AVAXUSDT", "LTCUSDT", "ETCUSDT", "LINKUSDT")
    assert P.SPLITS == {"val": ("2025-01-26", "2025-10-08"), "test": ("2025-10-21 02:00", "2026-10-20 12:00")}
    assert (P.SCREEN, P.MATERIAL) == ({"A1": 0.97, "A2": 0.98, "A3": 0.98}, {"A1": 0.95, "A2": 0.97, "A3": 0.97})
    assert P.PAIRS == {"A1": ("zero", "wls"), "A2": ("pool", "own"), "A3": ("pool_mkt", "pool")}
    assert (P.M_FAMILY, P.ALPHA, P.WARMUP_D, P.PATIENCE, P.MARKET_H) == (3, 0.05, 180, 100, (1, 6, 24, 120, 720))


def test_no_target_reaches_the_reserved_sample_or_the_output_period():
    last = pd.Timestamp(P.SPLITS["test"][1], tz="UTC") - pd.Timedelta(hours=1)
    assert last + pd.Timedelta(hours=P.C1.REALIZED_H) < P.RESERVED
    t = P.train_index(pd.date_range("2025-01-01", "2025-03-01", freq="h"))
    assert t[-1] + pd.Timedelta(hours=P.C1.REALIZED_H) <= P.TRAIN_END < pd.Timestamp(P.SPLITS["val"][0])


# Changing every candle from T on must leave the inputs of all labels up to T untouched (the label bar
# itself is not an input), and the training scaler too.
def test_inputs_ignore_the_future():
    raw, cut = candles(), 2200
    other = raw.copy()
    cols = ["open", "high", "low", "close", "volume", "quote_vol", "taker_buy_vol", "taker_buy_quote_vol"]
    other.loc[cut:, cols] *= 3.0
    a, b = (P.inputs(r, funding(), LAY) for r in (raw, other))
    t = pd.DatetimeIndex(raw["open_time"].dt.tz_localize(None))
    assert t[cut] > P.TRAIN_END + pd.Timedelta(hours=31)
    pd.testing.assert_frame_equal(a["x"].loc[: t[cut]], b["x"].loc[: t[cut]])
    assert (a["center"], a["scale"]) == (b["center"], b["scale"])
    assert not np.allclose(a["x"].loc[t[cut + 1]], b["x"].loc[t[cut + 1]], equal_nan=True)   # the change is visible one bar later


def frame(y, **k):
    return pd.DataFrame({"y": y, **k}, index=pd.date_range("2025-02-01", periods=len(y), freq="h"))


def test_panel_loss_is_the_mean_over_coins_of_the_seed_average():
    g = np.random.default_rng(0)
    y1, y2 = g.normal(size=400), g.normal(size=400)
    fr = {"a": frame(y1, own_0=y1 + .1, own_1=y1 + .3, wls=y1), "b": frame(y2, own_0=y2, own_1=y2, wls=y2)}
    q = lambda e: np.exp(-e) + e - 1                                    # QLIKE of a log error e
    assert P.panel_loss(fr, "own", fr["a"].index) == pytest.approx(np.full(400, q(.2) / 2))
    assert P.panel_loss(fr, "own", fr["a"].index, drop=0) == pytest.approx(np.full(400, q(.3) / 2))
    assert P.seed_var(fr, "wls", fr["a"].index) == 0 and P.seed_var(fr, "own", fr["a"].index) > 0


def test_pool_columns_do_not_mix_with_the_market_model():
    f = frame(np.zeros(3), pool_0=0.0, pool_1=0.0, pool_mkt_0=1.0, pool_mkt_1=1.0)
    assert P.member_cols(f, "pool") == ["pool_0", "pool_1"] and P.member_cols(f, "pool_mkt") == ["pool_mkt_0", "pool_mkt_1"]


def test_compare_sees_a_better_forecast_and_not_a_copy():
    g = np.random.default_rng(3)
    y = g.normal(size=3000)
    n = g.normal(size=3000)
    fr = {"a": frame(y, good=y + .2 * n, bad=y + .6 * n)}
    r = P.compare(fr, "good", "bad", fr["a"].index)
    assert r["ratio"] < 0.3 and r["p_one_sided"] < 1e-6 and P.compare(fr, "bad", "good", fr["a"].index)["p_one_sided"] > 0.99


def test_trees_learn_a_known_signal_and_stop():
    g = np.random.default_rng(0)
    t = pd.date_range("2022-01-01", "2024-12-31", freq="6h")
    X = g.normal(size=(len(t), 4)).astype(np.float32)
    r = np.exp(0.8 * (X[:, 0] > 0)) * g.gamma(5, 1 / 5, len(t))
    p, n = P.trees(X, r, t, {"o": np.array([[1, 0, 0, 0], [-1, 0, 0, 0]], np.float32)})
    assert 1 <= n < P.TB.MAX_ITER and p["o"].shape == (P.TB.SEEDS, 2)
    assert (p["o"][:, 0] - p["o"][:, 1]).mean() > 0.5


def test_the_test_split_needs_an_advanced_val(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "OUT", tmp_path)
    (tmp_path / "pan1_check.json").write_text('{"verdict": "REPRODUCED"}')
    with pytest.raises(SystemExit):
        P.judge("test")
    (tmp_path / "pan1_val.json").write_text('{"advanced": []}')
    with pytest.raises(SystemExit):
        P.judge("test")


# A row is on the floor only when the daily fit gives nothing above the smallest variance of its window.
def test_floor_is_the_window_minimum_seen_by_the_daily_fit():
    i = pd.date_range("2020-01-01", periods=24 * 60, freq="h")
    y = np.random.default_rng(0).normal(size=len(i))
    y[1000] = -9.0
    f = P.har_floor(pd.DataFrame({"y": y}, index=i), i[900:1100])
    seen = i[900:1100].floor("D") - pd.Timedelta(hours=P.F3.EMBARGO_H) >= i[1000]
    assert (f[seen] == -9.0).all() and (f[~seen] > -9.0).all() and seen.any() and (~seen).any()
