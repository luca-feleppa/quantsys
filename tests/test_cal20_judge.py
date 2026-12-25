# CAL20: locked constants, forecasts that never see the future, equality with a slow implementation written apart, the
# fixed order, the floor that can only withdraw a PASS, controls that say nothing on size, a single reading.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("cal20_judge", ROOT / "scripts" / "vol" / "cal20_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
F3, P = K.F3, K.P


def test_preregistered_constants():
    assert K.BTC == "BTCUSDT" and K.OTHERS == ("ETHUSDT", "BNBUSDT", "LTCUSDT", "XRPUSDT", "ADAUSDT", "ETCUSDT", "TRXUSDT")
    assert K.SPAN == ("2020-01-01", "2022-01-01") and K.END == pd.Timestamp("2022-01-03", tz="UTC") < P.RESERVED
    assert (K.EARLY[0], K.EARLY[-1], K.PANEL_START) == ("2017-07", "2018-12", pd.Timestamp("2019-01-01", tz="UTC"))
    assert (K.FACTOR_DAYS, K.LEVEL_H, K.MIN_CELL, K.ROTATIONS, K.H) == (1095, 168, 60, (78, 84, 90), 30)
    assert (K.MATERIAL, K.ALPHA, K.NU_PER_HOUR, K.NU_MAX) == (0.97, 0.05, 0.00773, 24)
    assert (K.MIN_COVERAGE, K.MAX_FLOOR, K.MAX_FALSE, K.MARCH) == (0.95, 0.001, 0.05, ("2020-03-01", "2020-04-01"))
    assert (K.MIN_COINS_BELOW, K.MIN_POSITIVE) == (5, 0.80)
    assert (F3.WINDOW_D, F3.EMBARGO_H) == (1095, 31) and K.SIZE_REPS["none"] >= 100
    assert [K.transforms(n) for n in (100_000, 17_093, 2_000)] == [24, 24, 15]


# ---- forecasts --------------------------------------------------------------------------------------

# Nights five times calmer than days, a slow level, and a hole of five hours.
def history(seed=0, start="2019-06-01", end="2020-04-20", hole=("2020-02-10 03:00", "2020-02-10 08:00")):
    g, t = np.random.default_rng(seed), pd.date_range(start, end, freq="h", inclusive="left", tz="UTC")
    s = np.where((t.hour >= 8) & (t.hour < 20), 1.0, 0.2) * np.where(t.dayofweek >= 5, 0.5, 1.0)
    level = np.convolve(g.normal(size=len(t) + 199), np.ones(200) / 200 ** 0.5, "valid")
    c = 100 * np.exp(np.cumsum(0.006 * np.exp(0.3 * level) * np.sqrt(s) * g.normal(size=len(t))))
    raw = pd.DataFrame({"open_time": t, "close": c, "volume": 1.0})
    return raw[(t < pd.Timestamp(hole[0], tz="UTC")) | (t >= pd.Timestamp(hole[1], tz="UTC"))].reset_index(drop=True)


@pytest.fixture
def small(monkeypatch):
    monkeypatch.setattr(K, "SPAN", ("2020-01-01", "2020-04-15"))
    monkeypatch.setattr(K, "MIN_CELL", 20)


