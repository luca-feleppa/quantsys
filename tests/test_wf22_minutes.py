# WF22 5-minute measures: causality, archive units, same frame as the hourly HAR-C, label kept apart.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "vol" / f"{name}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


W = _load("wf22_minutes")
HOUR = pd.Timedelta(hours=1)


def make_bars(days=45, seed=0, drop=()):
    t = pd.date_range("2020-01-01", periods=days * 288, freq="5min")
    g = np.random.default_rng(seed)
    c = 1e4 * np.exp(np.cumsum(1e-3 * g.standard_t(4, len(t))))
    o = np.r_[1e4, c[:-1]]
    b = pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.0005, "low": np.minimum(o, c) * 0.9995, "close": c, "volume": 1.0}, index=t)
    return b.drop(b.index[list(drop)])


def candles(bars):
    c = bars["close"].groupby(bars.index.floor("h")).last()
    return pd.DataFrame({"open_time": c.index.tz_localize("UTC"), "close": c.values})


GAPS = [*range(5000, 5003), *range(7000, 7040)]          # a partial hour and a halt over several hours


def test_values_do_not_depend_on_later_bars():
    bars = make_bars(drop=GAPS)
    full = W.features(bars)
    for i in np.random.default_rng(1).integers(3000, len(bars), 6):
        cut = bars.index[i]
        g = W.features(bars[bars.index + W.STEP <= cut])
        g = g[g.index + HOUR <= cut]
        assert g.index[-1] >= cut - 2 * HOUR - W.STEP * 40
        pd.testing.assert_frame_equal(g, full.loc[:g.index[-1]], check_exact=True, check_freq=False)


def test_hourly_sums_match_the_definition():
    bars = make_bars(days=2)
    h = W.hourly(bars)
    r = np.log(bars["close"]).diff().values
    k = slice(5 * 12, 6 * 12)                              # hour 5: first return from the last close of hour 4
    assert h["rv"].iloc[5] == pytest.approx((r[k] ** 2).sum())
    assert h["bv"].iloc[5] == pytest.approx(np.pi / 2 * sum(abs(r[i] * r[i - 1]) for i in range(60, 72)))
    assert h["rsneg"].iloc[5] == pytest.approx((r[k][r[k] < 0] ** 2).sum())
    assert h["rq"].iloc[5] == pytest.approx(4 * (r[k] ** 4).sum())
    assert (h["n"].iloc[0], h["n"].iloc[5]) == (11, 12)


def test_missing_bars_give_nan_and_the_gap_return_is_kept_once():
    bars, whole = make_bars(drop=GAPS), make_bars()
    f, t0 = W.features(bars), whole.index[5000].floor("h")
    assert f.index.equals(pd.date_range(whole.index[0], whole.index[-1], freq="h"))
    assert np.isnan(f.loc[t0, "m5_rv"]) and f.loc[t0, "m5_n"] == 8
    halted = whole.index[7010].floor("h")
    assert f.loc[halted, "m5_n"] == 0 and f.loc[halted, list(W.FEATURES)].isna().all()
    r = np.log(bars["close"]).diff()
    assert W.hourly(bars)["rv"].sum() == pytest.approx((r ** 2).sum())


def test_har5_is_the_hourly_frame_with_other_regressors():
    f3 = _load("fam3_judge")
    bars = make_bars(days=60, drop=GAPS)
    raw, hours = candles(bars), W.hourly(bars)
    base, h5 = f3.build_har_cj_frame(raw, f3.H, 24), W.har5_frame(raw, hours)
    assert h5.index.equals(base.index) and list(h5) == list(base) and h5["y"].equals(base["y"])
    assert not np.allclose(h5["xc_h"], base["xc_h"])
    # fed with one bar per hour, the 5m formula is the hourly one
    r = np.log(raw["close"]).diff().set_axis(hours.index)
    one = pd.DataFrame({"rv": r ** 2, "bv": np.pi / 2 * r.abs() * r.abs().shift(1)})
    same = W.har5_frame(raw, one)
    np.testing.assert_allclose(same.values, base.values, rtol=1e-9)
    f3.WINDOW_D = 20
    out = f3.refit_har(h5, h5.index[-48:])
    assert np.isfinite(out.values).all() and len(out) == 48
    with pytest.raises(RuntimeError):
        W.har5_frame(raw, hours.drop(hours.index[100]))
    # an hour without its candle moves to the next one: the longest window keeps all the variance
    gone = W.har5_frame(raw.drop(index=900), hours)
    t = gone.index[gone.index > hours.index[900]][0]
    n = raw.drop(index=900)["open_time"].dt.tz_localize(None).searchsorted(t)      # row n is hour row n + 1
    rv = hours["rv"].iloc[n - 719:n + 2].sum() * 30 / 720
    total = np.exp(gone.loc[t, "xc_m"]) + np.expm1(gone.loc[t, "xj_m"])
    assert total == pytest.approx(rv, rel=1e-6)


def test_filler_bars_of_a_halt_do_not_count_as_observations():
    bars = make_bars(days=3)
    bars.iloc[300:304, bars.columns.get_loc("volume")] = 0.0
    f = W.features(bars)
    assert f["m5_n"].iloc[25] == 8 and np.isnan(f["m5_rv"].iloc[25]) and np.isnan(f["m5_lrv_3"].iloc[26])


def test_label_is_the_future_and_cannot_pass_for_a_measure():
    bars = make_bars()
    y, x = W.label30(bars), W.hourly(bars)
    assert y["LABEL_m5_target30"].iloc[50] == pytest.approx(x["rv"].iloc[51:81].sum())
    assert y.index.name == "label_t" and not [c for c in y if c.startswith("m5_")]
    late = bars.set_axis(bars.index + pd.Timedelta(days=1810))
    assert late.index[-1] > W.LAST_LABEL and W.label30(late).index[-1] == W.LAST_LABEL


def test_archive_units_and_reserved_days():
    row = lambda ts: f"{ts},1,2,0.5,1,3,{ts},1,1,1,1,0\n"                     # noqa: E731
    ms = int(pd.Timestamp("2025-01-01").timestamp() * 1000)
    a = W.parse((row(ms) + row(ms + 300_000)).encode())
    b = W.parse((row(ms * 1000) + row((ms + 300_000) * 1000)).encode())
    pd.testing.assert_frame_equal(a, b)
    with pytest.raises(RuntimeError):
        W.parse((row(ms) + row((ms + 300_000) * 1000)).encode())
    j = W.jobs("BTCUSDT")
    assert ("monthly", "BTCUSDT", "2026-10") not in j and j[-1] == ("daily", "BTCUSDT", "2026-10-21")
    assert max(pd.Timestamp(x[2]) for x in j) < W.RESERVED
