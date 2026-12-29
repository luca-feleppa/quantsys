# PHASE1 intraday: causal measures, nothing held over a closure, a drift is not a phase, one reading per stage.
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts" / "research"))
import phase1_intraday as I  # noqa: E402
import phase1_judge as J  # noqa: E402

pytestmark = pytest.mark.filterwarnings("ignore::RuntimeWarning")


@pytest.fixture(scope="module")
def session():
    return I.fake("etf5", n_days=90, syms=1)["F0"]


def test_measures_ignore_the_future(session):
    d, cut = session, 5000
    e = d.copy()
    e.iloc[cut:, :5] *= 1.3
    a, b = I.measures(d, "etf5"), I.measures(e, "etf5")
    past = a["i"].values < cut
    for c in a.attrs["F"] + ["vol"]:
        x, y = a.loc[past, c].values.astype(float), b.loc[past, c].values.astype(float)
        assert np.allclose(x, y, rtol=0, atol=1e-4 * np.nanstd(x) + 1e-12, equal_nan=True), c


def test_no_position_and_no_target_across_the_night(session):
    x = I.measures(session, "etf5")
    slot = x["slot"].values
    assert x["flat"].values[slot >= 76].all() and not x["flat"].values[slot < 76][:-80].any()
    assert (x["ret"].values[slot >= 76] == 0).all()
    for h in I.AHEADS:
        ok = np.isfinite(x[f"bp_{h}"].values)
        assert slot[ok].max() == 76 - h                                 # last exit at the open of slot 77
    o = session["open"].values
    i = int(x["i"].values[10])
    assert x["bp_3"].values[10] == pytest.approx(1e4 * np.log(o[i + 4] / o[i + 1]), abs=1e-3)


def _round_the_clock(n_days=60):
    """Currency-like bars: New York days from 17:00 to 17:00, no weekend, constant activity."""
    ts = pd.date_range("2020-01-06", periods=n_days * 288, freq="5min", tz="UTC")
    p = 100 * np.exp(np.r_[0, np.cumsum(np.random.default_rng(1).normal(0, 2e-4, len(ts)))])
    o, c = p[:-1], p[1:]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.0001, "low": np.minimum(o, c) * .9999, "close": c, "volume": 5., "imb": np.nan}, index=ts)


def test_a_hole_is_not_crossed_and_is_paid_in_full():
    d = _round_the_clock()
    slot = I.clock(d.index, "forex")[1]
    j = int(np.flatnonzero(slot == 100)[45])                            # last bar before the hole
    e = d.drop(d.index[j + 1:j + 25])
    a, b = I.measures(d, "forex"), I.measures(e, "forex")
    at = lambda k: int(np.flatnonzero(b.index == d.index[k])[0])        # noqa: E731
    before, after = at(j), at(j + 25)
    assert after == before + 1
    F = b.attrs["F"]
    assert np.allclose(a[F].iloc[:before + 1].values.astype(float), b[F].iloc[:before + 1].values.astype(float), equal_nan=True, atol=1e-6)
    for w in I.WINDOWS:                                                 # windows come back only when they no longer see the hole
        z = b[f"ser_{w}"].values
        assert np.isfinite(z[before]) and np.isnan(z[after:after + w]).all() and np.isfinite(z[after + w])
    same_day = b["day"].values == b["day"].values[after]
    assert b.loc[same_day, "vwap"].iloc[before - np.flatnonzero(same_day)[0] + 1:].isna().all()
    for h in I.AHEADS:                                                  # t+1 .. t+1+h may not contain the hole
        assert b[f"bp_{h}"].iloc[before - h:before].isna().all() and np.isfinite(b[f"bp_{h}"].iloc[before - h - 1])
        assert np.isnan(b[f"bp_{h}"].iloc[before])
    o = d["open"].values                                                # nobody knew: the position stays open and takes the whole move
    assert not b["flat"].values[before - 1] and b["ret"].values[before - 1] == pytest.approx(o[j + 25] / o[j] - 1)