# Written from the text of the pre-registration, with loops, normal equations and no function of the judge.
def slow_forecast(raw, at, rotate=0):
    t = [x.tz_localize(None) for x in raw["open_time"]]
    c, hour = raw["close"].tolist(), pd.Timedelta(hours=1)
    r = [None] + [np.log(c[i] / c[i - 1]) for i in range(1, len(c))]
    q = pd.Timestamp(year=at.year, month=3 * ((at.month - 1) // 3) + 1, day=1)
    cells = [[] for _ in range(168)]
    for i in range(169, len(c)):
        if t[i] < q and t[i] >= q - 1095 * 24 * hour and t[i] - t[i - 1] == hour and r[i] != 0:
            cells[t[i].weekday() * 24 + t[i].hour].append(np.log(r[i] ** 2 / np.mean([x ** 2 for x in r[i - 168:i]])))
    s = np.array([np.exp(np.mean(v)) for v in cells])
    s = s / s.mean()
    s = np.array([s[(k - rotate) % 168] for k in range(168)])
    of = lambda x: x.weekday() * 24 + x.hour                            # noqa: E731
    z = np.array([0.0] + [r[i] / s[of(t[i])] ** 0.5 for i in range(1, len(c))])

    def terms(i):
        out = [1.0]
        for w in (30, 168, 720):
            rv = sum(z[i - w + 1:i + 1] ** 2) * 30 / w
            bv = np.pi / 2 * sum(abs(z[j] * z[j - 1]) for j in range(i - w + 1, i + 1)) * 30 / w
            out.append(rv - max(rv - bv, 0.0) + 1e-12)
        return out
    a = lambda i: np.mean([s[(of(t[i]) + k) % 168] for k in range(1, 31)])   # noqa: E731
    last = at.normalize() - 31 * hour
    rows = [i for i in range(721, len(c) - 30) if last - 1095 * 24 * hour < t[i] <= last]
    x = np.array([terms(i) for i in rows])
    y = np.array([(sum(np.array(r[i + 1:i + 31]) ** 2) + 1e-12) / a(i) for i in rows])
    lx = np.column_stack([np.ones(len(x)), np.log(x[:, 1:])])
    k = np.exp(-lx @ np.linalg.solve(lx.T @ lx, lx.T @ np.log(y)))
    u = x * k[:, None] * np.array([1.0, 1e3, 1e3, 1e3])
    b = np.linalg.solve(u.T @ u, u.T @ (y * k)) * np.array([1.0, 1e3, 1e3, 1e3])
    i = t.index(at)
    return np.log(max(np.dot(terms(i), b), y.min()) * a(i))


@pytest.mark.parametrize("at,rotate", [("2020-01-01 00:00", 0), ("2020-02-11 07:00", 0), ("2020-04-02 13:00", 0), ("2020-02-20 22:00", 84), ("2020-02-20 22:00", 78)])
def test_equal_to_a_slow_implementation(small, at, rotate):
    raw = history()
    at = pd.Timestamp(at)
    fast = K.corrected(raw, K.har_of(raw), pd.DatetimeIndex([at]), rotate)["hcw"]
    assert fast.loc[at] == pytest.approx(slow_forecast(raw, at, rotate), abs=1e-7)


def test_later_prices_do_not_move_a_forecast(small):
    raw = history()
    assert K.causal_gap(raw) < 1e-9
    r, o = K.returns(raw), pd.Timestamp("2020-01-01")
    late = r.where(r.index < o, 0.07)
    assert np.array_equal(K.factors(r, o), K.factors(late, o))          # factors of the quarter use returns closed by its start
    early = r.where(r.index < o - pd.Timedelta(hours=60), 0.07)
    assert not np.allclose(K.factors(r, o), K.factors(early, o))        # and do use the last ones
    # a target not realized 31 hours before the day must not matter
    har, day = K.har_of(raw), pd.date_range("2020-03-05", periods=24, freq="h")
    har2 = har.assign(y=har["y"].where(har.index <= day[0] - pd.Timedelta(hours=31), 3.0))
    assert np.array_equal(K.corrected(raw, har, day)["hcw"], K.corrected(raw, har2, day)["hcw"])


def test_factors_recover_the_calendar_and_skip_holes_and_zeros(small):
    raw = history(3)
    r, o = K.returns(raw), pd.Timestamp("2020-04-01")
    s = K.factors(r, o).reshape(7, 24)
    assert s.mean() == pytest.approx(1.0)
    assert 3 < s[:5, 8:20].mean() / s[:5, :8].mean() < 8 and s[5:].mean() / s[:5].mean() < 0.7
    hole = r.index[np.r_[False, np.diff(r.index.values) > np.timedelta64(1, "h")]]
    q = r.copy()
    q.loc[hole] = q.loc[hole] * 1.0001                                  # only its weight in the level of the next hours is left
    assert len(hole) == 1 and np.abs(np.log(K.factors(q, o) / K.factors(r, o))).max() < 1e-4
    assert np.isfinite(K.factors(r.where(np.arange(len(r)) % 50 != 0, 0.0), o)).all()
    a = K.ahead(np.arange(168.0) + 1)
    assert a[0] == pytest.approx(np.log(np.mean(np.arange(2, 32)))) and a[167] == pytest.approx(np.log(np.mean(np.arange(1, 31))))
    with pytest.raises(SystemExit):
        K.factors(r[r.index >= "2019-12-15"], pd.Timestamp("2020-01-01"))


def test_labels_leave_out_targets_across_a_hole(small):
    raw = history()
    f, _ = K.base(raw)
    assert pd.Timestamp("2020-02-08 20:00") in f.index and pd.Timestamp("2020-02-08 21:00") not in f.index      # the hole starts at 03:00 of the 10th
    assert pd.Timestamp("2020-02-10 02:00") not in f.index and pd.Timestamp("2020-02-10 08:00") in f.index
    assert (f["wls"] >= f["low"] - 1e-9).all() and f.index[0] == pd.Timestamp(K.SPAN[0])


# ---- judge ------------------------------------------------------------------------------------------

@pytest.fixture
def quarter(monkeypatch):
    monkeypatch.setattr(K, "SPAN", ("2020-02-01", "2020-07-01"))


# Forecast error of each column in units of the same noise: a smaller number is a better forecast.
def frames(coins, hcw=0.6, wls=0.8, naive=1.4, rot=0.9, seed=0):
    g, out, t = np.random.default_rng(seed), {}, pd.date_range(*K.SPAN, freq="h", inclusive="left")
    for s in coins:
        y, e = g.normal(-9, 1, len(t)), g.normal(size=len(t))
        out[s] = pd.DataFrame({"y": y, "wls": y + wls * e, "low": -99.0, "naive": y + naive * e, "hcw": y + hcw * e, "on_low": False}
                              | {f"rot{k}": y + rot * e for k in K.ROTATIONS}, index=t)
    return out


def test_fixed_order(quarter, monkeypatch):
    monkeypatch.setattr(K, "off_gate", lambda fr: {})
    never = lambda: pytest.fail("the other coins must not be scored")    # noqa: E731
    for bad in (0.8, 0.79, 1.0):                                        # equal, better by less than 3%, worse
        r = K.judge(frames([K.BTC], hcw=bad), never)
        assert r["verdict"] == {"H1": "NOT_SHOWN", "H2": "NOT_TESTED"}
    for hcw, h2 in ((0.6, "PASS"), (0.8, "NOT_SHOWN")):
        r = K.judge(frames([K.BTC]), lambda: frames(K.OTHERS, hcw=hcw))  # noqa: B023
        assert r["verdict"] == {"H1": "PASS", "H2": h2} and r["H2"]["controls"]["verdict"] == "PASSED"
    r = K.judge(frames([K.BTC]), lambda: frames(K.OTHERS, rot=0.6))
    assert r["verdict"] == {"H1": "PASS", "H2": "NO_CONCLUSION"} and "ratio" not in r["H2"]


# The single reading must not be spent on a missing forecast, nor call it a failure of the hypothesis.
def test_a_missing_forecast_costs_the_conclusion(quarter):
    never = lambda: pytest.fail("the other coins must not be scored")    # noqa: E731
    fr = frames([K.BTC])
    fr[K.BTC].iloc[500, fr[K.BTC].columns.get_loc("hcw")] = np.nan
    assert K.judge(fr, never)["verdict"] == {"H1": "NO_CONCLUSION", "H2": "NOT_TESTED"}
    assert K.guarded({K.BTC: frames([K.BTC])[K.BTC].iloc[300:]}, frames([K.BTC])[K.BTC].index[300:])["outcome"] == "NO_CONCLUSION"


# Six coins get worse and one much better: the mean passes, H2 does not.
def test_one_coin_cannot_carry_the_panel(quarter, monkeypatch):
    monkeypatch.setattr(K, "off_gate", lambda fr: {})
    fr = frames(K.OTHERS, hcw=0.82)
    fr[K.OTHERS[0]] = frames([K.OTHERS[0]], hcw=0.2, wls=1.0, seed=9)[K.OTHERS[0]]
    assert K.guarded(fr, fr[K.OTHERS[0]].index)["outcome"] == "PASS"
    r = K.judge(frames([K.BTC]), lambda: fr)
    assert r["verdict"] == {"H1": "PASS", "H2": "NOT_SHOWN"} and r["H2"]["coins_below_one"] == 1


def test_a_large_ratio_gain_without_significance_does_not_pass(quarter):
    fr = frames([K.BTC])
    f = fr[K.BTC]
    f["hcw"] = f["wls"]
    f.loc[f.index[100:110], "wls"] = f["y"].iloc[100:110] - 9.0         # ten disastrous hours of the baseline, not on its floor
    r = K.guarded(fr, f.index)
    assert r["ratio"] < K.MATERIAL and r["p_one_sided"] > K.ALPHA and r["outcome"] == "NOT_SHOWN"


def test_the_floor_only_withdraws(quarter):
    fr = frames([K.BTC])
    f = fr[K.BTC]
    plain = K.guarded(fr, f.index)
    assert plain["outcome"] == "PASS" and plain["floor_pair_hours"] == 0 and "without_floor" not in plain
    few = f.index[1000:1003]                                            # 3 of 3,624 hours: below 0.1%
    f.loc[few, "low"] = f.loc[few, "wls"]
    r = K.guarded(fr, f.index)
    assert r["outcome"] == "PASS" and r["floor_pair_hours"] == 3 and r["p_gate"] >= r["p_one_sided"] and r["ratio_gate"] >= r["ratio"]
    # the same hours carry the whole gain
    f["hcw"], fr["x"] = f["wls"], None
    del fr["x"]
    f.loc[few, "wls"] = f.loc[few, "low"] = f.loc[few, "y"] - 12
    assert K.compare(fr, "hcw", "wls", f.index)["ratio"] < 0.97 and K.guarded(fr, f.index)["outcome"] == "NOT_SHOWN"
    # above 0.1%: no conclusion, even with a gain everywhere
    f["hcw"] = f["y"]
    more = f.index[1000:1004]
    f.loc[more, "low"] = f.loc[more, "wls"]
    r = K.guarded(fr, f.index)
    assert r["no_conclusion"] and r["outcome"] == "NO_CONCLUSION"
    # one coin on the floor does not remove the hour of the others
    two = frames(["A", "B"])
    two["A"].loc[few, "low"] = two["A"].loc[few, "wls"]
    assert K.guarded(two, f.index)["without_floor"]["n"] == len(f)


def test_controls_can_fail_and_do_not_show_the_size_of_a_rotation(quarter):
    good = K.check_controls(frames([K.BTC]))
    assert good["verdict"] == "PASSED" and good["rotation_passes"] == {"78": False, "84": False, "90": False}
    assert K.check_controls(frames([K.BTC], rot=0.6))["verdict"] == "FAILED" and K.check_controls(frames([K.BTC], naive=0.8))["verdict"] == "FAILED"
    short = {K.BTC: frames([K.BTC])[K.BTC].iloc[300:]}
    assert K.check_controls(short)["verdict"] == "FAILED"
    for same in (0.8, 0.6):                                             # H1 false and true: the controls do not depend on it
        assert K.check_controls(frames([K.BTC], hcw=same)) == good


def test_transforms_and_calibration_of_the_error():
    from quantsys.model.vol_metrics import cosine_test                  # noqa: PLC0415
    g, n = np.random.default_rng(1), 17_093
    p = np.array([cosine_test(np.convolve(g.normal(size=n + 29), np.ones(30), "valid"), 0.0, K.transforms(n))["p_one_sided"] for _ in range(600)])
    assert 0.025 < (p <= K.ALPHA).mean() < 0.08


# ---- stages -----------------------------------------------------------------------------------------

def test_one_reading_after_the_controls(tmp_path, monkeypatch, quarter):
    monkeypatch.setattr(K, "OUT", tmp_path / "out"), monkeypatch.setattr(K, "HOME", tmp_path)
    monkeypatch.setattr(K, "SOURCE", tmp_path)
    run = lambda stage: (monkeypatch.setattr("sys.argv", ["x", stage]), K.main())   # noqa: E731
    with pytest.raises(SystemExit, match="controls"):
        run("read")
    K.write(K.report("controls"), {"verdict": "FAILED"})
    with pytest.raises(SystemExit, match="controls"):
        run("read")
    with pytest.raises(SystemExit, match="once"):
        run("controls")
    with pytest.raises(SystemExit, match="before"):
        run("count")
    K.write(K.report("controls"), {"verdict": "PASSED"})
    sums = {}
    for s in (K.BTC, *K.OTHERS):
        for p in K.files(s):
            p.write_text(p.name, encoding="utf-8")
        sums[s] = {"sha256": [K.C1.sha(p) for p in K.files(s)]}
    K.write(tmp_path / "count.json", {"verdict": "COUNTED", "by_coin": sums})
    fr = frames([K.BTC], hcw=0.8)
    monkeypatch.setattr(K, "candles", lambda s: None), monkeypatch.setattr(K, "base", lambda raw: (None, None))
    monkeypatch.setattr(K, "with_hcw", lambda raw, f, har: fr[K.BTC]), monkeypatch.setattr(K, "panel", lambda: pytest.fail("H1 did not pass"))
    K.files(K.BTC)[0].write_text("changed", encoding="utf-8")
    with pytest.raises(SystemExit, match="counted"):
        run("read")
    K.files(K.BTC)[0].write_text(K.files(K.BTC)[0].name, encoding="utf-8")
    run("read")
    r = json.loads(K.report("read").read_text(encoding="utf-8"))
    assert r["verdict"] == {"H1": "NOT_SHOWN", "H2": "NOT_TESTED"} and not list((tmp_path / "out").glob("*.tmp"))
    assert set(r["off_gate_btc"]) == {"without_march_2020", "by_year", "weekend_labels", "weekday_labels", "by_coin", "hcw_on_its_floor", "largest_days"}
    with pytest.raises(SystemExit, match="once"):
        run("read")


def test_joined_candles_stop_before_the_next_year(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "HOME", tmp_path / "a"), monkeypatch.setattr(K, "SOURCE", tmp_path / "b")
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    bars = lambda a, b: pd.DataFrame({"open_time": pd.date_range(a, b, freq="h", inclusive="left", tz="UTC"), "close": 1.0, "volume": 1.0})   # noqa: E731
    early, late = K.files(K.BTC)
    bars("2018-12-01", "2019-01-01").to_parquet(early), bars("2019-01-01", "2022-03-01").to_parquet(late)
    raw = K.candles(K.BTC)
    assert raw["open_time"].is_unique and raw["open_time"].iloc[-1] == K.END - pd.Timedelta(hours=1)
    bars("2018-12-01", "2019-01-02").to_parquet(early)
    with pytest.raises(SystemExit, match="join"):
        K.candles(K.BTC)
