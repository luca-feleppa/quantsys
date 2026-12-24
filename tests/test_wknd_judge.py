# WKND: locked constants, weekend masks, simple corrections that never see the future, outcomes that can go every way.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("wknd_judge", ROOT / "scripts" / "vol" / "wknd_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
C, C1, F3, P, W = K.C, K.C1, K.F3, K.P, K.W


def test_preregistered_constants():
    assert K.PAIRS == ("EOSBTC", "XMRBTC", "BATBTC", "ZECBTC", "ICXBTC", "MTLBTC", "DASHBTC", "IOTABTC", "WTCBTC", "ZRXBTC", "QTUMBTC", "ARNBTC")
    assert K.SPAN == ("2020-01-01", "2022-01-01") and K.END == pd.Timestamp("2022-01-03", tz="UTC") < P.RESERVED
    assert (K.MATERIAL, K.ALPHA, K.NU, K.SIMPLE) == ({"H1": 0.95, "H2": 0.97, "H3": 0.97}, 0.05, 8, ("cal", "hw", "hwp"))
    assert (K.MIN_PAIRS, K.MIN_HOURS, K.MIN_COVERAGE, K.HAR_WINS, K.MAX_FLOOR) == (11, 40, 0.85, 11, 0.001)
    assert (C.SCREEN, C.LISTED, C.MAX_TICK, C.MAX_IDLE, C.MAX_HOLE_H, C.N_PAIRS) == (("2019-01-01", "2020-01-01"), "2018-01-01", 0.05, 0.001, 48, 12)
    assert C.PAIRS == K.PAIRS and C.HOME == K.HOME and len(W.ORIGINS) == 8 and W.SPAN == K.SPAN


# No pair, base or year that a gate of the variance line has already scored.
def test_the_sample_is_disjoint_from_the_closed_gates():
    c22 = importlib.util.module_from_spec(C.__spec__)
    C.__spec__.loader.exec_module(c22)
    used = {s.removesuffix("USDT").removesuffix("BTC") for s in (*c22.PAIRS, *P.COINS)}
    s = importlib.util.spec_from_file_location("uni1_judge", ROOT / "scripts" / "vol" / "uni1_judge.py")
    u = importlib.util.module_from_spec(s)
    s.loader.exec_module(u)
    used |= {x.removesuffix("USDT") for x in u.NEW}
    assert not used & {x.removesuffix("BTC") for x in K.CANDIDATES} and K.SPAN[1] <= c22.GROUPS["H1"][1][0]
    assert c22.PAIRS != K.PAIRS                                         # the constants of this gate stay in its own copy


# ---- simple corrections -----------------------------------------------------------------------------

@pytest.fixture
def small(monkeypatch):
    monkeypatch.setattr(K, "SPAN", ("2020-01-01", "2020-05-04"))        # 18 weekends
    monkeypatch.setattr(K, "PAIRS", ("A", "B", "C"))
    monkeypatch.setattr(K, "MIN_PAIRS", 2), monkeypatch.setattr(K, "HAR_WINS", 2)


# Variance follows the last 30 hours on weekdays and the last month at weekends.
def world(seed, start="2019-01-01"):
    g, t = np.random.default_rng(seed), pd.date_range(start, "2020-05-04", freq="h", inclusive="left")
    x = g.normal(-9, 0.8, (len(t), 3))
    f = np.where(t.dayofweek >= 5, x[:, 2], x[:, 0])
    return pd.DataFrame({"y": f + g.normal(0, 0.3, len(t)), **dict(zip(F3.HAR_C_COLS, x.T))}, index=t)


