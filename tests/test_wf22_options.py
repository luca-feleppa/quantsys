import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.special import ndtr

_s = importlib.util.spec_from_file_location("wf22_options", Path(__file__).parents[1] / "scripts/vol/wf22_options.py")
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

T0 = int(pd.Timestamp("2021-03-01", tz="UTC").timestamp() * 1000)


def coin_price(m, years, vol, call):
    d1 = (-m + 0.5 * vol ** 2 * years) / (vol * np.sqrt(years))
    d2 = d1 - vol * np.sqrt(years)
    return np.where(call, ndtr(d1) - np.exp(m) * ndtr(d2), np.exp(m) * ndtr(-d2) - ndtr(-d1))


# Four days of a random perpetual and daily expiries whose vol depends on the time to run only.
@pytest.fixture(scope="module")
def market():
    r = np.random.default_rng(1)
    ts = T0 + np.arange(4 * 1440) * W.MIN
    s = 50_000 * np.exp(np.cumsum(r.normal(0, 4e-4, len(ts))))
    perp = pd.DataFrame({"ts": ts, "open": s, "close": s, "volume": 1.0})
    rows = []
    for day in range(1, 7):
        exp = T0 + day * 24 * W.HOUR + 8 * W.HOUR
        i = np.sort(r.choice(len(ts), 6000))
        i = i[(ts[i] >= exp - 54 * W.HOUR) & (ts[i] < exp - 6 * W.HOUR)]
        k = np.round(s[i] * np.exp(r.normal(0, 0.012, len(i))) / 500) * 500
        c, h = r.random(len(i)) < 0.5, (exp - ts[i] - W.MIN) / W.HOUR
        rows.append(pd.DataFrame({"ts": ts[i], "close": coin_price(np.log(k / s[i]), h / 8760, 0.8, c), "volume": 1.0,
                                  "strike": k, "option_type": np.where(c, "call", "put"), "exp": exp}))
    return perp, pd.concat(rows, ignore_index=True)


def observations(tmp, perp, raw, monkeypatch):
    monkeypatch.setattr(W, "RAW", tmp)
    (tmp / "BTC").mkdir(parents=True, exist_ok=True)
    for e, g in raw.groupby("exp"):
        g.drop(columns="exp").to_parquet(tmp / "BTC" / f"{pd.Timestamp(e, unit='ms'):%Y%m%d_%H}.parquet")
    return W.observations("BTC", perp)


def bars():
    return pd.date_range(pd.Timestamp(T0, unit="ms"), periods=4 * 24, freq="1h")


def test_implied_vol_round_trip_and_bounds():
    m, call = np.array([-0.03, 0.0, 0.03, 0.0]), np.array([True, True, False, False])
    p = coin_price(m, 30 / 8760, 0.65, call)
    assert np.allclose(W.implied_vol(p, m, 30 / 8760 * np.ones(4), call), 0.65, atol=1e-6)
    # below intrinsic value and above the underlying
    assert np.isnan(W.implied_vol([0.01, 1.2], [-0.03, 0.0], [30 / 8760] * 2, [True, True])).all()


def test_recovers_a_known_vol(market, tmp_path, monkeypatch):
    d = W.build(observations(tmp_path, *market, monkeypatch), bars())
    v = d["iv_30h"].dropna()
    assert len(v) > 80 and np.allclose(v, 0.8, atol=1e-3)
    assert d.index.name == "t" and d.index.is_unique and (d.dtypes == "float32").all()
    assert (d["iv_age_h"].dropna() >= 0).all() and (d["iv_n"] >= 0).all()


# What a download run on this perpetual leaves on disk.
def downloaded(perp, raw):
    parts = []
    for e, g in raw.groupby("exp"):
        ins = g[["strike", "option_type"]].drop_duplicates().assign(expiration_timestamp=e, creation_timestamp=0)
        parts.append(g.merge(W.wanted(ins, perp)[["strike", "option_type"]]))
    return pd.concat(parts, ignore_index=True).sort_values(["exp", "ts"], kind="stable", ignore_index=True)


# The cut also shortens the price path that decides which strikes are downloaded.
def test_truncating_the_raw_source_changes_nothing_before_the_cut(market, tmp_path, monkeypatch):
    perp, raw = market
    raw = raw.assign(close=raw["close"] * np.random.default_rng(3).uniform(0.9, 1.1, len(raw)))
    full = W.build(observations(tmp_path / "a", perp, downloaded(perp, raw), monkeypatch), bars())
    cut = T0 + 2 * 24 * W.HOUR + 13 * W.HOUR + 17 * W.MIN
    # a candle stamped ts is complete at ts + 1 minute
    a, b = perp[perp["ts"] + W.MIN <= cut], raw[raw["ts"] + W.MIN <= cut]
    assert len(downloaded(a, b)) < (downloaded(perp, raw)["ts"] + W.MIN <= cut).sum()
    part = W.build(observations(tmp_path / "b", a, downloaded(a, b), monkeypatch), bars())
    seen = bars() + pd.Timedelta(hours=1) <= pd.Timestamp(cut, unit="ms")
    pd.testing.assert_frame_equal(full[seen], part[seen])
    assert not full[~seen].equals(part[~seen])


