# MEND2: locked constants, bond arithmetic, the calendar-only window, a dead effect that cannot pass, reserved rows, one reading.
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("mend2_judge", ROOT / "scripts" / "research" / "mend2_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)


def test_preregistered_constants():
    assert (K.SPAN, K.RECENT, K.END) == (("2000-01", "2026-09"), "2021-01", "2026-09-30")
    assert (K.DAYS, K.COST, K.ALPHA, K.MIN_DAYS, K.MIN_MONTHS, K.MAX_MOVE) == (3, 4.0, 0.05, 15, 0.95, 60.0)
    assert (K.RUNS, K.MIN_POWER, K.MAX_SIZE, K.COUPONS) == (1000, 0.80, 0.07, {"JP": 2, "SE": 1})


# Yields fall by `last` bps on each of the last three days until `until`, with noise on every day.
def curve(last=0.0, noise=0.0, until="2099", seed=0):
    d = pd.bdate_range("1999-12-01", "2026-09-30")
    m = pd.Series(d.to_period("M"), index=d)
    left = m.groupby(m).transform("size") - m.groupby(m).cumcount()
    step = np.where((left <= 3) & (d < pd.Timestamp(until if until != "2099" else "2099-01-01")), -last, 0.0) + noise * np.random.default_rng(seed).normal(size=len(d))
    y = 3 + np.cumsum(step - step.mean()) / 100
    return pd.DataFrame({"fund": 0.0, "y_end": y, "y10": y}, index=d)


@pytest.mark.parametrize("f", [1, 2])
@pytest.mark.parametrize("y", [-0.2, 0.0, 3.0])
def test_par_bond_is_worth_its_face_and_grows_at_its_own_yield(f, y):
    assert K.price(y, y, 0.0, f) == pytest.approx(1.0)
    assert K.price(y, y, 0.25, f) == pytest.approx((1 + y / 100 / f) ** (f * 0.25))


def test_return_against_a_bond_priced_payment_by_payment():
    y = pd.DataFrame({"fund": [2.0, 2.0], "y_end": [3.9, 3.4], "y10": [4.0, 3.5]}, index=pd.to_datetime(["2020-01-01", "2020-01-07"]))
    dt = 6 / 365
    end = 3.5 - dt * 0.1
    paid = sum(0.02 / (1 + end / 200) ** (2 * (k / 2 - dt)) for k in range(1, 21)) + 1 / (1 + end / 200) ** (2 * (10 - dt))
    assert K.hold(y, *y.index, 2) == pytest.approx(1e4 * np.log(paid) - 200 * dt)


def test_window_is_the_last_three_days_and_later_days_do_not_enter():
    y = curve(noise=4.0)
    z = y.copy()
    z.loc["2015-07-01":] += 0.5
    a, b = K.months(y, 1), K.months(z, 1)
    pd.testing.assert_frame_equal(a.loc[:"2015-06"], b.loc[:"2015-06"])
    z = y.copy()
    z.loc[y.loc["2015-06"].index[-3]:"2015-06-30"] -= 0.01             # one basis point lower from the first day of the window
    d = K.months(z, 1).loc["2015-06"] - a.loc["2015-06"]
    assert 7 < d["window"] < 10 and d["rest"] == 0


def test_a_live_effect_passes_and_a_finished_one_does_not(monkeypatch):
    monkeypatch.setattr(K, "curve", lambda c: curve(last=0.8, noise=3.0, seed=len(c) + ord(c[0])))
    assert K.judge(K.basket())["verdict"] == "PASS"
    dead = K.basket()
    dead.loc[dead.index >= pd.Period("2021-01"), "window"] -= 30
    j = K.judge(dead)
    assert j["p"] <= 0.05 and j["C_net_since_recent"]["mean_bps"] < 0 and j["verdict"] == "NOT_SHOWN"


def test_reserved_rows_never_reach_the_disk(tmp_path, monkeypatch):
    import requests
    text = "Interest Rate\nDate,1Y,9Y,10Y\n2026/9/30,1,2,3\n2026/10/22,1,2,3\n2026/11/30,1,2,3\n"
    monkeypatch.setattr(K, "HOME", tmp_path / "m")
    monkeypatch.setattr(requests, "get", lambda *a, **k: SimpleNamespace(content=text.encode(), raise_for_status=lambda: None))
    K.download()
    assert "2026/9/30" in (tmp_path / "m" / "jp.csv").read_text() and "2026/1" not in (tmp_path / "m" / "jp.csv").read_text()
    assert all("2026-09-30" in K.RIKSBANK for _ in K.SERIES)


def test_only_japan_above_the_cost_makes_a_replication():
    w = pd.Series([3.0, 6.0, 4.5])
    assert (K.reading("PASS", w), K.reading("PASS", w - 2), K.reading("NOT_SHOWN", w)) == ("REPLICATED", "SWEDEN_FOLLOWS_THE_EURO_AREA", "NOT_SHOWN")


def test_changed_files_stop_every_stage(tmp_path, monkeypatch):
    f = tmp_path / "x.csv"
    f.write_text("a")
    monkeypatch.setattr(K, "SHA", {f: "0" * 16})
    monkeypatch.setattr(K, "OUT", tmp_path)
    K.report("controls").write_text(json.dumps({"verdict": "PASSED"}), encoding="utf-8")
    for stage in (K.count, K.controls, K.read):
        with pytest.raises(SystemExit, match="registered"):
            stage()


def test_reading_needs_passed_controls(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "OUT", tmp_path)
    with pytest.raises(SystemExit):
        K.read()
    K.report("controls").write_text(json.dumps({"verdict": "FAILED"}), encoding="utf-8")
    with pytest.raises(SystemExit):
        K.read()