def test_simple_corrections_find_weekend_slopes_and_ignore_the_future(small):
    hars = {s: world(k) for k, s in enumerate(K.PAIRS)}
    t = pd.date_range("2019-06-01", K.SPAN[1], freq="h", inclusive="left")
    wls = {s: W.refit(h, t, F3.HAR_C_COLS) for s, h in hars.items()}
    low = {s: P.har_floor(h, t) for s, h in hars.items()}
    ev, cut = t[t >= K.SPAN[0]], pd.Timestamp("2020-03-07 00:00")
    own, common = K.own_slopes(hars["A"], wls["A"].loc[ev]), K.common_slopes(hars, wls, low)["A"]
    loss = lambda f, u: F3.qlike_series(np.exp(hars["A"].loc[u, "y"]), np.exp(f.loc[u])).mean()   # noqa: E731
    we, wd = ev[ev.dayofweek >= 5], ev[ev.dayofweek < 5]
    assert loss(own, we) < 0.6 * loss(wls["A"], we) and loss(common, we) < 0.8 * loss(wls["A"], we)
    assert np.array_equal(own.loc[wd], wls["A"].loc[wd]) and np.array_equal(common.loc[wd], wls["A"].loc[wd])
    # targets not realized at the start of the day, 31 hours after their label, must not matter
    late = {s: h.assign(y=h["y"].where(h.index <= cut - pd.Timedelta(hours=31), 5.0)) for s, h in hars.items()}
    day = ev[ev.floor("D") == cut]
    assert np.allclose(K.own_slopes(late["A"], wls["A"].loc[ev]).loc[day], own.loc[day], atol=1e-12)
    assert np.allclose(K.common_slopes(late, wls, low)["A"].loc[day], common.loc[day], atol=1e-9)
    seen = {s: h.assign(y=h["y"].where(h.index <= cut - pd.Timedelta(days=7), 5.0)) for s, h in hars.items()}
    assert not np.allclose(K.common_slopes(seen, wls, low)["A"].loc[day], common.loc[day], atol=1e-3)
    # a past hour in which HAR-C sits on its floor has a huge RV / HAR: it must not enter the estimate
    u = pd.Timestamp("2020-02-01 05:00")
    wls["B"].loc[u] = low["B"].loc[u] = -30.0
    assert K.common_slopes(hars, wls, low)["A"].loc[day].sub(common.loc[day]).abs().max() < 0.05
    assert K.common_slopes(hars, wls, low | {"B": low["B"] - 1})["A"].loc[day].sub(common.loc[day]).abs().max() > 0.2


# ---- judge ------------------------------------------------------------------------------------------

def frames(ml, hw, other=0.7, weekday=0.7, wls=0.7, naive=1.5, seed=0):
    g, out, t = np.random.default_rng(seed), {}, pd.date_range(*K.SPAN, freq="h", inclusive="left")
    we = t.dayofweek >= 5
    for s in K.PAIRS:
        y, e = g.normal(-9, 1, len(t)), g.normal(size=len(t))
        f = {"y": y, "wls": y + wls * e, "naive": y + naive * e, "cal": y + other * e, "hw": y + np.where(we, hw, wls) * e,
             "hwp": y + other * e, "low": -99.0, "on_floor": False, "moves": 30.0}
        out[s] = pd.DataFrame(f | {f"ml_{i}": y + np.where(we, ml, weekday) * e + g.normal(0, .02, len(t)) for i in range(5)}, index=t)
    return out


@pytest.mark.parametrize("ml,hw,verdict,outcomes", [
    (0.5, 0.7, "TREES_BEYOND_SLOPES", ("PASS", "PASS", "NOT_SHOWN")),
    (0.5, 0.6, "TREES_BEYOND_SLOPES", ("PASS", "PASS", "PASS")),
    (0.5, 0.5, "BETTER_BASELINE", ("PASS", "NOT_SHOWN", "PASS")),
    (0.7, 0.5, "BETTER_BASELINE", ("NOT_SHOWN", "NOT_TESTED", "PASS")),
    (0.7, 0.7, "NOT_SHOWN", ("NOT_SHOWN", "NOT_TESTED", "NOT_SHOWN"))])
def test_every_outcome_can_be_reached(small, ml, hw, verdict, outcomes):
    r = K.judge(frames(ml, hw))
    assert r["verdict"] == verdict and tuple(r["tests"][h]["outcome"] for h in ("H1", "H2", "H3")) == outcomes


# The rule rejects at least one true null at most 5% of the times, whichever of the three are true and however related.
def test_the_rule_keeps_the_overall_error_at_5_percent():
    from scipy import stats                                             # noqa: PLC0415
    g, n = np.random.default_rng(0), 20_000
    for null in ({"H1", "H2", "H3"}, {"H2", "H3"}, {"H2"}, {"H3"}, {"H1", "H2"}):
        for rho in (0.0, 0.9):
            z = rho ** 0.5 * g.normal(size=(n, 1)) + (1 - rho) ** 0.5 * g.normal(size=(n, 3))
            p = stats.norm.cdf(z - np.array([0.0 if h in null else 6.0 for h in ("H1", "H2", "H3")]))
            wrong = np.mean([any(v for h, v in K.decide(lambda h, a: q[int(h[1]) - 1] <= a).items() if h in null) for q in p])   # noqa: B023
            assert wrong < 0.0545


# The trees must beat all the simple corrections: one that does as well is enough to stop H2.
def test_one_simple_correction_as_good_as_the_trees_leaves_the_cause_open(small):
    fr = frames(0.5, 0.7)
    for f in fr.values():
        f["cal"] = f["ml_0"]
    r = K.judge(fr)
    assert r["verdict"] == "CAUSE_UNDECIDED" and r["tests"]["H2"]["ratio_gate"] == r["tests"]["H2"]["against"]["cal"]["ratio"]


