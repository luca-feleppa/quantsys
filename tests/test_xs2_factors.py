# STRAT2 known answers: planted factors are recovered with the right sign, nothing after
# the decision moves a weight, a delisted coin keeps its last loss, constants are fixed.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_p = Path(__file__).resolve().parents[1] / "scripts" / "research" / "xs2_factors.py"
_s = importlib.util.spec_from_file_location("xs2_factors", _p)
X = importlib.util.module_from_spec(_s)
_s.loader.exec_module(X)


def _world(n=420, k=50, seed=0, drift=None, fund=None):
    g = np.random.default_rng(seed)
    ix = pd.date_range("2023-01-01", periods=n, freq="D", tz="UTC")
    cols = [f"C{i:02d}" for i in range(k)]
    r = g.normal(0, .03, (n, k)) + (0 if drift is None else drift)
    c = pd.DataFrame(100 * np.exp(np.cumsum(r, 0)), ix, cols)
    q = pd.DataFrame(np.tile(np.arange(k, 0, -1) * 1e6, (n, 1)), ix, cols)
    f = pd.DataFrame(0.0 if fund is None else np.tile(fund, (n, 1)), ix, cols)
    return c, q, f


def test_preregistered_constants():
    assert (X.N_UNIV, X.MIN_HISTORY, X.VOL_D, X.MOM_D, X.FUND_D, X.QUINT) == (40, 90, 30, 28, 7, 0.2)
    assert (X.COST, X.HAC, X.ALPHA, X.LATE_T, len(X.RULES)) == (0.001, 10, 0.05, 1.0, 5)
    assert X.FULL == ("2021-01-01", "2026-10-21") and X.LATE == ("2025-01-01", "2026-10-21")


def test_weights_have_unit_gross_neutral_legs_and_ignore_the_future():
    c, q, f = _world(fund=np.linspace(-1e-3, 1e-3, 50))
    w, m = X.weights(c, q, f)
    assert m.sum(axis=1).max() == X.N_UNIV
    d = c.index[300]
    for k, v in w.items():
        assert v.loc[d].abs().sum() == pytest.approx(1.0)
        if k != "X3_trend":
            assert v.loc[d].sum() == pytest.approx(0, abs=1e-9)
    assert w["X1_carry"].loc[d, "C01"] > 0 > w["X1_carry"].loc[d, "C39"]     # long low funding
    # the Sunday close decides for Monday: shocking Monday on leaves weights up to Monday alone
    mon = next(t for t in c.index[300:] if t.dayofweek == 0)
    c2 = c.copy()
    c2.loc[mon:] *= np.random.default_rng(9).uniform(.5, 2, c2.shape[1])
    w2, _ = X.weights(c2, q, f)
    for k in w:
        pd.testing.assert_frame_equal(w[k].loc[:mon], w2[k].loc[:mon])
    sun = mon - pd.Timedelta(days=1)
    c3 = c.copy()
    c3.loc[sun:] *= np.random.default_rng(9).uniform(.5, 2, c3.shape[1])
    w3, _ = X.weights(c3, q, f)
    pd.testing.assert_frame_equal(w["X2_momentum"].loc[:sun], w3["X2_momentum"].loc[:sun])
    assert not np.allclose(w["X2_momentum"].loc[mon], w3["X2_momentum"].loc[mon])


def test_planted_momentum_and_funding_are_earned_with_the_right_sign():
    c, q, f = _world(drift=np.random.default_rng(3).permutation(np.linspace(-.01, .01, 50)))
    x = X.returns(c, q, f)["2023-06-01":]
    assert x["X2_momentum"].mean() > .002 and x["X3_trend"].mean() > .002
    c, q, f = _world(fund=np.linspace(-5e-3, 5e-3, 50))
    a, b = X.returns(c, q, f)["2023-06-01":], X.returns(c, q, f * 0)["2023-06-01":]
    assert a["X1_carry"].mean() > .001 and b["X1_carry"].abs().max() == 0


def test_delisted_coin_keeps_its_last_loss_then_leaves():
    c, q, f = _world()
    w, _ = X.weights(c, q, f)
    day = next(t for t in c.index[300:] if t.dayofweek == 3)
    coin = w["X3_trend"].loc[day].abs().idxmax()
    c.loc[day, coin] = c.loc[day - pd.Timedelta(days=1), coin] * .1
    c.loc[day + pd.Timedelta(days=1):, coin] = np.nan
    w, _ = X.weights(c, q, f)
    assert w["X3_trend"].loc[day, coin] != 0 and (w["X3_trend"].loc[day + pd.Timedelta(days=1):, coin] == 0).all()


def test_turnover_counts_the_drift_undone_by_fixed_weights():
    v = pd.DataFrame({"a": [.5, .5, .5], "b": [-.5, -.5, -.5]})
    r = pd.DataFrame({"a": [.1, 0., 0.], "b": [0., 0., 0.]})
    t = X.turnover(v, r)
    assert t.iloc[0] == pytest.approx(1.0) and t.iloc[2] == pytest.approx(0)
    assert t.iloc[1] == pytest.approx(abs(.5 - .55 / 1.05) + abs(-.5 + .5 / 1.05))
