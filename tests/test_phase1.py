# PHASE1: the measures are causal, a drift is not a phase, a planted phase is seen, the engine charges what it should.
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts" / "research"))
import phase1_engine as E  # noqa: E402
import phase1_judge as J  # noqa: E402
import phase1_lib as L  # noqa: E402
import phase1_verdict as V  # noqa: E402


def bars(r, seed=0):
    g, c = np.random.default_rng(seed), 100 * np.exp(np.cumsum(r))
    o = np.r_[100, c[:-1]]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.001, "low": np.minimum(o, c) * .999, "close": c,
                         "volume": g.gamma(2, 1, len(r)), "imb": g.normal(0, .1, len(r))},
                        index=pd.date_range("2019", periods=len(r), freq="h", tz="UTC"))


def test_measures_ignore_the_future():
    d = bars(np.random.default_rng(0).standard_t(4, 5000) * .004)
    e = d.copy()
    e.iloc[3000:] *= 1.7
    a, b = L.features(d)[:3000], L.features(e)[:3000]
    assert float((a - b).abs().max().max()) < 1e-6
    assert not set(L.features(d)) & set(L.targets(d))


def _score_is_the_move(r):
    # The laziest wrong phase: call "trend" every rise.
    d = bars(r)
    D = pd.concat([L.features(d), L.targets(d, (J.AHEAD,))], axis=1)[600:-J.AHEAD]
    s = np.sign(D[f"ser_{J.MOVE}"].values)
    return D, s + np.random.default_rng(1).normal(0, 1.2, len(D))


def test_a_drift_is_not_a_phase():
    g = np.random.default_rng(3)
    D, s = _score_is_the_move(g.standard_t(5, 30000) * .004 + .0005)
    y = np.sign(D[f"ser_{J.MOVE}"]) * D[f"fwd_ret_{J.AHEAD}"].clip(-4, 4)
    naive = y[s > .5].mean() - y[s < -.5].mean()
    x = J.separation(D, s, -.5, .5, "2019-01-01", "2023-01-01", 200)
    assert naive > .15 and abs(x["D"]) < naive / 4


def test_a_planted_phase_is_seen():
    g = np.random.default_rng(4)
    n, state = 30000, np.repeat(np.random.default_rng(5).choice([-.25, .25], 300), 100)
    e, r = g.normal(0, .004, n), np.zeros(n)
    for t in range(1, n):
        r[t] = state[t] * r[t - 1] + e[t]
    d = bars(r)
    D = pd.concat([L.features(d), L.targets(d, (1,))], axis=1)[600:-1].rename(columns={"fwd_ret_1": f"fwd_ret_{J.AHEAD}"})
    D[f"ser_{J.MOVE}"] = np.log(d["close"]).diff().reindex(D.index)
    assert J.separation(D, state[600:-1], -.1, .1, "2019-01-01", "2023-01-01", 200)["t"] > 5


def test_engine_charges_both_ways_and_waits_one_bar():
    n = 60
    sig, ret = np.zeros(n), np.zeros(n)
    sig[10:13], ret[10:12] = 1., .01                                    # two bars held, closed when the signal dies
    z = np.zeros(n, np.int64)
    out, turn = E.run(sig[None], np.ones((1, 1, n), np.bool_), np.full(n, .01), ret, z, np.array([0, n]), np.array([[0, 0, 0, 1, 50, 0]]),
                      np.array([[.5, .5, 99.]]), .001, 0., .01, 1)
    assert turn[0] == pytest.approx(2.) and out[0, 0] == pytest.approx(.02 - .002)


def test_short_days_and_reserved_sample():
    t = pd.Series(pd.to_datetime(["2021-11-26 17:59", "2021-11-26 18:00", "2021-11-24 20:00", "2024-07-03 17:00", "2026-07-03 17:00"], utc=True))
    assert L.after_early_close(t).tolist() == [False, True, False, True, False]
    with pytest.raises(ValueError):
        L.load("crypto", "BTCUSDT", "2026-10-23")


def test_an_empty_cell_gives_no_measure():
    # A rising market where no fall is ever called "trend": the old zero made this look like a phase.
    g = np.random.default_rng(6)
    D, _ = _score_is_the_move(g.standard_t(5, 20000) * .004 + .0005)
    s = np.where(D[f"ser_{J.MOVE}"] > 0, g.choice([-1., 1.], len(D)), -1.)
    x = J.separation(D, s, -.5, .5, "2019-01-01", "2023-01-01", 200)
    assert np.isnan(x["D"]) and not J.passed({"family": "phase", "D": x["D"]})


def test_being_long_is_not_the_merit_of_a_phase():
    g = np.random.default_rng(7)
    long = g.normal(.0015, .01, 1000)
    twin = .2 * long + g.normal(0, .002, 1000)
    lazy = .9 * long + g.normal(0, .002, 1000)
    assert lazy.mean() / lazy.std() * 1000 ** .5 > 2 and abs(J.alpha(lazy, np.c_[twin, long])[1]) < 1.645
    assert J.alpha(lazy + .0005, np.c_[twin, long])[1] > 4


def test_entry_rule_and_filter():
    d = {"separation": {"D": .1, "t": 1.7}, "compression": {"D": .1, "t": 1.6},
         "chosen_on_half_1_read_on_1_and_2": {"trend_phase": [2., .1], "range_phase": [2., -1.]}}
    assert J.entry(d) == {"model": True, "compression": False, "strategies": True}
    d["separation"]["t"], d["compression"]["t"] = 1.6, 1.7
    assert J.entry(d) == {"model": False, "compression": True, "strategies": False}
    for c in ({"family": "strategy", "sharpe": 1., "t_alpha": -.1}, {"family": "phase", "D": .01}, {"family": "phase", "D": -.01}):
        assert J.passed(c) == V.ok(c)


def test_holm_counts_every_frozen_hypothesis():
    assert V.holm([.01, .04, .03], 3) == pytest.approx([.03, .06, .06])
    assert V.holm([.02], 3) == pytest.approx([.06])


def test_a_twin_that_loses_its_fees_gives_no_alpha():
    # No skill, both lose by trading: only the comparison with free trading stays quiet.
    g, t = np.random.default_rng(8), pd.date_range("2022", periods=365, tz="UTC")
    gross = pd.DataFrame(g.normal(0, .01, (365, 2)), index=t, columns=["long", "trend"])
    gross["trend_phase"] = .8 * gross["trend"] + g.normal(0, .002, 365)
    net = gross - pd.DataFrame({"long": 0., "trend": .004, "trend_phase": .0005}, index=t)
    x = J.score_card(net, gross, "2022-01-01", "2023-01-01", 365, 1e-3)["trend_phase"]
    assert x["t_alpha"] < 0 < J.alpha(net["trend_phase"].values, net[["trend", "long"]].values)[1]


def test_no_reading_before_every_group_is_developed(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "OUT", tmp_path)
    for g in V.GROUPS[:-1]:
        V.file(g, "dev").write_text('{"enters": {"model": true}}', encoding="utf-8")
    with pytest.raises(SystemExit, match="development still to compute"):
        V.admitted()
