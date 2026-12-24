# CROSS22: locked constants, screening on 2021 only, alignment that ignores the future, outcomes that can go both ways.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("cross22_judge", ROOT / "scripts" / "vol" / "cross22_judge.py")
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
P, W = C.P, C.W


def test_preregistered_constants():
    assert C.PAIRS == ("ETHBTC", "BNBBTC", "ADABTC", "DOTBTC", "LTCBTC", "SOLBTC", "LINKBTC", "MATICBTC")
    assert C.TOKENS == ("EURUSDT", "PAXGUSDT") and C.END < P.RESERVED
    assert C.GROUPS == {"H1": (C.PAIRS, ("2022-01-01", "2025-01-01"), 7, 7), "tokens": (C.TOKENS, ("2022-07-01", "2024-01-01"), 2, 2)}
    assert (C.MATERIAL, C.ALPHA, C.MIN_COVERAGE, C.MAX_FLOOR) == (0.95, 0.05, 0.90, 0.001)
    assert (C.SCREEN, C.MAX_TICK, C.MAX_IDLE, C.MAX_HOLE_H, C.N_PAIRS) == (("2021-01-01", "2022-01-01"), 0.03, 0.001, 48, 8)
    assert W.COSINES == 50


def candles(step: int, start="2020-06-01", hours=24 * 640, seed=0):
    g, t = np.random.default_rng(seed), pd.date_range(start, periods=hours, freq="h", tz="UTC")
    q = np.rint(100_000 * np.exp(np.cumsum(g.normal(0, 0.005, hours))) / step) * step / 1e8
    return pd.DataFrame({"open_time": t, "open": q, "high": q, "low": q, "close": q, "trades": 10})


def test_the_screen_rejects_a_coarse_price_step_and_reads_only_2021():
    fine, coarse = candles(1), candles(100)
    a, b = C.screen_one(fine), C.screen_one(coarse)
    assert a["kept"] and not b["kept"]
    assert b["tick_over_vol"] / a["tick_over_vol"] == pytest.approx(100, rel=0.1)
    later = fine["open_time"] >= pd.Timestamp("2022-01-01", tz="UTC")
    assert later.any()
    assert C.screen_one(fine.assign(close=fine["close"].where(~later, 9.0), trades=fine["trades"].where(~later, 0))) == a


def inputs(level=0.0, n=24 * 60, seed=0):
    g, t = np.random.default_rng(seed), pd.date_range("2021-01-01", periods=n, freq="h")
    s = np.exp(level / 2)
    return pd.DataFrame({"vol_std_5": s * g.lognormal(size=n), "hour_sin": np.sin(2 * np.pi * t.hour / 24), "lrv_24": level + g.normal(size=n),
                         "constant": 1.0, "y": 0.0, "wls": 0.0, "wls_lag": 0.0, "on_floor": False, "moves": 30.0}, index=t)


# Two assets that differ only in the level of volatility become the same asset; later rows do not move the scale.
def test_alignment_removes_the_level_and_is_causal():
    a, b = inputs(), inputs(level=-4.0)
    train = a.index[: 24 * 30]
    x = C.align(a, train)
    assert np.allclose(x, C.align(b, train), atol=1e-4) and np.isfinite(x).all() and x.shape[1] == 4
    assert np.allclose(x[:, 1], a["hour_sin"], atol=1e-6)
    late = a.copy()
    late.loc[late.index > train[-1], ["vol_std_5", "lrv_24"]] = 99.0
    assert np.array_equal(C.align(late, train)[: len(train)], x[: len(train)])


def test_calendar_har_learns_the_weekend_from_training_rows_only():
    t = pd.date_range("2021-01-04", periods=24 * 70, freq="h")
    d = pd.DataFrame({"wls_lag": -8.0, "y": np.where(t.dayofweek >= 5, -10.0, -8.0)}, index=t)
    a, b = t[: 24 * 56], t[24 * 56:]
    d.loc[b, "y"] = 50.0
    assert np.allclose(C.calendar_har(d, a, b), np.where(b.dayofweek >= 5, -10.0, -8.0))


