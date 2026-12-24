# WF22 amendment 1: the floor is the one of the refit, and the amendment only withdraws a PASS.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_s = importlib.util.spec_from_file_location("wf22_floor", Path(__file__).resolve().parents[1] / "scripts" / "vol" / "wf22_floor.py")
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
W = L.W


def test_floor_is_the_one_of_the_refit():
    g, t = np.random.default_rng(0), pd.date_range("2021-01-01", periods=2400, freq="h")
    har = pd.DataFrame(g.normal(-9, 1, (len(t), 3)), t, W.F3.HAR_C_COLS).assign(y=g.normal(-9, 2, len(t)))
    har.iloc[-300:, :3] = -40.0                                         # regressors far below the past: some refits end on the floor
    e = t[1500:]
    f = pd.DataFrame({"wls": W.refit(har, e, W.F3.HAR_C_COLS)})
    low = pd.DataFrame({"wls": W.P.har_floor(har, e)})
    bad = L.on_floor(f, low)
    assert (f["wls"] >= low["wls"] - 1e-9).all() and not bad["wls"].all()
    with pytest.raises(SystemExit):
        L.on_floor(f, low + 1.0)


@pytest.mark.parametrize("hours, expected", [(0, "PASS"), (20, "NOT_SHOWN"), (60, "NO_CONCLUSION")])
def test_a_pass_made_by_floor_hours_is_withdrawn(hours, expected):
    g, t = np.random.default_rng(1), pd.date_range(*W.SPAN, freq="h", inclusive="left")
    y = g.normal(-8, 1, len(t))
    skill = 0.3 if hours == 0 else 0.5
    f = pd.DataFrame({"y": y, "wls_iv": y + 0.5 * g.normal(size=len(t))} | {f"g2iv_{i}": y + skill * g.normal(size=len(t)) for i in range(5)}, index=t)
    if hours:                                                           # five seeds sharing one error: same skill as the opponent
        e = 0.5 * g.normal(size=len(t))
        f[[f"g2iv_{i}" for i in range(5)]] = np.tile((y + e)[:, None], 5)
    at = np.arange(hours) * 400
    f.iloc[at, f.columns.get_loc("wls_iv")] = y[at] - 8.0
    bad = pd.DataFrame({"wls_iv": np.isin(np.arange(len(t)), at)}, index=t)
    r = W.compare(f, "g2iv", "wls_iv", t)
    assert r["ratio"] <= 0.95
    fam = {"A3": {"pair": "g2iv/wls_iv", "p_one_sided": 1e-6, "ratio": r["ratio"], "outcome": "PASS"}}
    out = L.amend(f, fam, bad)["A3"]
    assert (out["outcome"], out["floor_hours"]) == (expected, hours)


def test_never_turns_a_miss_into_a_pass():
    t = pd.date_range(*W.SPAN, freq="h", inclusive="left")
    f = pd.DataFrame({"y": 0.0, "wls": 0.1, "wls5": 0.0}, index=t)
    fam = {"A2": {"pair": "wls5/wls", "p_one_sided": 1e-9, "ratio": 0.5, "outcome": "NOT_SHOWN"}}
    assert L.amend(f, fam, pd.DataFrame({"wls": False}, index=t))["A2"]["outcome"] == "NOT_SHOWN"
