# OPA1: the rule sees nothing after the entry, returns of tendered and lapsed offers, clustered errors, verdicts, missing outcomes.
import hashlib
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("opa1_judge", ROOT / "scripts" / "research" / "opa1_judge.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
RATE = pd.Series([2.0], index=pd.to_datetime(["2004-09-06"]))


def deals(n=80, **over):
    start = pd.date_range("2008-02-01", "2026-06-30", periods=n)
    d = pd.DataFrame({"target": "x", "kind": "mandatory", "start": start, "offer": 10.0, "entry_date": start - pd.Timedelta(days=3), "entry": 10.0, "pre": 8.0,
                      "final": 10.0, "lapsed": 0, "pay_date": start + pd.Timedelta(days=30)}, index=pd.RangeIndex(n, name="i"))
    return d.assign(**over)


def test_only_deals_at_or_below_the_offer_are_bought():
    d = deals(4, entry=[9.9, 10.0, 10.01, np.nan])
    assert list(K.buyable(d).index) == [0, 1]
    assert list(K.buyable(d.drop(columns=["final", "lapsed"])).index) == [0, 1]    # outcomes are not needed to choose


def test_return_of_a_raise_a_plain_exit_and_a_lapse():
    r = K.returns(deals(3, final=[11.0, 10.0, 10.0], lapsed=[0, 0, 1]), RATE)
    funding = 2.0 * 33 / 365
    assert r.tolist() == pytest.approx([10 - K.COST_IN - funding, -K.COST_IN - funding, -20 - K.COST_OUT - K.COST_IN - funding])


def test_clustering_widens_the_error_when_raises_come_together():
    when = pd.Series(pd.date_range("2008-01-01", "2026-06-30", periods=100))
    wave = pd.Series(np.where(when.dt.year.isin((2012, 2013)), 10.0, -1.0))
    alone = wave.sample(frac=1, random_state=1).reset_index(drop=True)
    assert K.clustered(wave, when)["se"] > 1.5 * K.clustered(alone, when)["se"]


def test_verdicts():
    when = deals()["start"]
    x = pd.Series(np.tile([-1.0, 4.0], 40))
    assert K.judge(x, when, x)["verdict"] == "PASS"
    assert K.judge(x * 0 - 0.5 + 0.01 * np.arange(80) % 2, when, x)["verdict"] == "REFUTED"
    assert K.judge(x.where(when < "2020", -1.0), when, x)["verdict"] != "PASS"             # no longer alive
    assert K.judge(pd.Series(np.tile([0.2, 0.4], 40)), when, x)["verdict"] == "REFUTED"    # certain but too small


@pytest.fixture
def world(tmp_path, monkeypatch):
    def write(d):
        for name, cols in (("offers", ["target", "kind", "start", "offer", "entry_date", "entry", "pre", "pay_date"]), ("outcomes", ["final", "lapsed", "paid"])):
            d[cols].to_csv(tmp_path / f"{name}.csv")
            monkeypatch.setitem(K.SHA, name, hashlib.sha256((tmp_path / f"{name}.csv").read_bytes()).hexdigest()[:16])
        (tmp_path / "rate.csv").write_text("TIME_PERIOD,OBS_VALUE\n2004-09-06,2.0\n")
        monkeypatch.setitem(K.SHA, "rate", hashlib.sha256((tmp_path / "rate.csv").read_bytes()).hexdigest()[:16])
        monkeypatch.setattr(K, "RATE", tmp_path / "rate.csv")
        monkeypatch.setattr(K, "HOME", tmp_path)
        return tmp_path
    return write


def test_unknown_outcomes(world):
    rng = np.random.default_rng(0)
    d = deals(kind="voluntary", paid=pd.NaT, final=10 + rng.choice([0.0, 0.4], 80))
    world(d)
    assert K.read()["result"]["verdict"] == "PASS"
    d.loc[:4, "final"] = np.nan                                         # five unknown, at worst five losses of 20%
    world(d)
    r = K.read()
    assert (r["unknown"], r["result"]["verdict"]) == (5, "NOT_SHOWN")
    d.loc[:9, "final"] = np.nan
    world(d)
    assert K.read()["verdict"] == "NO_CONCLUSION"


def test_payment_postponed_into_the_reserved_period_is_dropped(world):
    d = deals(paid=pd.NaT)
    d.loc[79, "paid"] = pd.Timestamp("2026-10-30")
    world(d)
    assert K.read()["result"]["n"] == 79


def test_outcomes_changed_after_the_commit_or_incomplete_stop_the_reading(world, monkeypatch):
    home = world(deals(paid=pd.NaT))
    text = (home / "outcomes.csv").read_text()
    (home / "outcomes.csv").write_text(text.replace("10.0", "12.0", 1))
    with pytest.raises(SystemExit, match="registered"):
        K.read()
    (home / "outcomes.csv").write_text("\n".join(text.splitlines()[:-1]))
    monkeypatch.setitem(K.SHA, "outcomes", hashlib.sha256((home / "outcomes.csv").read_bytes()).hexdigest()[:16])
    with pytest.raises(SystemExit, match="every buyable"):
        K.read()


def test_a_lapsed_offer_never_earns_and_mandatory_ones_need_no_earlier_price():
    assert K.returns(deals(1, pre=13.0, lapsed=1), RATE).iloc[0] < -K.COST_OUT - K.COST_IN
    assert len(K.buyable(deals(2, pre=np.nan))) == 2 and len(K.buyable(deals(2, pre=np.nan, kind="voluntary"))) == 0


def test_a_gain_that_needs_yesterdays_price_does_not_pass():
    when, x = deals()["start"], pd.Series(np.tile([-1.0, 4.0], 40))
    assert K.judge(x, when, x - 2.0)["verdict"] == "NOT_SHOWN"


def test_payments_in_the_reserved_period_and_changed_files_are_kept_out(tmp_path, monkeypatch):
    d = deals(2)
    d["pay_date"] = pd.to_datetime(["2026-10-21", "2026-10-23"])
    assert list(K.buyable(d).index) == [0]
    (tmp_path / "offers.csv").write_text("i,start\n1,2020-01-01\n")
    monkeypatch.setattr(K, "HOME", tmp_path)
    with pytest.raises(SystemExit, match="registered"):
        K.count()