def test_a_window_without_price_changes_or_a_long_hole_stops_the_run(monkeypatch):
    raw = candles(1, hours=24 * 60).assign(quote_vol=1.0, taker_buy_quote_vol=1.0)
    monkeypatch.setattr(W, "base_frame", lambda r, f, lay: pd.DataFrame({"funding_rate_dev": 0.0, "lrv_1": 0.0}, index=r["open_time"].dt.tz_localize(None)))
    assert list(C.frame(raw, True, {})) == ["lrv_1", "moves"]
    with pytest.raises(SystemExit):
        C.frame(raw.drop(raw.index[100:160]), True, {})
    raw.loc[200:240, "close"] = raw.loc[200, "close"]
    with pytest.raises(SystemExit):
        C.frame(raw, True, {})


# ---- judge ------------------------------------------------------------------------------------------

# A true null with 30-hour overlap and a slower component: about 5% of rejections. Bartlett at lag 30 gives more.
def test_size_of_the_test_on_overlapping_gaps():
    from scipy import stats                                             # noqa: PLC0415
    g, n, cosine, bartlett = np.random.default_rng(3), 9000, [], []
    for _ in range(300):
        e = np.convolve(g.normal(size=n + 29), np.ones(30), "valid") + 0.5 * np.convolve(g.normal(size=n + 239), np.ones(240) / 3, "valid")
        cosine.append(e.mean() / np.sqrt(C.long_run(e)))
        bartlett.append(C.F3.diebold_mariano(e, np.zeros(n), h=30, lag=30)["dm_hln"])
    size = (np.array(cosine) < stats.t.ppf(0.05, W.COSINES)).mean()
    assert 0.02 < size < 0.09 and (np.array(bartlett) < -1.645).mean() > size


def test_one_asset_gives_the_same_numbers_as_wf22(short, monkeypatch):
    monkeypatch.setattr(W, "SHORT", 0)                                  # this gate was read with 50 transforms at any length
    f = frames({"H1": 0.6, "tokens": 0.6})["ETHBTC"]
    a, b = C.compare({"x": f}, "ml", "wls", f.index), W.compare(f, "ml", "wls", f.index)
    assert all(a[k] == pytest.approx(b[k], rel=1e-9) for k in b)


@pytest.fixture
def short(monkeypatch):                                                 # same gate on fewer hours, to keep the tests fast
    monkeypatch.setattr(C, "GROUPS", {h: (g[0], span, *g[2:]) for (h, g), span in zip(C.GROUPS.items(), (("2022-01-01", "2022-05-01"), ("2022-07-01", "2022-10-01")))})


def frames(ml, wls=0.7, naive=1.5):
    g, out = np.random.default_rng(0), {}
    for h, (assets, span, *_) in C.GROUPS.items():
        t = pd.date_range(*span, freq="h", inclusive="left")
        for s in assets:
            y, e = g.normal(-9, 1, len(t)), g.normal(size=len(t))
            f = {"y": y, "wls": y + wls * e, "naive": y + naive * e, "cal": y + wls * e, "on_floor": False, "moves": 30.0}
            out[s] = pd.DataFrame(f | {f"ml_{i}": y + ml[h] * e + g.normal(0, .02, len(t)) for i in range(5)}, index=t)
    return out


def test_passes_only_where_the_trees_are_better_on_the_pairs(short):
    assert C.judge(frames({"H1": 0.5, "tokens": 0.8}))["verdict"] == "PASS"
    assert C.judge(frames({"H1": 0.8, "tokens": 0.5}))["verdict"] == "NOT_SHOWN"      # the tokens never decide


def test_a_gain_the_calendar_explains_is_flagged(short):
    fr = frames({"H1": 0.5, "tokens": 0.5})
    assert C.judge(fr)["H1"]["beyond_the_calendar"]
    for s in C.PAIRS:
        fr[s]["cal"] = fr[s]["ml_0"]
    r = C.judge(fr)
    assert r["verdict"] == "PASS" and not r["H1"]["beyond_the_calendar"]


