# CONF1CAL: locked constants, B* equal to a slow loop and blind to unrealized labels, K1 only after H1, the floor that can only
# withdraw a PASS, the whole reading on invented prices, nothing read before CONF1.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("conf1_cal_judge", ROOT / "scripts" / "vol" / "conf1_cal_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)


def test_preregistered_constants():
    assert (K.ALPHA, K.CLAIM, K.COSINES, K.WARMUP_D) == (0.05, 0.95, 24, 180)


@pytest.fixture(scope="module")
def world():
    g, idx = np.random.default_rng(1), pd.date_range("2000-01-01", periods=3 * 8760, freq="h")
    cell = idx.dayofweek * 24 + idx.hour
    wls = pd.Series(g.normal(-7, .5, len(idx)), index=idx)
    y = wls + .3 * np.sin(np.asarray(cell) / 9) + g.normal(0, .6, len(idx))
    low = pd.Series(g.random(len(idx)) < .01, index=idx)
    return wls, y, low, idx[(idx >= "2001-10-22") & (idx < "2002-10-22")]


def test_baseline_equals_a_slow_loop_and_ignores_the_future(world):
    wls, y, low, t = world
    b = K.C.calendar_har(wls, y, low, t[0], t[-1])[t]
    for x in t[::997]:
        q = x.to_period("Q").start_time
        past = [k for k in wls.index[wls.index <= q - pd.Timedelta(hours=31)] if (k.dayofweek, k.hour) == (x.dayofweek, x.hour) and not low[k]]
        assert b[x] == pytest.approx(wls[x] + np.log(np.mean([np.exp(y[k] - wls[k]) for k in past])), abs=1e-12)
    late = y.copy()
    late[late.index > pd.Timestamp("2001-10-01") - pd.Timedelta(hours=31)] += 5
    first = t[t < "2002-01-01"]
    assert np.array_equal(K.C.calendar_har(wls, late, low, t[0], t[-1])[first], b[first])


def frame(world, noise):
    wls, y, low, t = world
    g = np.random.default_rng(2)
    b = K.C.calendar_har(wls, y, low, t[0], t[-1])[t]
    good = y[t] + g.normal(0, noise, len(t))
    return pd.DataFrame({"y": y[t], "wls": wls[t], "cal": b, "g3": good, "nn": b, "g2": b})


def test_k1_only_after_h1(world):
    f, none = frame(world, .3), np.zeros(8760, bool)
    assert K.judge(f, none, True)["K1"]["outcome"] == "PASS"
    assert K.judge(f, none, False)["K1"]["outcome"] == "NOT_TESTED"
    assert K.judge(f.assign(g3=f["cal"]), none, True)["K1"]["outcome"] == "NOT_SHOWN"


def test_a_pass_that_rests_on_floor_hours_is_withdrawn(world):
    f, bad = frame(world, .3), np.zeros(8760, bool)
    bad[1000:1200] = True
    f["g3"] = f["cal"].where(~bad, f["y"])
    f.loc[bad, "cal"] -= 6
    r = K.judge(f, bad, True)["K1"]
    assert r["ratio"] <= K.CLAIM and r["without_floor_hours"]["ratio"] == pytest.approx(1)
    assert r["outcome"] == "NOT_SHOWN"


# The whole path on invented prices with a hole, in a folder of its own, with the dates moved back.
@pytest.fixture()
def reading(monkeypatch, tmp_path):
    guard = K._load("conf1_guard")
    j, g, end = guard.J, np.random.default_rng(3), pd.Timestamp("2021-02-15")
    t = pd.date_range("2020-01-01", end + 40 * guard.HOUR, freq="h", tz="UTC")
    keep = ~((t >= "2021-01-10 05:00") & (t < "2021-01-10 09:00"))
    raw = pd.DataFrame({"open_time": t, "close": 100 * np.exp(np.cumsum(g.standard_t(5, len(t)) * .005))})[keep].reset_index(drop=True)
    for x, v in ((guard, "END"), (j, "END")):
        monkeypatch.setattr(x, v, end if x is guard else str(end))
    monkeypatch.setattr(j, "HOME", tmp_path)
    monkeypatch.setattr(j, "report", lambda stage: tmp_path / f"conf1_{stage}.json")
    monkeypatch.setattr(j, "assert_frozen", lambda *a, **k: None)
    monkeypatch.setattr(guard, "saved", lambda home: (raw.copy(), None))
    load = K._load
    monkeypatch.setattr(K, "_load", lambda name: guard if name == "conf1_guard" else load(name))
    har = j.F3.build_har_cj_frame(raw[guard.naive(raw) < end + j.F3.H * guard.HOUR].reset_index(drop=True), j.F3.H, 24)
    i = har.index[(har.index >= "2020-12-15") & (har.index < end)]
    f = pd.DataFrame({"y": har.loc[i, "y"], "wls": j.F3.refit_har(har, i)["wls"]})
    for k in ("g3", "nn", "g2"):
        f[k] = f["y"] + g.normal(0, .02, len(f))

    def save(f, **change):
        r = K.judge(f.assign(cal=f["wls"]), np.zeros(len(f), bool), True)["off_gate"]
        done = {"folder": "x", "floor_labels": {"wls": [], "lag": [str(i[7])]}, "H1": {"final": "CONFIRMED", "ratio": r["g3_vs_wls"]["ratio"]}, "H3": {"ratio": r["nn_vs_wls"]["ratio"]}}
        j.report("after").write_text(json.dumps(done))
        f.assign(**change).to_parquet(tmp_path / "forecasts.parquet")
    return f, save


def test_whole_reading(reading):
    f, save = reading
    save(f)
    r = K.read()
    assert r["K1"]["outcome"] == "PASS" and r["K1"]["n"] == len(f)
    assert r["floor_hours"] == 1 and r["K1"]["without_floor_hours"]["n"] == len(f) - 1      # the lagged floor counts


@pytest.mark.parametrize("change, message", [({"wls": np.nan}, "nothing scored"), ({"g3": 0.0}, "H1"), ({"nn": 0.0}, "H3")])
def test_forecasts_that_are_not_those_of_conf1_stop(reading, change, message):
    f, save = reading
    save(f, **change)
    with pytest.raises(SystemExit, match=message):
        K.read()


def test_conf1_comes_first(monkeypatch, tmp_path):
    guard = K._load("conf1_guard")
    monkeypatch.setattr(guard.J, "report", lambda stage: tmp_path / f"conf1_{stage}.json")
    monkeypatch.setattr(K, "_load", lambda name: guard)
    with pytest.raises(SystemExit, match="CONF1 comes first"):
        K.read()
