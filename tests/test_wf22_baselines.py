# WF22 baselines: nothing depends on later bars, the regime filter never sees an open target, known processes are recovered.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("wf22_baselines", ROOT / "scripts" / "vol" / "wf22_baselines.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)
HOUR = pd.Timedelta(hours=1)


# 5-minute bars with persistent variance and a halt of five hours; hourly candles are their closes.
def market(days=200, seed=0):
    t = pd.date_range("2021-01-01", periods=days * 288, freq="5min")
    g = np.random.default_rng(seed)
    lv = np.zeros(days * 24)
    for i in range(1, len(lv)):
        lv[i] = 0.98 * lv[i - 1] + 0.15 * g.normal()
    c = 1e4 * np.exp(np.cumsum(1e-3 * np.exp(np.repeat(lv, 12) / 2) * g.normal(size=len(t))))
    b = pd.DataFrame({"close": c, "high": c * 1.0005, "low": c * 0.9995, "volume": 1.0}, index=t)
    return b.drop(b.index[288 * 120 + 12:288 * 120 + 72])


def frame(bars, cut=None):
    if cut is not None:
        bars = bars[bars.index + B.M5.STEP <= cut]
    c = bars["close"].groupby(bars.index.floor("h")).last()
    return B.frame(pd.DataFrame({"open_time": c.index.tz_localize("UTC"), "close": c.values}), B.M5.hourly(bars))


@pytest.fixture(scope="module")
def full():
    bars = market()
    f = frame(bars)
    return bars, f, B.forecasts(f, f.index[f.index >= "2021-05-20"])


# Every column, cut in the middle of a day, at a refit and next to it: forecasts up to the cut do not move.
@pytest.mark.parametrize("cut", ["2021-07-01 00:00", "2021-07-01 01:00", "2021-06-17 13:00"])
def test_forecasts_do_not_depend_on_later_bars(full, cut):
    bars, _, fc = full
    cut = pd.Timestamp(cut)
    f = frame(bars, cut)
    assert f.index[-1] == cut - HOUR and f["y"].iloc[-B.H:].isna().all() and np.isfinite(f["y"].iloc[-B.H - 1])
    idx = f.index[-40:]
    g = B.forecasts(f, idx)
    assert set(B.COLS) < set(g) and np.isfinite(g.values).all()
    for c in g:
        np.testing.assert_allclose(g[c], fc.loc[idx, c], rtol=0, atol=1e-9, err_msg=c)


# Known targets only: the 30th bar has closed, also across the halt, where 31 hours are not enough.
def test_windows_hold_closed_targets_only(full):
    _, f, _ = full
    row = np.arange(len(f))
    for at in pd.date_range("2021-04-29", "2021-05-06", freq="D"):
        w = B.window(f, at, 60)
        last_bar = f.index[row[w][-1] + B.H]
        assert last_bar + HOUR <= at < f.index[row[w][-1] + B.H + 1] + HOUR


def test_frame_matches_the_frames_of_the_judge(full):
    bars, f, _ = full
    c = bars["close"].groupby(bars.index.floor("h")).last()
    raw = pd.DataFrame({"open_time": c.index.tz_localize("UTC"), "close": c.values})
    har, har5 = B.F3.build_har_cj_frame(raw, B.H, 24), B.M5.har5_frame(raw, B.M5.hourly(bars))
    g = f.iloc[:len(har)]
    assert (g.index == har.index).all() and len(f) == len(har) + B.H
    np.testing.assert_allclose(g[["y", *B.F3.HAR_C_COLS]], har[["y", *B.F3.HAR_C_COLS]], atol=1e-12)
    np.testing.assert_allclose(np.log(g[B.X5]), har5[B.F3.HAR_C_COLS], atol=1e-9)
    np.testing.assert_allclose(f[B.TOD].sum(axis=1), f["c5_h"], rtol=1e-9)


def test_own_wls_is_the_published_refit(full):
    _, f, fc = full
    lab = f.dropna(subset=["y"])
    idx = fc.index[(fc.index >= "2021-06-01") & (fc.index <= lab.index[-1])]
    np.testing.assert_allclose(fc.loc[idx, "wls"], B.F3.refit_har(lab, idx)["wls"], atol=1e-10)


# ---- the regime filter ------------------------------------------------------------------------------

Q = np.array([-0.5, 0.6, 1.0, 0.3, np.log(0.4), np.log(0.8), 2.0, 1.5])


