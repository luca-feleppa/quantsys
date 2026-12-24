# NULL1: the generator is causal, the frame is the one of the judge, arms and counts are what the report says.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("null1_size", ROOT / "scripts" / "research" / "null1_size.py")
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)

PAR = {"b": [2.5e-4, 1.1, 0.3, 0.04], "nu": 3.0, "mean_r2": 6.8e-5, "week": [1.0] * 168}


# The running sums must give the variance written with the continuous variance of the judge.
def test_recursion_is_har_c_in_levels():
    n = 3000
    r = N.simulate(PAR, n, np.random.default_rng(0))["r"]
    raw = pd.DataFrame({"open_time": pd.date_range("2019-01-01", periods=n, freq="h", tz="UTC"), "close": np.exp(np.cumsum(r))})
    har = N.F3.build_har_cj_frame(raw, N.F3.H, 24)
    v = (PAR["b"][0] + np.exp(har[N.F3.HAR_C_COLS].values) @ PAR["b"][1:]) / N.F3.H

    # the same shocks with a doubled intercept: the ratio of returns is the ratio of the two volatilities
    s = N.simulate({**PAR, "b": [5e-4, 1.1, 0.3, 0.04]}, n, np.random.default_rng(0))["r"]
    raw["close"] = np.exp(np.cumsum(s))
    har2 = N.F3.build_har_cj_frame(raw, N.F3.H, 24)
    v2 = (5e-4 + np.exp(har2[N.F3.HAR_C_COLS].values) @ PAR["b"][1:]) / N.F3.H
    at = raw["open_time"].dt.tz_localize(None).searchsorted(har.index) + 1
    assert np.allclose((s[at] / r[at]) ** 2, v2 / v, rtol=1e-3)


# Changing the week factors after an hour must not move earlier returns, and the planted input leads by one hour.
def test_planted_input_scales_the_next_hour_only():
    a = N.simulate({**PAR, "b": [2.5e-4, 0, 0, 0]}, 500, np.random.default_rng(1))
    b = N.simulate({**PAR, "b": [2.5e-4, 0, 0, 0]}, 500, np.random.default_rng(1), load=0.4)
    assert np.array_equal(a["z"], b["z"])
    assert np.allclose(np.log((b["r"][1:] / a["r"][1:]) ** 2), 0.4 * a["z"][:-1] - 0.08)


# Without feedback the path of the untilted returns is the one of the null, so the input cannot make the recursion explode.
def test_steady_input_does_not_feed_the_recursion():
    a = N.simulate(PAR, 2000, np.random.default_rng(6))
    b = N.simulate(PAR, 2000, np.random.default_rng(6), load=0.5, feed=False)
    assert a["cap_hits"] == b["cap_hits"] and np.allclose(np.log((b["r"][1:] / a["r"][1:]) ** 2), 0.5 * a["z"][:-1] - 0.125)


def test_frame_rows_and_lags_follow_the_judge(monkeypatch):
    monkeypatch.setattr(N.W, "refit", lambda har, idx, cols: har.loc[idx, cols[0]])
    monkeypatch.setattr(N.W, "SPAN", ("2019-08-01", "2019-10-01"))
    g = np.random.default_rng(2)
    n = 24 * 300
    sim = N.simulate(PAR, n, g)
    d = N.frame(sim, g)
    r = pd.Series(sim["r"], index=pd.date_range("2019-01-01", periods=n, freq="h"))
    t = d.index[100]
    assert d.index[0] >= pd.Timestamp("2019-01-01") + pd.Timedelta(days=N.W.WARMUP_D) and d.index[-1] < pd.Timestamp("2019-10-01")
    assert d.loc[t, "y"] == pytest.approx(np.log((r[t + pd.Timedelta(hours=1):t + pd.Timedelta(hours=30)] ** 2).sum()), abs=1e-4)
    assert d.loc[t, "lrv_1"] == pytest.approx(np.log(r[t - pd.Timedelta(hours=1)] ** 2 + 1e-12), abs=1e-3)
    assert d.loc[t, "z"] == pytest.approx(sim["z"][r.index.get_loc(t) - 1], abs=1e-5)
    assert d.loc[:"2019-07-31", "wls"].isna().all() and d.loc["2019-08-01":, "wls"].notna().all()


def test_arms_differ_only_by_the_declared_columns(monkeypatch):
    monkeypatch.setattr(N.W, "refit", lambda har, idx, cols: har.loc[idx, cols[0]])
    monkeypatch.setattr(N.W, "SPAN", ("2019-08-01", "2019-09-01"))
    g = np.random.default_rng(3)
    d = N.frame(N.simulate(PAR, 24 * 260, g), g)
    base, more, sig = (N.arm_cols(d, k) for k in ("base", "more", "sig"))
    assert len(base) == 12 + N.N_BASE and more[:len(base)] == base and len(more) == len(base) + N.N_MORE and sig == base + ["z"]
    assert not {"y", "wls", "wls_lag", "on_floor"} & set(more + sig)


def test_thresholds_and_pairs_are_those_of_the_judge():
    assert (N.W.MATERIAL["A1"], N.W.MATERIAL["B1"], N.W.ALPHA) == (0.95, 0.98, 0.05)
    assert N.PAIRS["flat"] == N.PAIRS["week"] == {"A": {"A1": ("base", "wls")}, "B": {"B1": ("more", "base")}}


def test_counts():
    assert N.interval(0, 20)[0] == 0 and N.interval(0, 20)[1] == pytest.approx(0.1684, abs=1e-3)
    assert N.rate([True] * 3 + [False] * 7)["rate"] == 0.3
    g = np.random.default_rng(4)
    c = N.centred(5 + g.normal(size=4000), np.ones(4000), "hac_30")     # a non-zero mean must not count as a rejection
    assert 0.04 < c["0.05"]["rate"] < 0.06 and c["sd_of_t"] == pytest.approx(1, abs=0.05)


# The three tests read the same stored forecasts, and the outcome is the one the judge declares.
def test_a_stored_replication_is_judged_by_the_three_tests(tmp_path, monkeypatch):
    monkeypatch.setattr(N, "HOME", tmp_path)
    (tmp_path / "reps").mkdir()
    t = pd.date_range(*N.W.SPAN, freq="h", inclusive="left")
    g = np.random.default_rng(5)
    y, e = g.normal(size=len(t)), g.normal(size=len(t))
    f = {"y": y, "naive": y + 1.5 * e, "wls": y + .7 * e, "wls_lag": y + .7 * e, "cap_hits": 0}
    f |= {f"{k}_{i}": y + s * e for k, s in (("base", .5), ("more", .5)) for i in range(5)}
    pd.DataFrame(f, index=t).assign(more_0=lambda d: d["base_0"] + 1e-3 * g.normal(size=len(t))).to_parquet(tmp_path / "reps" / "flat_0000.parquet")
    r = N.judged(("flat", 0))
    assert r["A1"]["outcome"] == "PASS" and r["B1"]["outcome"] == "NOT_SHOWN"
    assert set(r["A1"]["p"]) == set(N.TESTS) and max(r["A1"]["p"].values()) < 1e-6
    c = N.count([r, r], "A1")
    assert c["ewc"]["pass"]["0.005"]["rate"] == c["hac_30"]["pass"]["0.05"]["rate"] == 1.0


def test_a_loading_outside_the_grid_stops_the_run():
    assert N.loading(0.9, {0.2: [1.0], 0.4: [0.8]}) == pytest.approx(0.3)
    with pytest.raises(SystemExit):
        N.loading(0.7, {0.2: [1.0], 0.4: [0.8]})