def test_a_usual_closure_is_not_held():
    d = _round_the_clock()
    slot = I.clock(d.index, "forex")[1]
    b = I.measures(d[(slot < 100) | (slot >= 112)], "forex")
    s = b["slot"].values
    late = b["day"].values > b["day"].values[0] + np.timedelta64(5, "D")
    assert b["flat"].values[late & (s == 98)].all() and b["flat"].values[late & (s == 99)].all() and not b["flat"].values[late & (s == 97)].any()
    assert (b["ret"].values[late & (s == 98)] == 0).all()
    # An hour never quoted has no volatility profile: the scale of the other hours must survive it.
    full = np.unique(b["day"].values)[-5:]
    assert np.isfinite(b["y_12"].values[np.isin(b["day"].values, full[:-1]) & (s >= 150) & (s < 260)]).all()


def test_a_drift_is_not_a_phase():
    g, n = np.random.default_rng(0), 60000
    ts = pd.date_range("2020-01-01", periods=n, freq="5min", tz="UTC")
    move = g.choice([-1., 1.], n)
    y = g.normal(.2, 1, n)
    D = pd.DataFrame({"ser_24": move, "y_12": y, "bp_12": y, "day": ts.tz_localize(None).normalize()}, index=ts)
    score = np.clip(.5 + .4 * move + g.normal(0, .05, n), 0, 1)         # calls "trend" every rise
    f = move * y
    naive = f[score >= 2 / 3].mean() - f[score <= 1 / 3].mean()
    assert naive > .3
    mixed = np.where(g.random(n) < .3, 1 - score, score)                # both directions present in both sets
    assert abs(I.separation(D, mixed, 24, 12, 1e-4, 200)["D"]) < .06


def test_reserved_sample():
    with pytest.raises(ValueError):
        I.load("crypto", "BTCUSDT", "2026-10-23")


def test_an_empty_cell_is_not_a_zero():
    n = 5000
    ts = pd.date_range("2020-01-01", periods=n, freq="5min", tz="UTC")
    y = np.random.default_rng(0).normal(0, 1, n)
    D = pd.DataFrame({"ser_24": np.ones(n), "y_12": y, "bp_12": y, "day": ts.tz_localize(None).normalize()}, index=ts)
    assert np.isnan(I.separation(D, np.linspace(0, 1, n), 24, 12, 1e-4, 50)["D"])


def _reader(D=.1, sharpe=1., t_alpha=1.):
    def f(fr, kind, start, end, inn):
        s = {"sharpe": sharpe, "t": 1., "t_alpha": t_alpha}
        z = {"trend_phase": s, "range_phase": s | {"sharpe": -1.}, "trend_open": s, "range_open": s, "long": s, "days": 9, "months": 12}
        R = pd.DataFrame({k: [0.] for k in z if k not in ("days", "months")})
        return {"separation": {"24/12": {"D": D, "t": 2., "weeks": 52}, "12/1": {"D": 9.}}, "strategies": z if inn["strategies"] else {}}, R
    return f


@pytest.fixture
def gate(tmp_path, monkeypatch):
    monkeypatch.setattr(I, "OUT", tmp_path)
    monkeypatch.setattr(I, "FROZEN", tmp_path)
    monkeypatch.setattr(I.V, "admitted", list)
    fr = tmp_path / "frozen_intraday_etf5.json"

    def develop(model=True, strategies=True, rules="{}"):
        fr.write_text(rules)
        (tmp_path / "phase1_intraday_dev_etf5.json").write_text(json.dumps({"enters": {"model": model, "strategies": strategies}, "frozen_sha256": J.digest(fr)}))
    develop()
    develop.path = tmp_path
    return develop


def _family(path, *groups):
    (path / "phase1_family.json").write_text(json.dumps({"groups": list(groups)}))


def test_one_reading_and_only_what_passed_is_shown(gate):
    v = I.reading("val", "etf5", _reader(D=-.1))
    assert set(v["claims"]) == {"model", "trend_phase", "range_phase"}
    assert v["claims"]["model"] == {"family": "phase", "D": -.1, "t": 2., "df": 51} and v["claims"]["trend_phase"]["df"] == 11
    with pytest.raises(FileExistsError):
        I.reading("val", "etf5", _reader())
    _family(gate.path, "etf5")                                          # the hourly name does not open the intraday test
    with pytest.raises(SystemExit, match="not in the family"):
        I.reading("test", "etf5", _reader())
    _family(gate.path, "intraday_etf5")
    t = I.reading("test", "etf5", _reader())
    assert set(t["claims"]) == {"trend_phase"} and t["separation"] is None
    assert set(t["strategies"]) == {"trend_phase", "trend_open", "long", "days", "months"}


