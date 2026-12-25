# TF1: locked constants, the sign and dates of the two legs, dividends, three verdicts, reserved days left out.
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("tf1_judge", ROOT / "scripts" / "research" / "tf1_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)


def flat(start="2024-01-01", end="2024-03-29"):
    d = pd.bdate_range(start, end)
    return pd.DataFrame({"open": 100.0, "high": 100.0, "low": 100.0, "close": 100.0, "adjusted_close": 100.0}, index=d)


def test_preregistered_constants():
    assert (K.OLD, K.NEW, K.KNOWN) == (("2003-01-01", "2021-12-31"), ("2022-01-01", "2026-10-21"), "2023-10-01")
    assert (K.COST, K.ALPHA, K.PUBLISHED, K.MIN_EVENTS) == (5.0, 0.05, 24.0, 50)


def test_a_spike_at_the_opening_is_earned_twice():
    d = flat()
    d.loc["2024-01-19", "open"] = 101.0                                 # third Friday: up 1% in the night, back during the day
    r = K.fridays(d)
    assert r.at[pd.Timestamp("2024-01-19"), "gain"] == pytest.approx(100 + 1e4 / 101)
    assert list(r.index[r["third"]].strftime("%m-%d")) == ["01-19", "02-16", "03-15"]
    assert (r["gain"].drop(pd.Timestamp("2024-01-19")) == 0).all()


def test_a_dividend_is_not_a_loss_of_the_night():
    d = flat()
    d.loc["2024-01-19":, ["open", "high", "low", "close"]] = 99.0       # ex-dividend of 1 on the event
    d.loc[:"2024-01-18", "adjusted_close"] = 99.0
    d.loc["2024-01-19":, "adjusted_close"] = 99.0
    assert K.fridays(d).at[pd.Timestamp("2024-01-19"), "gain"] == pytest.approx(0)


def test_three_verdicts():
    when = pd.date_range("2022-01-21", "2026-10-16", periods=55)
    x = pd.Series(np.tile([-60.0, 60.0], 28)[:55], index=when)
    assert K.judge(x + 30)["verdict"] == "PASS"
    assert K.judge(x)["verdict"] == "REFUTED"
    assert K.judge(2 * x + 20)["verdict"] == "NOT_SHOWN"
    late = (x + 60).where(when < K.KNOWN, -1.0)
    assert K.judge(late)["verdict"] != "PASS"


def test_the_control_needs_a_spike_and_not_a_night_premium():
    rng = np.random.default_rng(0)
    third, others = pd.Series(rng.normal(20, 60, 224)), pd.Series(rng.normal(20, 60, 750))
    assert K.one_sided(third)["p"] < 0.01 and K.contrast(third, others)["p"] > 0.05
    assert K.contrast(third + 27, others)["p"] < 0.01


def test_reserved_days_and_changed_files(tmp_path, monkeypatch):
    d = flat("2026-10-01", "2026-11-30").reset_index(names="date")
    d["date"] = d["date"].dt.strftime("%Y-%m-%d")
    f = tmp_path / "vti.json"
    f.write_text(json.dumps(d.to_dict("records")))
    monkeypatch.setattr(K, "FILE", f)
    with pytest.raises(SystemExit, match="registered"):
        K.bars()
    monkeypatch.setattr(K, "SHA", hashlib.sha256(f.read_bytes()).hexdigest()[:16])
    assert K.bars().index[-1] == pd.Timestamp("2026-10-21")