def test_a_significant_but_small_gain_is_not_a_pass(short):
    r = C.judge(frames({"H1": 0.69, "tokens": 0.69}))["H1"]
    assert r["p_one_sided"] < 0.01 and r["ratio"] > C.MATERIAL and r["outcome"] == "NOT_SHOWN"


def test_a_delisted_pair_keeps_the_hours_and_two_missing_pairs_do_not(short):
    fr = frames({"H1": 0.5, "tokens": 0.5})
    fr["MATICBTC"] = fr["MATICBTC"][:"2022-04-10"]
    r = C.judge(fr)["H1"]
    assert r["coverage"] == 1.0 and r["hours_with_all"] == 100 * 24 and r["outcome"] == "PASS"
    fr["SOLBTC"] = fr["SOLBTC"][:"2022-04-10"]
    r = C.judge(fr)
    assert r["verdict"] == "NO_CONCLUSION" and r["H1"]["failed_control"] == "coverage"


# The tokens in 2024 are only reported: a disaster there leaves the gate unchanged.
def test_labels_after_the_token_period_stay_off_gate(short):
    fr = frames({"H1": 0.8, "tokens": 0.5})
    a = C.judge(fr)["tokens"]
    t = pd.date_range("2024-01-01", periods=2000, freq="h")
    for s in C.TOKENS:
        late = fr[s].iloc[: len(t)].set_index(t)
        fr[s] = pd.concat([fr[s], late.assign(y=late["y"] + 7)])
    b = C.judge(fr)["tokens"]
    assert a["ratio"] == b["ratio"] and "after_the_period" not in a["off_gate"] and b["off_gate"]["after_the_period"]["n"] == len(t)


def test_a_failed_control_gives_no_conclusion(short):
    fr = frames({"H1": 0.5, "tokens": 0.5})
    fr["PAXGUSDT"].loc[fr["PAXGUSDT"].index[:100], "on_floor"] = True
    r = C.judge(fr)
    assert r["verdict"] == "PASS" and r["tokens"]["outcome"] == "OFF_GATE" and "ratio" not in r["tokens"]
    assert C.judge(frames({"H1": 0.5, "tokens": 0.5}, naive=0.6))["verdict"] == "NO_CONCLUSION"


# The whole fit on small synthetic assets: the common trees win when HAR-C misses a structure shared by all
# assets, and do not when the target is HAR-C plus noise.
@pytest.mark.parametrize("effect", [0.8, 0.0])
def test_the_common_model_finds_a_shared_structure_and_nothing_in_noise(effect, tmp_path, monkeypatch):
    monkeypatch.setattr(C, "HOME", tmp_path)
    monkeypatch.setattr(C, "PAIRS", ("A", "B"))
    monkeypatch.setattr(C.TB, "MAX_ITER", 60)
    for k, s in enumerate(C.PAIRS):
        d = inputs(level=-3.0 * k, n=24 * 600, seed=k)
        z = d["lrv_24"] + 3.0 * k
        noise = np.random.default_rng(10 + k).normal(0, 0.5, len(d))
        d.assign(wls_lag=-8.0 - k, y=-8.0 - k + effect * np.tanh(z) + noise - 0.125).to_parquet(tmp_path / f"{s}_inputs.parquet")
    monkeypatch.setattr(W, "eval_rows", lambda d, o: d.index[d.index >= o])
    with threadpool_limits(2):                                          # many short fits: more threads only wait for each other
        f = C.fit_task(("pool", pd.Timestamp("2022-05-01"), False))[1]
    ml, har = [], []
    for s, v in f.items():
        d = C.load(s).loc[v.index]
        q = lambda p: C.F3.qlike_series(np.exp(d["y"].values), np.exp(p)).mean()   # noqa: B023,E731
        ml.append(q(v[[f"ml_{i}" for i in range(5)]].mean(axis=1).values)), har.append(q(d["wls_lag"].values))
    ratio = np.mean(ml) / np.mean(har)
    assert ratio < 0.8 if effect else ratio > 0.98
