# WF22: locked constants, refits that never see an unrealized target, inputs one hour late, Holm outcome.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("wf22_judge", ROOT / "scripts" / "vol" / "wf22_judge.py")
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)


def test_preregistered_constants():
    assert (W.SPAN, W.DEPTH_SPAN, W.ALPHA, W.MIN_COVERAGE) == (("2022-01-01", "2025-01-01"), ("2024-01-01", "2025-01-01"), 0.05, 0.90)
    assert len(W.ORIGINS) == 12 and W.ORIGINS[0] == pd.Timestamp("2022-01-01")
    assert W.FAMILY["A"] == {"A1": ("g2", "wls"), "A2": ("wls5", "wls"), "A3": ("g2iv", "wls_iv")}
    assert set(W.FAMILY["B"].values()) == ({(k, "g2") for k in ("g2m", "avg", "g2ev", "tab", "chr", "g2lin")}
                                           | {(k, f"{k}0") for k in ("g2iv", "g2oi", "g2dp", "g2all")})
    assert W.AVERAGES["avg"] == "wls_lag" and (W.COSINES, W.SHORT, W.COSINES_SHORT) == (50, 13_000, 24)
    assert W.MATERIAL == {"A1": 0.95, "A2": 0.97, "A3": 0.95} | {f"B{i}": 0.98 for i in range(1, 11)}


def test_no_training_target_reaches_the_quarter():
    t = pd.date_range("2021-06-01", "2022-08-01", freq="h")
    d = pd.DataFrame({"on_floor": False}, index=t)
    for o in W.ORIGINS[:2]:
        a, b = W.train_rows(d, o), W.eval_rows(d, o)
        assert a[-1] + pd.Timedelta(hours=31) == o                      # its last target bar closes when the quarter opens
        assert b[0] == o and b[-1] == o + pd.DateOffset(months=3) - pd.Timedelta(hours=1)


def test_extra_inputs_arrive_one_hour_late(tmp_path, monkeypatch):
    t = pd.date_range("2022-01-01", periods=5, freq="h")
    pd.DataFrame({"iv_30h": np.arange(5.0), "other": 9.0}, index=t).to_parquet(tmp_path / "iv_btc.parquet")
    monkeypatch.setattr(W, "HOME", tmp_path)
    x = W.extra("g2iv", "btc", t)
    assert list(x.columns) == ["iv_30h"] and np.isnan(x.iloc[0, 0]) and x["iv_30h"].iloc[1:].tolist() == [0, 1, 2, 3]


def test_the_announcement_calendar_is_not_delayed(tmp_path, monkeypatch):
    t = pd.date_range("2022-01-01", periods=5, freq="h")
    pd.DataFrame({"ev_n30": np.arange(5.0)}, index=t).to_parquet(tmp_path / "events.parquet")
    monkeypatch.setattr(W, "HOME", tmp_path)
    assert W.extra("g2ev", "btc", t)["ev_n30"].tolist() == [0, 1, 2, 3, 4]


def test_reserved_data_in_an_ingredient_stop_the_run(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "HOME", tmp_path)
    pd.DataFrame({"iv_30h": 1.0}, index=pd.DatetimeIndex(["2026-10-22"])).to_parquet(tmp_path / "iv_btc.parquet")
    with pytest.raises(SystemExit):
        W.ingredient("iv", "btc")


# Same regressors: identical to the published refit. Targets after the refit day must not matter.
def test_daily_refit_is_the_published_one_and_is_causal():
    g = np.random.default_rng(0)
    t = pd.date_range("2021-01-01", periods=24 * 120, freq="h")
    x = pd.DataFrame(g.normal(size=(len(t), 3)).cumsum(axis=0) / 60 - 7, index=t, columns=W.F3.HAR_C_COLS)
    har = x.assign(y=x.mean(axis=1) + g.normal(0, .3, len(t)))
    idx = t[24 * 100:24 * 102]
    a = W.refit(har, idx, W.F3.HAR_C_COLS)
    assert np.allclose(a, W.F3.refit_har(har, idx)["wls"], atol=1e-12)
    late = har.copy()
    late.loc[t >= idx[0] - pd.Timedelta(hours=30), "y"] = 5.0            # not realized at the first refit
    assert np.allclose(W.refit(late, idx[:24], W.F3.HAR_C_COLS), a[:24], atol=1e-12)
    assert W.F3.HAR_C_COLS[0].startswith("xc_")


def forecasts(**noise):
    t = pd.date_range(*W.SPAN, freq="h", inclusive="left")
    g = np.random.default_rng(1)
    y, e = g.normal(size=len(t)), g.normal(size=len(t))
    f = {"y": y, "naive": y + 1.5 * e}
    for k, s in noise.items():
        if k.startswith("w"):
            f[k] = y + s * e
        else:
            f |= {f"{k}_{i}": y + s * e for i in range(5)}
    return pd.DataFrame(f, index=t)


def test_outcomes_and_an_absent_ingredient():
    r = W.judge(forecasts(wls=.7, g2=.5, wls5=.7, g2m=.4, avg=.6, g2iv=.4))
    assert r["A"]["A1"]["outcome"] == "PASS" and r["A"]["A2"]["outcome"] == "NOT_SHOWN" and r["A"]["A3"]["outcome"] == "NOT_TESTED"
    assert r["B"]["B1"]["outcome"] == "PASS" and r["B"]["B3"]["outcome"] == "NOT_SHOWN" and r["B"]["B2"]["p_one_sided"] == 1.0


