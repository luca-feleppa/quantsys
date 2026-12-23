# OPTCOST: locked constants, no reserved day, and a synthetic market where the true maker margin is known.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("optcost_judge", ROOT / "scripts" / "vol" / "optcost_judge.py")
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)
DAYS = 24


def test_preregistered_constants():
    assert J.SPLITS == {"val": ("2024-11-21", "2025-10-08"), "test": ("2025-10-21", "2026-10-21")}
    assert (J.PRIMARY, J.HORIZON, J.NEAR, J.TENORS["12-48h"]) == ("12-48h", "1h", 0.2, (12, 48))
    assert J.HORIZONS == {"5m": (300, 150), "1h": (3600, 900), "8h": (28800, 1800)}
    assert (J.FEE, J.FEE_CAP, J.ASSUMED_COST, J.MAX_COST, J.MIN_MARGIN) == (0.0003, 0.125, 0.070, 0.056, 0.02)
    assert (J.ALPHA, J.HAC_LAG, J.MIN_TRADES, J.MIN_DAYS, J.MIN_COVERAGE) == (0.05, 5, 50, {"val": 300, "test": 340}, 0.90)
    assert (J.CONTROL_T, J.MAX_BIAS) == (3.0, 0.005)


def test_no_reserved_day_is_ever_opened():
    assert max(f.stem[-8:] for f in J.files(*J.SPLITS["test"])) == "20261021"


# True mark at any instant: index with 45% vol, 8% basis, a moving vol level and a quadratic smile (not the judge's form).
class Market:
    def __init__(self, seed=0, start="2024-11-21"):
        g = np.random.default_rng(seed)
        n = (DAYS + 2) * 1440
        self.t0 = pd.Timestamp(start, tz="UTC")
        self.x = np.log(90000) + np.cumsum(g.normal(0, 0.45 / np.sqrt(525600), n))
        e, lev = g.normal(0, 0.0012, n), np.zeros(n)
        for i in range(1, n):
            lev[i] = lev[i - 1] * 0.999 + e[i]
        self.lev = 0.5 + np.clip(lev, -0.2, 0.2)

    def index(self, m):
        return np.exp(np.interp(m, np.arange(len(self.x)), self.x))

    def state(self, m, K, exp):
        T = (exp - m) / 525600
        F = self.index(m) * np.exp(0.08 * T)
        z = np.log(K / F) / np.sqrt(T)
        return F, T, np.interp(m, np.arange(len(self.lev)), self.lev) - 0.03 * z + 0.12 * z ** 2


