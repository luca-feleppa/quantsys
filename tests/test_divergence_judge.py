# D1 judge: frozen constants, Holm step-down, consequence map, and the ability of
# the test to both fire and stay silent on synthetic data.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_p = Path(__file__).resolve().parents[1] / "scripts" / "vol" / "divergence_judge.py"
_s = importlib.util.spec_from_file_location("divergence_judge", _p)
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)


def test_frozen_constants():
    assert (J.H, J.ALPHA, J.CONTROL_T_MIN, J.MIN_COVERAGE, J.PARITY_TOL) == (30, 0.05, 3.0, 0.95, 0.05)
    assert str(J.LAST_CANDLE) == "2026-10-21 18:00:00+00:00"
    assert J.FAMILY == [("B", "atm"), ("B", "dvol"), ("A", "dvol")]


def test_holm_stops_at_first_failure():
    # 0.03 fails the second step (0.025), so 0.04 must fail although 0.04 <= 0.05.
    assert J.holm({"a": 0.001, "b": 0.03, "c": 0.04}) == {"a": True, "b": False, "c": False}
    assert J.holm({"a": 0.01, "b": 0.02, "c": 0.04}) == {"a": True, "b": True, "c": True}


@pytest.mark.parametrize("args,out", [
    ((False, True, True), "PIPELINE"), ((None, True, True), "NO_CONCLUSION"),
    ((True, True, False), "MODEL"), ((True, False, True), "COMPARATOR"),
    ((True, False, False), "REGIME"), ((True, None, True), "NO_CONCLUSION"),
    ((True, False, None), "NO_CONCLUSION")])
def test_consequence_map(args, out):
    assert J.consequence(*args) == out


def _frame(b_nn, n=2400, drop=0, shift=0.0):
    r = np.random.default_rng(0)
    iv, nn = r.normal(size=n), r.normal(size=n)
    df = pd.DataFrame({"y": iv + b_nn * nn + r.normal(size=n), "atm": iv, "dvol": iv,
                       "A": nn, "B": nn, "C": nn + shift},
                      index=pd.date_range("2026-06-17", periods=n, freq="1h", tz="UTC"))
    df.iloc[:drop, df.columns.get_loc("B")] = np.nan
    return df


def test_judge_fires_and_stays_silent():
    assert J.judge(_frame(0.5))["conclusion"] == "MODEL"
    assert J.judge(_frame(-0.5))["conclusion"] == "REGIME"
    assert J.judge(_frame(0.5, shift=0.2))["conclusion"] == "PIPELINE"


def test_low_coverage_is_unreadable_not_fail():
    r = J.judge(_frame(0.5, drop=240))
    assert r["holm_pass"]["B|atm"] is None and r["p_one_sided"]["B|atm"] == 1.0
    assert r["conclusion"] == "NO_CONCLUSION"
