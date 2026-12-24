# MEND1: locked constants, the bond arithmetic, the window that uses only the calendar, two conditions both needed, one reading.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("mend1_judge", ROOT / "scripts" / "research" / "mend1_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)


def test_preregistered_constants():
    assert K.SPAN == {"EU": ("2010-01", "2026-09"), "US": ("2019-01", "2026-09")} and K.PAPER == ("1990-01", "2018-12")
    assert (K.DAYS, K.COST, K.ALPHA, K.MIN_DAYS, K.MIN_MONTHS, K.MAX_MOVE) == (3, 4.0, 0.05, 15, 0.95, 60.0)
    assert K.CONTROL == (15.0, 35.0, 0.01)


# A flat curve, so no carry, whose yield falls by `last` bps on each of the last three days and by `rest` on the others.
def curve(last=0.0, rest=0.0, noise=0.0, start="2009-12-01", end="2026-09-30", seed=0):
    d = pd.bdate_range(start, end)
    m = pd.Series(d.to_period("M"), index=d)
    left = m.groupby(m).transform("size") - m.groupby(m).cumcount()    # 1 on the last day
    step = np.where(left <= 3, -last, -rest) + noise * np.random.default_rng(seed).normal(size=len(d))
    y = 3 + np.cumsum(step) / 100
    return pd.DataFrame({"y1": y, "y9": y, "y10": y}, index=d)


def test_return_of_a_bond_held_and_sold():
    y = pd.DataFrame({"y1": [2.0, 2.0], "y9": [3.9, 3.4], "y10": [4.0, 3.5]}, index=pd.to_datetime(["2020-01-01", "2021-01-01"]))
    dt = 366 / 365
    end = 3.5 - dt * 0.1                                                # a year later it is a 9-year bond
    price = lambda r, n: np.exp(-r / 100 * n)                           # noqa: E731
    want = 1e4 * (np.log(price(end, 10 - dt) / price(4.0, 10)) - 0.02 * dt)
    assert K.hold(y, *y.index) == pytest.approx(want)


def test_window_is_the_last_three_days_and_the_rest_excludes_it():
    m = K.months(curve(last=2.0, rest=0.0), ("2010-01", "2010-12"))
    assert len(m) == 12 and m["window"].sub(60).abs().max() < 0.2 and m["rest"].abs().max() < 1e-9
    m = K.months(curve(last=0.0, rest=1.0), ("2010-01", "2010-12"))
    assert m["window"].abs().max() < 1e-9 and m["rest"].sub(30).abs().max() < 0.3


def test_days_after_the_month_do_not_enter():
    y = curve(noise=5.0)
    a = K.months(y, ("2010-01", "2015-06"))
    z = y.copy()
    z.loc["2015-07-01":] += 7.0
    pd.testing.assert_frame_equal(a, K.months(z, ("2010-01", "2015-06")))


# Eurex is closed on 24 and 31 December, the ECB curve is not.
def test_european_window_ends_on_a_day_that_trades(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "HOME", tmp_path)
    d = pd.bdate_range("2013-12-02", "2014-01-10")
    for n in (1, 9, 10):
        pd.DataFrame({"TIME_PERIOD": d, "OBS_VALUE": 2.0}).to_csv(tmp_path / f"ecb{n}.csv", index=False)
    y = K.curve("EU")
    assert y.loc[:"2013-12-31"].index[-1] == pd.Timestamp("2013-12-30") and pd.Timestamp("2013-12-24") not in y.index and len(y) == len(d) - 2


def test_both_conditions_are_needed():
    span = K.SPAN["EU"]
    assert K.judge(K.months(curve(last=2.0, noise=5.0), span))["p"] < 0.01
    # Yields fall by the same amount every day: a long position gains, there is no month end.
    falling = K.judge(K.months(curve(last=0.4, rest=0.4, noise=0.5, start="2018-12-01"), K.SPAN["US"]))
    assert falling["A_net"]["p"] < 0.01 and falling["B_above_rest"]["p"] > 0.05 and falling["p"] > 0.05
    cheap = K.judge(K.months(curve(last=0.1, rest=-0.2, noise=0.5), span))          # above the other days, below the cost
    assert cheap["B_above_rest"]["p"] < 0.01 and cheap["A_net"]["p"] > 0.05 and cheap["p"] > 0.05


def test_size_without_effect():
    hits = [K.judge(K.months(curve(noise=5.0, seed=s, start="2018-12-01"), K.SPAN["US"]))["p"] <= 0.05 for s in range(200)]
    assert np.mean(hits) <= 0.05


def test_holm():
    p = lambda a, b: K.verdict({"EU": {"p": a}, "US": {"p": b}})        # noqa: E731
    assert p(0.02, 0.04) == {"EU": "PASS", "US": "PASS"} and p(0.03, 0.04) == {"EU": "NOT_SHOWN", "US": "NOT_SHOWN"}
    assert p(0.02, 0.06) == {"EU": "PASS", "US": "NOT_SHOWN"}


def test_one_reading_after_the_controls(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "OUT", tmp_path)
    monkeypatch.setattr(K, "curve", lambda r: curve(last=2.5, noise=5.0, start="1989-12-01" if r == "US" else "2009-12-01"))
    run = lambda stage: (monkeypatch.setattr("sys.argv", ["x", stage]), K.main())   # noqa: E731
    with pytest.raises(SystemExit, match="controls"):
        run("read")
    monkeypatch.setattr(K, "CONTROL", (0.0, 200.0, 0.01))
    run("controls")
    kept = json.loads(K.report("controls").read_text(encoding="utf-8"))
    assert kept["verdict"] == "PASSED" and "window" not in json.dumps(kept["count"])
    run("read")
    assert json.loads(K.report("read").read_text(encoding="utf-8"))["verdict"] == {"EU": "PASS", "US": "PASS"}
    for stage in ("controls", "read"):
        with pytest.raises(SystemExit, match="once"):
            run(stage)
    with pytest.raises(SystemExit, match="before"):
        run("download")
