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
    return D, s + np.random.default_rng(1).normal(0, .6, len(D))


def test_a_drift_is_not_a_phase():
    g = np.random.default_rng(3)
    D, s = _score_is_the_move(g.standard_t(5, 30000) * .004 + .0005)
    y = np.sign(D[f"ser_{J.MOVE}"]) * D[f"fwd_ret_{J.AHEAD}"].clip(-4, 4)
    naive = y[s > .5].mean() - y[s < -.5].mean()
    x = J.separation(D, s, -.5, .5, "2019-01-01", "2023-01-01", 200)
    assert naive > .3 and abs(x["D"]) < naive / 4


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