def test_an_interrupted_reading_is_a_reading(gate):
    def broken(*a):
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        I.reading("val", "etf5", broken)
    with pytest.raises(FileExistsError):
        I.reading("val", "etf5", _reader())


def test_refusals(gate, monkeypatch):
    gate(model=False, strategies=False)
    with pytest.raises(SystemExit, match="did not enter"):
        I.reading("val", "etf5", _reader())
    gate()
    (gate.path / "frozen_intraday_etf5.json").write_text("{ }")
    with pytest.raises(SystemExit, match="not the published"):
        I.reading("val", "etf5", _reader())
    gate()
    I.reading("val", "etf5", _reader())
    _family(gate.path, "intraday_etf5")
    monkeypatch.setattr(I, "code", lambda: "other")
    with pytest.raises(SystemExit, match="code changed"):
        I.reading("test", "etf5", _reader())
    monkeypatch.setattr(sys, "argv", ["x", "dev", "forex"])             # any validation closes the choice for every group
    with pytest.raises(SystemExit, match="chosen again"):
        I.main()


def test_no_reading_while_a_group_is_missing(gate, monkeypatch):
    def missing():
        raise SystemExit("development still to compute")
    monkeypatch.setattr(I.V, "admitted", missing)
    with pytest.raises(SystemExit, match="still to compute"):
        I.reading("val", "etf5", _reader())
    assert not list(gate.path.glob("*.lock"))


def test_only_the_measure_enters(gate):
    gate(strategies=False)
    assert set(I.reading("val", "etf5", _reader())["claims"]) == {"model"}


def test_entry_rule():
    e = lambda t, *h: I.entry({"D": .1, "t": t}, dict(zip(I.TWIN, h)))  # noqa: E731
    assert e(1.7, -1, .1) == {"model": True, "strategies": True}
    assert e(1.6, 1, 1) == {"model": False, "strategies": False}
    assert e(9., -1, -1) == {"model": True, "strategies": False}
    assert I.entry({"D": np.nan, "t": np.nan}, {"a": 1}) == {"model": False, "strategies": False}


def test_a_real_reading_carries_twins_and_long(monkeypatch):
    src = I.fake("etf5", n_days=330, syms=2)
    monkeypatch.setitem(I.GROUPS, "etf5", list(src))
    monkeypatch.setattr(I, "cost", lambda *a: 1e-4)
    monkeypatch.setattr(I, "PAIRS", [(24, 12)])
    monkeypatch.setattr(I, "load", lambda k, n, end: src[n])
    z = {"ci": [[4, 0, 0, 1, 12, 0]], "cf": [[.5, 0., 99.]]}
    g = {"ci": [[4, 1, 0, 1, 12, 0]], "cf": [[.5, 0., 99.]]}
    fr = {"names": list(src), "families": {"trend_open": z, "range_open": z, "trend_phase": g, "range_phase": g}}
    res, R = I.read(fr, "etf5", "2020-12-01", "2021-04-01", {"model": True, "strategies": True})
    # A fee on the twin must not become alpha of the strategy: with trading ten times dearer the twin's coefficient stays put.
    seen = []
    monkeypatch.setattr(I.J, "alpha", lambda v, Z, lag=10: seen.append(Z) or (0., 0.))
    for fee in (1e-4, 1e-3):
        monkeypatch.setattr(I, "cost", lambda *a, fee=fee: fee)
        I.read(fr, "etf5", "2020-12-01", "2021-04-01", {"model": True, "strategies": True})
    assert np.allclose(seen[0], seen[2])
    assert set(R) == {"long", "trend_open", "range_open", "trend_phase", "range_phase"} and R.index.min() >= pd.Timestamp("2020-12-01")
    assert {"t_alpha", "alpha_yearly", "sharpe", "t"} <= set(res["strategies"]["trend_phase"])
    assert set(I.claims(res, {"model": True, "strategies": True})) == {"model", "trend_phase", "range_phase"}
