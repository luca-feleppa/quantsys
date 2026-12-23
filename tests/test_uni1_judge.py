# UNI1: locked constants, no coin already seen, fixed-order outcome, crash days inside the statistic.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("uni1_judge", ROOT / "scripts" / "vol" / "uni1_judge.py")
U = importlib.util.module_from_spec(_s)
_s.loader.exec_module(U)


def test_preregistered_constants():
    assert U.NEW == ("DOTUSDT", "BCHUSDT", "FILUSDT", "SANDUSDT", "NEARUSDT", "AXSUSDT", "ATOMUSDT", "MANAUSDT", "TRXUSDT", "CRVUSDT")
    assert not set(U.NEW) & {U.P.BTC, *U.P.COINS}
    assert U.SPAN == ("2025-01-26", "2026-10-20 12:00")
    assert U.PAIRS == {"H1": ("pool", "wls"), "H2": ("pool", "own")}
    assert (U.MATERIAL, U.ALPHA, U.MAX_GAP_H, U.MAX_FLOOR, U.MIN_COINS) == ({"H1": 0.97, "H2": 0.98}, 0.05, 48, 0.001, 9)


# Log errors of the three forecasts; the other columns are only there for the controls.
def frames(wls, own, pool, crash_pool=None):
    t = pd.date_range(*U.SPAN, freq="h", inclusive="left")
    g, out = np.random.default_rng(0), {}
    crash = (t >= U.P.CRASH[0]) & (t < U.P.CRASH[1])
    for s in U.NEW:
        y, e = g.normal(size=len(t)), g.normal(size=len(t))
        p = np.where(crash, crash_pool or pool, pool)
        f = {"y": y, "wls": y + wls * e, "wls_lag": y + wls * e, "naive": y + 2 * e}
        f |= {f"own_{i}": y + own * e for i in range(5)} | {f"pool_{i}": y + p * e for i in range(5)}
        out[s] = pd.DataFrame(f, index=t)
    return out


FLOOR = dict.fromkeys(U.NEW, 0.0)


def test_both_pass_when_the_common_model_is_better():
    r = U.judge(frames(0.7, 0.6, 0.5), FLOOR)
    assert (r["H1"]["outcome"], r["H2"]["outcome"]) == ("PASS", "PASS")


def test_the_second_hypothesis_is_not_tested_if_the_first_fails():
    r = U.judge(frames(0.5, 0.7, 0.6), FLOOR)
    assert (r["verdict"], r["H2"]["outcome"]) == ("NOT_SHOWN", "NOT_TESTED")


def test_crash_days_are_inside_the_statistic():
    good, bad = (U.judge(frames(0.7, 0.6, 0.65, c), FLOOR) for c in (None, 2.5))
    assert bad["n"] == good["n"] == len(pd.date_range(*U.SPAN, freq="h", inclusive="left"))
    assert bad["H1"]["ratio"] > good["H1"]["ratio"] + 0.05 and bad["off_gate"]["crash"]["n"] == 314


def test_a_collapsed_baseline_gives_no_conclusion():
    with pytest.raises(U.F3.NoConclusion):
        U.judge(frames(0.7, 0.6, 0.5), FLOOR | {"DOTUSDT": 0.01})


# ATOM lacks one candle on 10 October 2025: intersecting the coins would have removed the crash for all.
def test_a_hole_in_one_coin_keeps_the_hour_and_two_holes_stop():
    fr = frames(0.7, 0.6, 0.65, 2.5)
    whole = U.judge(fr, FLOOR)
    hole = fr["ATOMUSDT"].index[(fr["ATOMUSDT"].index >= "2025-10-09 15:00") & (fr["ATOMUSDT"].index < "2025-10-15 22:00")]
    fr["ATOMUSDT"] = fr["ATOMUSDT"].drop(hole)
    r = U.judge(fr, FLOOR)
    assert r["n"] == whole["n"] and r["hours_with_all_coins"] == whole["n"] - len(hole)
    assert r["off_gate"]["crash"]["n"] == 314 and r["H1"]["ratio"] == pytest.approx(whole["H1"]["ratio"], rel=0.02)
    fr["TRXUSDT"] = fr["TRXUSDT"].drop(hole[:1])
    with pytest.raises(U.F3.NoConclusion):
        U.judge(fr, FLOOR)