def test_holes_below_the_coverage_are_not_tested():
    f = forecasts(wls=.7, g2=.5, g2m=.4)
    f.loc[f.index[: len(f) // 5], [f"g2m_{i}" for i in range(5)]] = np.nan
    assert W.judge(f)["B"]["B1"]["outcome"] == "NOT_TESTED"


def test_holm_stops_at_the_first_failure():
    assert W.holm({"a": .001, "b": .03, "c": .04}) == {"a": True, "b": False, "c": False}


# A planted signal among the extra inputs must be found, a column of noise must not help: the arms can win and lose.
def test_trees_use_an_informative_extra_input(monkeypatch):
    monkeypatch.setattr(W.TB, "MAX_ITER", 120)                          # wiring, not accuracy: keep it fast on a busy machine
    monkeypatch.setattr(W.TB, "SEEDS", 1)
    g = np.random.default_rng(2)
    t = pd.date_range("2020-01-01", periods=24 * 800, freq="h")
    x, z, noise = g.normal(size=(len(t), 3)), g.normal(size=len(t)), g.normal(size=len(t))
    r = np.exp(.3 * x[:, 0] + .5 * z + g.normal(0, .3, len(t)))
    a, b = np.arange(len(t)) < 24 * 700, np.arange(len(t)) >= 24 * 702
    err = {}
    for k, c in (("base", x), ("noise", np.column_stack([x, noise])), ("signal", np.column_stack([x, z]))):
        p, _ = W.P.trees(c[a], r[a], t[a], {"o": c[b]})
        err[k] = W.F3.qlike_series(r[b], np.exp(p["o"].mean(axis=0))).mean()
    assert err["signal"] < .8 * err["base"] and err["noise"] > .98 * err["base"]


# Levels far above the training range: the linear part must follow them, and it may not read anything of the output rows' targets.
def test_linear_part_extrapolates_and_is_causal():
    g = np.random.default_rng(3)
    t = pd.date_range("2020-01-01", periods=24 * 800, freq="h")
    lv = pd.Series(g.normal(size=len(t)).cumsum() / 40, t)
    cols = [f"lrv_{k}" for k in W.TB.RV_H] + W.F3.HAR_C_COLS
    d = pd.DataFrame({c: lv + g.normal(0, .3, len(t)) for c in cols}).assign(wls_lag=0.0)
    d["y"] = .5 * d["lrv_1"] + g.normal(0, .3, len(t))
    a, b = t[:24 * 700], t[24 * 702:]
    d.loc[b, "lrv_1"] = 6.0
    _, out = W.linear_part(d, a, b)
    assert d.loc[a, "lrv_1"].max() < 5 and 2.2 < np.median(out) < 3.8
    e = d.copy()
    e.loc[b, "y"] = np.nan
    assert np.array_equal(W.linear_part(e, a, b)[1], out)


# A forecast against its equal, with losses that overlap by 30 hours: the test must keep its size. Lag-30 weights do not.
def test_the_gate_test_keeps_its_size_under_overlap():
    from scipy import stats
    g, n = np.random.default_rng(5), 6000
    t, hits, old = pd.date_range("2022-01-01", periods=n, freq="h"), 0, 0
    for _ in range(300):
        e = np.convolve(g.normal(size=n + 29), np.ones(30), "valid") / 60
        f = pd.DataFrame({"y": 0.0, "a": e, "b": -e}, index=t)
        hits += W.compare(f, "a", "b", t)["p_one_sided"] < .05
        old += W.F3.diebold_mariano(W.F3.qlike_series(np.ones(n), np.exp(e)), W.F3.qlike_series(np.ones(n), np.exp(-e)), h=30, lag=30)["dm_hln"] < stats.norm.ppf(.05)
    assert hits <= 27 and old > hits                                    # 5% is 15, plus three binomial standard errors


def test_calendar_har_learns_from_training_rows_only():
    t = pd.date_range("2021-01-04", "2024-12-31 23:00", freq="h")
    d = pd.DataFrame({"wls_lag": -8.0, "y": np.where(t.dayofweek >= 5, -10.0, -8.0), "on_floor": False}, index=t)
    d.loc[W.ORIGINS[-1]:, "y"] = 50.0
    c = W.calendar_har(d)
    assert c.index.equals(t[t >= W.SPAN[0]]) and np.allclose(c, np.where(c.index.dayofweek >= 5, -10.0, -8.0))


def test_identical_forecasts_are_not_significant():
    t = pd.date_range("2022-01-01", periods=500, freq="h")
    r = W.compare(pd.DataFrame({"y": 0.0, "a": .1, "b": .1}, index=t), "a", "b", t)
    assert r["ratio"] == 1 and r["p_one_sided"] == .5


def test_the_control_of_an_arm_sees_only_where_its_inputs_exist(tmp_path, monkeypatch):
    t = pd.date_range("2022-01-01", periods=6, freq="h")
    pd.DataFrame({"iv_30h": [np.nan, np.nan, .5, .6, .7, .8], "iv_n": 1.0}, index=t).to_parquet(tmp_path / "iv_btc.parquet")
    monkeypatch.setattr(W, "HOME", tmp_path)
    d = pd.DataFrame({"lrv_1": 1.0, "y": 0.0, "wls": 0.0, "wls_lag": -8.0, "on_floor": False}, index=t)
    a, c = W.tree_inputs("g2iv", "btc", d), W.tree_inputs("g2iv0", "btc", d)
    assert list(a.columns) == ["lrv_1", "iv_30h", "iv_rel"] and list(c.columns) == ["lrv_1", "has_iv_30h", "has_iv_rel"]
    assert c["has_iv_30h"].tolist() == [0, 0, 0, 1, 1, 1] and abs(a["iv_rel"].iloc[3] - (np.log(.25 * 30 / 8760) + 8)) < 1e-5