def test_a_candle_enters_only_once_it_is_closed():
    close = T0 + W.HOUR
    row = {"exp": T0 + 31 * W.HOUR, "call": True, "z": 0.0}
    obs = pd.DataFrame([{**row, "known": close - W.MIN, "iv": 0.5}] * 3 + [{**row, "known": close + W.MIN, "iv": 0.9}] * 9)
    d = W.build(obs, pd.date_range(pd.Timestamp(T0, unit="ms"), periods=2, freq="1h"))
    assert d["iv_30h"].iloc[0] == np.float32(0.5) and d["iv_n"].iloc[0] == 3
    assert d["iv_30h"].iloc[1] == np.float32(0.9)


def test_silence_becomes_nan_not_a_carried_value():
    obs = pd.DataFrame({"known": [T0] * 3, "exp": T0 + 40 * W.HOUR, "call": True, "z": 0.0, "iv": 0.5})
    d = W.build(obs, pd.date_range(pd.Timestamp(T0, unit="ms"), periods=20, freq="1h"))
    n = W.WINDOW_H - 1                                                    # the window is open on its old side
    assert d["iv_30h"].iloc[:n].notna().all() and d["iv_30h"].iloc[n:].isna().all() and d["iv_age_h"].max() <= W.WINDOW_H


def test_tenor_interpolation_is_linear_in_total_variance():
    v, used = W.tenor_iv(np.array([18.0, 42.0]), np.array([0.5, 0.7]))
    assert v == pytest.approx(np.sqrt((0.25 * 18 + 0.49 * 42) / 2 / 30)) and used == slice(0, 2)
    assert np.isnan(W.tenor_iv(np.array([12.0]), np.array([0.5]))[0])
    assert np.isnan(W.tenor_iv(np.array([60.0]), np.array([0.5]))[0])


def test_download_covers_every_strike_the_estimator_can_use():
    ts = T0 + np.arange(3 * 1440) * W.MIN
    s = np.linspace(50_000, 56_000, len(ts))
    perp = pd.DataFrame({"ts": ts, "open": s, "close": s})
    exp = T0 + 60 * W.HOUR
    k = np.arange(40_000, 70_000, 500.0)
    g = pd.DataFrame({"instrument_name": [f"{x}{c}" for c in "CP" for x in k], "strike": np.r_[k, k],
                      "option_type": ["call"] * len(k) + ["put"] * len(k), "expiration_timestamp": exp, "creation_timestamp": T0})
    w = W.wanted(g, perp)
    for h in (53, 30, 7):
        now = s[np.searchsorted(ts, exp - h * W.HOUR)]
        for side, sign in (("call", 1), ("put", -1)):
            otm = sign * np.log(k / now)
            need = k[(otm >= 0) & (otm <= W.band(h))]
            assert set(need) <= set(w.loc[w["option_type"] == side, "strike"])
    late = g.assign(creation_timestamp=exp - W.HOUR)
    assert W.wanted(late, perp).empty


def test_untraded_minutes_are_dropped_and_the_reserved_sample_is_never_requested(tmp_path, monkeypatch):
    asked = []

    class Reply:
        status_code = 200

        def raise_for_status(self): ...

        def json(self):
            return {"result": {"status": "ok", "ticks": [W.RESERVED - 2 * W.MIN, W.RESERVED - W.MIN], "open": [1, 1],
                               "close": [0.01, 0.01], "volume": [0.5, 0]}}

    def get(url, params, timeout):
        asked.append(params["end_timestamp"])
        return Reply()

    exp = W.RESERVED + 20 * W.HOUR
    ts = np.arange(exp - 54 * W.HOUR, W.RESERVED, W.MIN)
    ins = pd.DataFrame({"instrument_name": ["X-C"], "strike": [50_000.0], "option_type": ["call"],
                        "expiration_timestamp": [exp], "creation_timestamp": [0]})
    monkeypatch.setattr(W, "RAW", tmp_path)
    monkeypatch.setattr(W, "perpetual", lambda c: pd.DataFrame({"ts": ts, "open": 5e4, "close": 5e4}))
    monkeypatch.setattr(W, "instruments", lambda c: ins)
    monkeypatch.setattr(W, "candles", lambda n, a, b, f=W.candles: f(n, a, b, get))
    W.download("BTC", 1)
    d = pd.read_parquet(next((tmp_path / "BTC").glob("*.parquet")))
    assert len(d) == 1 and max(asked) < W.RESERVED and not list((tmp_path / "BTC").glob("*.tmp*"))