def test_weekday_losses_do_not_enter_the_gate(small):
    a, b = K.judge(frames(0.5, 0.7)), K.judge(frames(0.5, 0.7, weekday=2.5))
    assert a["tests"]["H1"]["ratio"] == pytest.approx(b["tests"]["H1"]["ratio"]) and b["off_gate"]["weekday_labels"]["ratio"] > 2
    assert a["weekends"] == a["of"] == 18 and a["tests"]["H1"]["n"] == 18


def test_a_weekend_with_too_few_hours_is_dropped_and_coverage_can_fail(small):
    fr = frames(0.5, 0.7)
    gone = fr["A"].index[(fr["A"].index >= "2020-02-01") & (fr["A"].index < "2020-02-01 09:00")]
    one = {s: f.drop(gone) for s, f in fr.items()}
    r = K.judge(one)
    assert r["weekends"] == 17 and r["tests"]["H1"]["n"] == 17
    short = {s: f[:"2020-04-10"] for s, f in fr.items()}
    assert K.judge(short)["failed_control"] == "coverage"


def test_a_failed_control_gives_no_conclusion(small):
    assert K.judge(frames(0.5, 0.7, naive=0.6))["verdict"] == "NO_CONCLUSION"


# ---- HAR-C on its floor -----------------------------------------------------------------------------

@pytest.fixture(scope="module")
def equal():                                                            # trees, HAR-C and corrections equally good on the whole sample
    return frames(0.7, 0.7)