def chain(n, seed, two=True):
    g = np.random.default_rng(seed)
    x = np.column_stack([np.ones(n), g.normal(size=n)])
    stay = 1 / (1 + np.exp(-Q[6:]))
    s = np.zeros(n, int)
    for i in range(B.H, n):
        s[i] = s[i - B.H] if g.random() < stay[s[i - B.H]] else 1 - s[i - B.H]
    if not two:
        s[:] = 0
    m = np.where(s == 0, x @ Q[:2], x @ Q[2:4])
    return x, m + np.exp(Q[4 + s]) * g.normal(size=n)


# Row i may use the target of row i-30, whose last bar is i, and must ignore those of rows i-29..i and later.
def test_filter_ignores_every_open_target():
    x, y = chain(3000, 0)
    prior = B.hamilton(y, x, Q, B.H)[1]
    for i in (1500, 1777, 2999):
        z = y.copy()
        z[i - B.H + 1:] = 50.0                                          # all targets with a bar after i
        assert np.array_equal(B.hamilton(z, x, Q, B.H)[1][:i + 1], prior[:i + 1])
        z = y.copy()
        z[i - B.H] += 1.0
        assert B.hamilton(z, x, Q, B.H)[1][i] != prior[i]               # the last closed target does count


# One regime only: the forecast weight finds nothing to gain over OLS. A filter that has seen the target of the
# same row "improves" on it: that gain is the leak.
def test_no_spurious_gain_without_regimes():
    x, y = chain(20000, 1, two=False)
    q = B.ms_fit(y[:10000], x[:10000])
    _, prior, post = B.hamilton(y, x, q, B.H)
    mse = lambda p: np.mean((y - p * (x @ q[:2]) - (1 - p) * (x @ q[2:4]))[10000:] ** 2)     # noqa: E731
    ols = np.mean((y - x @ np.linalg.lstsq(x[:10000], y[:10000], rcond=None)[0])[10000:] ** 2)
    assert mse(prior) > 0.99 * ols
    q[:4] = Q[:4]                                                       # regimes with different means, as in the published models
    _, prior, post = B.hamilton(y, x, q, B.H)
    assert mse(post) < mse(prior)


def test_two_regimes_are_recovered():
    x, y = chain(20000, 2)
    q = B.ms_fit(y, x)
    if q[0] > q[2]:
        q = q[[2, 3, 0, 1, 5, 4, 7, 6]]
    np.testing.assert_allclose(q[:6], Q[:6], atol=0.1)
    np.testing.assert_allclose(1 / (1 + np.exp(-q[6:])), 1 / (1 + np.exp(-Q[6:])), atol=0.05)


# ---- ARFIMA and time of day -------------------------------------------------------------------------

def test_long_memory_is_recovered():
    n, d, phi, theta = 1500, 0.4, 0.3, -0.4
    e = np.random.default_rng(3).normal(size=(n, B.BLOCK))
    u = np.zeros_like(e)
    for i in range(n):
        u[i] = e[i] + (phi * u[i - 1] + theta * e[i - 1] if i else 0)
    z, _ = B.innovations(u, B.frac(-d, n), 0.0, 0.0)                    # (1-L)^-d
    pi = B.frac(d, n + 2)
    np.testing.assert_allclose(B.innovations(z, pi, phi, theta)[1], e, atol=1e-8)
    q, mu = B.arfima_fit(z.ravel() - 7)
    assert abs(q[0] - d) < 0.06 and abs((q[1] + q[2]) - (phi + theta)) < 0.08 and abs(mu + 7) < 1.0
    one, two = B.ahead(z, *B.innovations(z, pi, phi, theta), pi, phi, theta, B.BURN)
    np.testing.assert_allclose((z[B.BURN + 1:] - one[B.BURN:-1]), e[B.BURN + 1:], atol=1e-8)
    psi = phi + theta + d                                               # first MA(inf) weight
    np.testing.assert_allclose(z[B.BURN + 2:] - two[B.BURN:-2], e[B.BURN + 2:] + psi * e[B.BURN + 1:-1], atol=1e-8)


def test_time_of_day_weights_shrink_to_the_plain_har(full):
    _, f, _ = full
    l5, v5, d, y = B.design(np.log(f[B.X5].values)), B.design(f[B.X5].values), f[B.TOD].values, f["y"].values
    w, g = slice(0, 3000), np.arange(3100, 3200)
    plain = B.wls(l5, v5, y, w, g)
    np.testing.assert_allclose(B.tod_wls(l5, v5, d, y, w, g, shrink=1e-6), plain, atol=1e-6)
    y = np.log(f["c5_h"].values / 2 + d[:, 3])                          # hours 12-16 count three times as much
    loose, tight = B.tod_wls(l5, v5, d, y, w, g, shrink=50.0), B.wls(l5, v5, y, w, g)
    assert np.std(loose - y[g]) < 0.2 * np.std(tight - y[g])
