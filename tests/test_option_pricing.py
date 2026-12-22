# Bounded inverse-option pricer: Black limit, bound under extreme residuals, martingale, causality.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from quantsys.trading.option_pricing import call_plus_put, gjr_sigma, put_table

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("svhb", ROOT / "scripts/vol/short_vol_hist_backtest.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)


def test_matches_black_when_volatility_is_constant_and_residuals_are_normal():
    z = norm.ppf((np.arange(20000) + 0.5) / 20000)
    s, k = 0.006, np.array([0.94, 1.0, 1.06])
    got = put_table(z, [len(z)], [s], [[s * s, 0.0, 0.0, 0.0]], 30, 200_000, 1, k)[0]
    v = s * np.sqrt(30)
    d1 = (-np.log(k) + v * v / 2) / v
    want = k * norm.cdf(v - d1) - norm.cdf(-d1)
    assert np.allclose(got, want, atol=2e-4)


def test_premium_is_bounded_and_the_path_is_a_martingale_with_extreme_residuals():
    z = np.random.default_rng(0).standard_t(2.2, 5000)
    z = np.concatenate([z, [-60.0, 45.0]])
    par = [[1e-6, 0.15, 0.10, 0.80]]
    p = put_table(z, [len(z)], [0.05], par, 30, 100_000, 3, [0.9, 1.0, 1.1])[0]
    assert (p > 0).all() and (p <= [0.9, 1.0, 1.1]).all() and (np.diff(p) > 0).all()
    assert 0 < call_plus_put(p[1], p[1], 1.0) <= 2
    # mild volatility: E[S] = S0 even with skewed residuals, so a put struck far above is worth K - 1
    z = np.random.default_rng(1).exponential(size=5000) - 0.7
    far = put_table(z, [len(z)], [0.005], [[2.5e-5, 0, 0, 0]], 30, 200_000, 5, [20.0])[0, 0]
    assert abs(far - 19.0) < 3e-4


def test_sigma_recursion_equals_the_plain_loop():
    r = np.random.default_rng(2).normal(0, 0.01, 500)
    v = [1e-4]
    for x in r[:-1]:
        v.append(2e-6 + (0.05 + 0.06 * (x < 0)) * x ** 2 + 0.85 * v[-1])
    assert np.allclose(gjr_sigma(r, 2e-6, 0.05, 0.06, 0.85, 1e-4), np.sqrt(v), rtol=1e-12)


def _pre(n=3000, seed=0):
    g = np.random.default_rng(seed)
    r = g.normal(0, 0.005, n)
    times = pd.Series(pd.date_range("2023-01-01", periods=n, freq="h", tz="UTC"))
    q = {"omega": 1e-6, "alpha": 0.05, "gamma": 0.05, "beta": 0.88}
    sig = np.full(n, 0.005)
    return {"times": times, "close": 100 * np.exp(np.cumsum(r)), "sig": sig, "z": r / sig, "params_at": [q] * n,
            "exp_idx": np.where(times.dt.hour == B.EXPIRY_HOUR - 1)[0], "min_train": 1000}


def test_premium_uses_nothing_after_entry_and_delivery_is_the_eight_o_clock_price():
    a, b = _pre(), _pre()
    cut = 2000
    b["close"][cut + 1:] *= 1.3
    b["z"][cut + 1:] = 9.0
    ta, tb = (B.price_trades(p, 0.06, "strangle", 2000, 1) for p in (a, b))
    known = pd.to_datetime(ta["t_entry"]) <= a["times"][cut] + pd.Timedelta(hours=1)
    assert known.any() and (~known).any()
    assert np.array_equal(ta["fair_value"][known], tb["fair_value"][known])
    assert set(pd.to_datetime(ta["t_entry"]).dt.hour) == {2}
    assert np.isclose(ta["S_del"].iloc[0], a["close"][B.eligible(a)[0][0] + 30])