# kind "margin": prices set so that every maker earns exactly `margin` after one hour. kind "informed": a fixed
# half-spread, but takers know part of the coming move. Returns the archive table and the true net margin per day.
def archive(kind, margin=0.0, half=0.03, knows=0.0, per_day=2000, seed=1, start="2024-11-21"):
    mk, g = Market(seed, start), np.random.default_rng(seed + 100)
    n = per_day * DAYS
    m = np.sort(g.uniform(0, DAYS * 1440 - 1, n))
    exp = (np.floor((m - 480 + 240) / 1440) + 1 + g.integers(0, 2, n)) * 1440 + 480    # 08:00, at least 4h away
    F, T, _ = mk.state(m, 1.0, exp)
    K = np.round(F * np.exp(g.normal(0, 0.15, n) * np.sqrt(T)) / 500) * 500
    F, T, sig = mk.state(m, K, exp)
    call = g.random(n) < 0.5
    mark = J.black(F, K, T, sig, call)
    F1, T1, s1 = mk.state(m + 60, K, exp)
    d2 = np.log(F / K) / (sig * np.sqrt(T)) - sig * np.sqrt(T) / 2
    q = K * np.where(call, J.ndtr(d2), -J.ndtr(-d2))
    move = J.black(F1, K, T1, s1, call) - mark - q * (1 / F - 1 / F1)
    if kind == "margin":
        s = np.where(g.random(n) < 0.5, 1.0, -1.0)
        gross = J.FEE + margin * mark
        p = mark + move + s * gross
    else:
        s = np.where(g.random(n) < knows, np.sign(move), np.where(g.random(n) < 0.5, 1.0, -1.0))
        p = mark * (1 + s * half)
    p = np.maximum(p, 1e-4)
    a = np.round(g.lognormal(0, 1, n) + 0.1, 1)
    iv = J.bisect(lambda v: J.black(F, K, T, v, call) - p, 0.01, 5, n)
    ts = (mk.t0 + pd.to_timedelta(m * 60000, unit="ms")).astype("datetime64[ms, UTC]")
    name = [f"BTC-{e.day}{e:%b%y}-{k:.0f}-{'C' if c else 'P'}".upper()
            for e, k, c in zip(mk.t0 + pd.to_timedelta(exp, unit="min"), K, call)]
    d = pd.DataFrame({"timestamp": ts, "instrument_name": name, "iv": np.round(np.nan_to_num(iv) * 100, 2), "mark_price": mark, "price": p,
                      "index_price": mk.index(m), "direction": np.where(s > 0, "buy", "sell"), "amount": a, "block_trade_id": None})
    h = T * 8760
    use = (h >= 12) & (h < 48) & (np.abs(np.log(K / F) / np.sqrt(T)) <= J.NEAR)
    x = pd.DataFrame({"day": (m // 1440)[use], "x": ((s * (p - mark) - s * move - np.minimum(J.FEE, 0.125 * p)) * a)[use], "u": (mark * a)[use]})
    e = x.groupby("day").sum()
    return d, float((e["x"] / e["u"]).mean())


def tape(d):
    return J.Tape(pd.concat([J.prepare_day(x.reset_index(drop=True)) for _, x in d.groupby(d["timestamp"].dt.floor("D"))], ignore_index=True))


@pytest.fixture
def short_sample(monkeypatch):
    monkeypatch.setattr(J, "MIN_DAYS", {"val": 20, "test": 20})


@pytest.mark.parametrize("margin,outcome", [(0.04, "ADVANCE"), (0.0, None), (-0.01, "CLOSED")])
def test_recovers_a_known_margin(margin, outcome, short_sample):
    d, truth = archive("margin", margin)
    r = J.judge(tape(d), "val")
    assert truth == pytest.approx(margin, abs=2e-3)
    assert r["H1_maker_net"]["mean"] == pytest.approx(truth, abs=2e-3)
    assert r["outcome"]["H1"] == outcome if outcome else r["outcome"]["H1"] in ("CLOSED", "NOT_MATERIAL")
    assert r["control_rebuild"]["days"] >= 20                           # the controls hold whatever the margin


def test_informed_takers_make_a_wide_spread_unprofitable(short_sample):
    d, truth = archive("informed", half=0.04, knows=0.9)
    r = J.judge(tape(d), "val")
    assert truth < -0.002 and r["H1_maker_net"]["mean"] == pytest.approx(truth, abs=2e-3)
    assert r["H2_taker_half_spread"]["mean"] == pytest.approx(0.04, abs=1e-3)
    assert r["outcome"] == {"H1": "CLOSED", "H2": "ADVANCE"}


@pytest.fixture(scope="module")
def zero():
    return archive("margin", 0.0)[0]


# The later mark must exist also for an option seen once, and must not use the price of the trade itself.
def test_options_that_never_trade_again_are_kept(zero):
    t = tape(zero)
    i = J.cell(t.d, J.PRIMARY, True, *J.SPLITS["val"])
    ok = J.markout(t, i, "1h")["ok"].values
    again = t.next_same(i, "1h")[1]
    assert (~again).sum() > 100 and ok[~again].mean() > 0.9
    worse = zero.assign(price=zero["price"] * 1.1)
    assert np.allclose(t.later(i, "1h")["T"], tape(worse).later(i, "1h")["T"])


def test_block_trades_are_not_judged_but_their_marks_are_used(zero):
    t = tape(zero.assign(block_trade_id=np.where(np.arange(len(zero)) % 2, "B", None)))
    i = J.cell(t.d, J.PRIMARY, True, *J.SPLITS["val"])
    assert not t.d["block"].values[i].any() and len(t.smile.key) > 1.9 * (~t.d["block"]).sum()


def test_flipped_sides_stop_the_judge(zero, short_sample):
    d = archive("informed", half=0.04)[0]
    d["direction"] = np.where(d["direction"] == "buy", "sell", "buy")
    with pytest.raises(J.NoConclusion, match="inverted"):
        J.judge(tape(d), "val")


# The control must not know whether makers earn: same planted effect on a common margin of +10% and of -10%.
def test_planted_control_ignores_the_true_margin():
    noise = pd.Series(np.random.default_rng(0).normal(0, 0.02, 322))
    a, b = J.planted(noise + 0.1), J.planted(noise - 0.1)
    assert a["t"] == pytest.approx(b["t"]) and a["t"] > J.CONTROL_T
    assert J.planted(noise * 10)["t"] < J.CONTROL_T


def test_marks_that_lean_with_the_taker_stop_the_judge(monkeypatch):
    t = tape(archive("informed", half=0.04)[0])
    true = t.leave_out
    side = t.d["s"].values
    monkeypatch.setattr(t, "leave_out", lambda j, h: true(j, h) * 1.05)
    i = J.cell(t.d, J.PRIMARY, True, *J.SPLITS["val"])
    keep = i[side[i] > 0]                                               # only buyers: a level error becomes a signed one
    assert abs(J.rebuild_error(t, keep, "1h")["mean"]) > J.MAX_BIAS


def test_holm_and_test_stage(monkeypatch, tmp_path, short_sample):
    t = tape(archive("margin", 0.04, start=J.SPLITS["test"][0])[0])
    r = J.judge(t, "test", {"outcome": {"H1": "ADVANCE", "H2": "STOP"}})
    assert r["outcome"] == {"H1": "PASS", "H2": "NOT_TESTED"} and r["p"]["H2"] == 1.0
    assert J.holm({"H1": 0.03, "H2": 0.04}) == {"H1": False, "H2": False}
    monkeypatch.setattr(J, "OUT", tmp_path)
    J.report("val").write_text(json.dumps({"outcome": {"H1": "CLOSED", "H2": "STOP"}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="not authorized"):
        J.run("test")
    with pytest.raises(SystemExit, match="run once"):
        J.run("val")


def test_the_fee_is_capped_for_cheap_options(zero):
    t = tape(zero)
    r = J.markout(t, np.arange(len(t.d)), "1h")
    assert np.allclose(r["fee"], np.minimum(0.0003, 0.125 * t.d["p"]))