def lower(fr, column, hours, weekends, marked=True):
    fr, f = dict(fr), fr["ZECBTC"].copy()
    sat = pd.date_range("2020-01-11", periods=weekends, freq="77D")     # 77 days: always a Saturday
    t = pd.DatetimeIndex([s + pd.Timedelta(hours=h) for s in sat for h in range(48)][::48 * weekends // hours][:hours])
    f.loc[t, column] -= 5.0
    if marked:
        f.loc[t, "on_floor" if column == "cal" else "low"] = True if column == "cal" else f.loc[t, "wls"]
    return fr | {"ZECBTC": f}, len(t)


# The cases of the audit: a few failed fits of HAR-C on one pair out of twelve look like a merit of its opponents.
@pytest.mark.parametrize("hours,weekends", [(18, 6), (16, 8), (15, 5)])
def test_a_few_hours_of_har_on_its_floor_never_give_a_pass(equal, hours, weekends, monkeypatch):
    monkeypatch.setattr(K, "off_gate", lambda *a: {})
    fr, n = lower(equal, "wls", hours, weekends)
    r = K.judge(fr)
    assert n == hours == r["tests"]["H1"]["floor_pair_hours"] == r["tests"]["H3"]["floor_pair_hours"] and not r["tests"]["H1"]["no_conclusion"]
    assert r["tests"]["H1"]["ratio"] < K.MATERIAL["H1"] < r["tests"]["H1"]["ratio_gate"]
    assert r["verdict"] == "NOT_SHOWN" and "PASS" not in {v["outcome"] for v in r["tests"].values()}


def test_without_the_mark_the_same_hours_do_give_a_pass(equal, monkeypatch):
    monkeypatch.setattr(K, "off_gate", lambda *a: {})
    r = K.judge(lower(equal, "wls", 16, 8, marked=False)[0])
    assert r["tests"]["H1"]["outcome"] == "PASS"                        # the case is a real danger, not a harmless one


def test_the_floor_rule_changes_nothing_at_zero_and_withdraws_above_the_limit(small):
    fr = frames(0.5, 0.7)
    r = K.judge(fr)["tests"]["H1"]
    assert r["floor_pair_hours"] == 0 and (r["p_gate"], r["ratio_gate"]) == (r["p_one_sided"], r["ratio"]) and "without_floor" not in r
    assert r["judged_pair_hours"] == 18 * 48 * 3
    sat = pd.date_range("2020-02-01", periods=3, freq="h")              # limit on this short sample: 2.6 pair-hours
    fr["A"].loc[sat[:2], "low"] = fr["A"].loc[sat[:2], "wls"]
    assert K.judge(fr)["verdict"] == "TREES_BEYOND_SLOPES"              # a gain that does not come from those hours survives
    fr["A"].loc[sat, "low"] = fr["A"].loc[sat, "wls"]
    r = K.judge(fr)
    assert r["verdict"] == "NO_CONCLUSION" and [r["tests"][h]["outcome"] for h in ("H1", "H2", "H3")] == ["NO_CONCLUSION", "NOT_TESTED", "NO_CONCLUSION"]
    fr = frames(0.5, 0.7)
    fr["A"].loc[sat, "on_floor"] = True                                 # the lagged HAR-C enters `cal`, hence H2 only
    r = K.judge(fr)
    assert r["tests"]["H1"]["outcome"] == "PASS" and r["tests"]["H2"]["outcome"] == "NO_CONCLUSION" and r["verdict"] == "CAUSE_UNDECIDED"


def test_a_forecast_below_its_own_floor_stops_the_judge(small):
    fr = frames(0.5, 0.7)
    fr["A"]["low"] = fr["A"]["wls"].min() + 0.1
    with pytest.raises(SystemExit):
        K.judge(fr)


# A true null with 30-hour overlap, a component of five days and slow volatility.
def test_size_of_the_weekly_test():
    from quantsys.model.vol_metrics import cosine_test                  # noqa: PLC0415
    g = np.random.default_rng(5)
    p = np.array([cosine_test(K.simulated_gaps(g, 104, 120, 3.0), 0.0, K.NU)["p_one_sided"] for _ in range(400)])
    assert 0.02 < (p < 0.05).mean() < 0.085


# ---- screen and fit ---------------------------------------------------------------------------------

def test_the_screen_reads_2019_only(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "HOME", tmp_path), monkeypatch.setattr(K, "CANDIDATES", ("A", "B", "C")), monkeypatch.setattr(K, "PAIRS", ("B", "A"))
    g, t = np.random.default_rng(0), pd.date_range("2017-12-01", "2020-06-01", freq="h", tz="UTC")
    after = t >= pd.Timestamp("2020-01-01", tz="UTC")
    for later in (1.0, 50.0):                                           # what happens after 2019 must not change the choice
        for s, step, vol in (("A", 1, 1.0), ("B", 1, 2.0), ("C", 100, 9.0)):
            q = np.rint(1e5 * np.exp(np.cumsum(g.normal(0, 0.005, len(t)))) / step) * step / 1e8
            pd.DataFrame({"open_time": t, "open": q, "high": q, "low": q, "close": q, "trades": np.where(after & (later > 1), 0, 9),
                          "quote_vol": vol * np.where(after & (s == "A"), later, 1.0)}).to_parquet(tmp_path / f"{s}_candles.parquet")
        r = K.screen()
        assert r["pairs"] == ("B", "A") and r["verdict"] == "SCREENED"


# The whole chain on small synthetic pairs: a structure of weekends that no simple correction has gives trees a gain
# there, noise does not.
@pytest.mark.parametrize("effect", [0.9, 0.0])
def test_the_chain_finds_a_weekend_structure_and_nothing_in_noise(effect, small, tmp_path, monkeypatch):
    monkeypatch.setattr(K, "HOME", tmp_path), monkeypatch.setattr(C, "PAIRS", K.PAIRS), monkeypatch.setattr(C.TB, "MAX_ITER", 60)
    monkeypatch.setattr(W, "ORIGINS", pd.DatetimeIndex(["2020-01-01", "2020-04-01"]))
    monkeypatch.setattr(C1, "lagged", lambda h: h)                      # terms without memory: one hour of delay would leave nothing
    for k, s in enumerate(K.PAIRS):
        h = world(k, "2018-01-01")
        g, t = np.random.default_rng(50 + k), h.index
        z = g.normal(size=len(t))
        h["y"] = h["xc_h"] + effect * np.where(t.dayofweek >= 5, np.abs(z) - 0.8, 0.0) + g.normal(0, 0.4, len(t))
        d = pd.DataFrame({"vol_std_5": z, "dow_sat": t.dayofweek.values >= 5, "lrv_24": h["xc_h"] - 3.4 + g.normal(0, 2, len(t)), "y": h["y"]}, index=t).astype(float)
        d = d.assign(wls=W.refit(h, t[2000:], F3.HAR_C_COLS)).dropna()
        d.assign(wls_lag=d["wls"], on_floor=K.on_floor(d["wls"], P.har_floor(h, d.index)), moves=30.0).to_parquet(tmp_path / f"{s}_inputs.parquet")
        h.to_parquet(tmp_path / f"{s}_har.parquet")
    with threadpool_limits(2):
        fr, info = K.run()
    r = K.judge(fr)
    assert len(info) == 2 and set(K.SIMPLE) <= set(fr["A"])
    assert (r["verdict"] == "TREES_BEYOND_SLOPES") if effect else (r["verdict"] == "NOT_SHOWN")
