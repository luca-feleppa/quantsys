# WF22 positioning inputs: no value may depend on anything after the close of its bar.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_s = importlib.util.spec_from_file_location("wf22_positioning", Path(__file__).resolve().parents[1] / "scripts/vol/wf22_positioning.py")
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)
HOUR = pd.Timedelta(hours=1)


def metrics(n_days=12):
    rng, at = np.random.default_rng(1), pd.date_range("2022-03-01", periods=n_days * 288, freq="5min")
    cols = ("sum_open_interest", "count_long_short_ratio")
    m = pd.DataFrame({c: np.exp(rng.normal(0, 0.1, len(at))) for c in cols}).assign(at=at)
    hours = pd.date_range("2022-02-25", periods=(n_days + 4) * 24, freq="h")
    vol = rng.uniform(1, 2, len(hours))
    return m, pd.DataFrame({"vol": vol, "buy": vol * rng.uniform(0.4, 0.6, len(hours))}, hours)


def snapshots(n_days=25):
    rng, at = np.random.default_rng(2), pd.date_range("2023-01-01", periods=n_days * 24 * 80, freq="45s")
    d = pd.concat([pd.DataFrame({"timestamp": at, "percentage": b, "depth": abs(b) * np.exp(rng.normal(0, 0.2, len(at)))})
                   for b in (-5, -1, -0.2, 0.2, 1, 5)])
    return d.assign(notional=d["depth"] * 20000 * (1 + d["percentage"] / 200))


@pytest.mark.parametrize("cut", ["2022-03-08 13:37:20", "2022-03-10 04:00:00", "2022-03-11 22:59:59"])
def test_open_interest_truncation(cut):
    cut, (m, v) = pd.Timestamp(cut), metrics()
    assert W.same(W.oi_features(m, v), W.oi_features(m[m["at"] < cut], v[v.index + HOUR <= cut]), cut) > 100


@pytest.mark.parametrize("cut", ["2023-01-18 07:41:10", "2023-01-22 00:00:00"])
def test_depth_truncation(cut):
    cut, d = pd.Timestamp(cut), snapshots()
    full = W.depth_features(W.depth_hours(d))
    assert W.same(full, W.depth_features(W.depth_hours(d[d["timestamp"] < cut])), cut) > 400
    assert full["dp_near"].notna().any()


def test_crossed_book_is_dropped():
    d = snapshots(2)
    bad = d["timestamp"].between("2023-01-02 05:00", "2023-01-02 05:59:59")
    d.loc[bad & (d["percentage"] == -1), "notional"] *= 1.05
    h = W.depth_hours(d)
    assert pd.Timestamp("2023-01-02 05:00") not in h.index and len(h) == 47


# The row stamped five minutes before the close is the last one a bar may see.
def test_open_interest_waits_five_minutes():
    m, v = metrics()
    t = pd.Timestamp("2022-03-09 10:00")
    base = W.oi_features(m, v).loc[t]
    for minute, moves in ((55, True), (60, False)):
        x = m.copy()
        x.loc[x["at"] == t + pd.Timedelta(minutes=minute), "sum_open_interest"] *= 3
        assert (W.oi_features(x, v).loc[t, "oi_turnover"] != base["oi_turnover"]) == moves
    assert base["age_oi_min"] == 5


def test_duplicates_order_and_gaps():
    m, v = metrics()
    ref = W.oi_features(m, v)
    pd.testing.assert_frame_equal(ref, W.oi_features(pd.concat([m, m]).sample(frac=1, random_state=0), v))
    t = pd.Timestamp("2022-03-09 10:00")
    hole = m[~m["at"].between(t, t + pd.Timedelta(minutes=55))]
    got = W.oi_features(hole, v)
    assert np.isnan(got.loc[t, "oi_turnover"]) and np.isnan(got.loc[t + 24 * HOUR, "oi_chg24"])


# The source repeats its last row while it is down: the bar must be empty, not stale.
def test_frozen_rows_are_not_observations():
    m, v = metrics()
    t = pd.Timestamp("2022-03-09 10:00")
    stuck, before = m["at"].between(t, t + 3 * HOUR), m[m["at"] < t].iloc[-1]
    for c in ("sum_open_interest", "count_long_short_ratio"):
        m.loc[stuck, c] = before[c]
    got = W.oi_features(m, v)
    assert got.loc[t:t + 2 * HOUR, ["oi_turnover", "oi_crowd", "age_oi_min"]].isna().all().all()
    assert got.loc[t + 3 * HOUR, "age_oi_min"] == 5


def test_release_times_follow_daylight_saving():
    c = W.calendar()
    assert pd.Timestamp("2022-03-10 13:30") in c["cpi"] and pd.Timestamp("2022-04-12 12:30") in c["cpi"]
    assert pd.Timestamp("2024-03-08 13:30") in c["nfp"] and pd.Timestamp("2024-04-05 12:30") in c["nfp"]
    assert pd.Timestamp("2022-12-14 19:00") in c["fomc"] and pd.Timestamp("2022-11-02 18:00") in c["fomc"]
    assert [len(c[k][c[k].year < 2025]) for k in ("fomc", "cpi", "nfp")] == [47, 72, 72]
    assert not any(str(d.date()) in ("2020-03-03", "2020-03-15", "2020-03-18") for d in c["fomc"])
    assert all(d.dayofweek < 5 for e in c.values() for d in e)


def test_event_window_is_the_target_span():
    x = W.event_features(pd.date_range("2022-06-08", "2022-06-16 12:00", freq="h"), W.calendar())
    cpi, fomc = pd.Timestamp("2022-06-10 12:30"), pd.Timestamp("2022-06-15 18:00")
    assert x.loc[pd.Timestamp("2022-06-10 11:00"), "ev_h_cpi"] == 0.5    # bar closes at 12:00, release 12:30
    assert x.loc[pd.Timestamp("2022-06-10 12:00"), "ev_h_cpi"] == W.EV_FAR
    assert x.loc[fomc - HOUR, "ev_h_fomc"] == 0                          # the first target bar opens with the announcement
    assert x.loc[fomc - 30 * HOUR, "ev_h_fomc"] == 29 and x.loc[fomc - 31 * HOUR, "ev_h_fomc"] == W.EV_FAR
    now = x.index + HOUR
    n = sum(((e >= now) & (e < now + 30 * HOUR)).astype(int) for e in (cpi, fomc))
    assert (x["ev_n30"].values == n).all()


def test_calendar_must_reach_past_the_grid():
    with pytest.raises(IndexError):
        W.event_features(pd.date_range("2025-03-01", periods=3, freq="h"), W.calendar())
