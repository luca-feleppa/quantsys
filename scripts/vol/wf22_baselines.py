# WF22: econometric baselines a referee would ask for, one forecast per label t of 2022-2024, read off gate.
# Every column is the log of the expected sum of the 30 squared hourly returns after bar t and uses what is known
# when bar t closes, like the daily WLS HAR-C (wls) of the judge. A target enters a fit only once its 30th bar closed.
#   hlog    HAR-C in logs, OLS, refitted daily on 3 years, plus half the residual variance
#   hw2/hw4 the WLS HAR-C of the claim on 2 and 4 years (4 = all there is until 2023-01-31)
#   arfima  ARFIMA(1,d,1) on the log variance of 24-bar blocks ending at t, refitted monthly on all the past
#   mshar   HAR-C in logs with two Markov regimes, refitted quarterly on 3 years, filtered probabilities only
#   tod5    HAR-C on 5-minute variance, the last 30 hours weighted by time of day, shrunk to equal weights
#   build | check      nothing is tuned and no loss is computed here
import argparse
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit
from scipy.optimize import minimize

_s = importlib.util.spec_from_file_location("wf22_judge", Path(__file__).with_name("wf22_judge.py"))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)
M5, F3 = W._load("wf22_minutes"), W.F3

H, HOUR = F3.H, pd.Timedelta(hours=1)
YEARS3, YEARS2, YEARS4 = F3.WINDOW_D, 730, 1461
COLS = ("hlog", "hw2", "hw4", "arfima", "mshar", "tod5")
BLOCK, BURN = 24, 30                      # bars per block; blocks left out of the ARFIMA objective, whose filter is still short
BUCKET_H, SHRINK, BETA_MIN = 4, 0.5, 0.05  # a time-of-day weight is within 50% of the common one, at one prior sd
X5 = ["c5_h", "c5_w", "c5_m"]
TOD = [f"tod_{i}" for i in range(24 // BUCKET_H)]
FITS = {"arfima": [], "mshar": []}        # (converged, spread between starts, parameters on a bound) of each refit


# ---- inputs -----------------------------------------------------------------------------------------

# One row per bar, unlabeled ones included: HAR-C regressors (hourly and 5-minute), target, instant `done` at which
# the target is known, log variance of the last 24 bars, and the last 30 hours of C split by time of day.
def frame(raw: pd.DataFrame, hours: pd.DataFrame) -> pd.DataFrame:
    raw = raw[["open_time", "close"]].sort_values("open_time").reset_index(drop=True)
    last = raw.iloc[-1]
    pad = pd.DataFrame({"open_time": last["open_time"] + HOUR * np.arange(1, H + 1), "close": last["close"]})
    har = F3.build_har_cj_frame(pd.concat([raw, pad], ignore_index=True), H, 24)
    t = pd.DatetimeIndex(pd.to_datetime(raw["open_time"], utc=True)).tz_localize(None).as_unit("ns")
    har.index = pd.DatetimeIndex(har.index).as_unit("ns")
    f = har.loc[har.index <= t[-1], ["y", *F3.HAR_C_COLS]].copy()
    f["done"] = (pd.Series(t, t).shift(-H) + HOUR).reindex(f.index)
    f.loc[f["done"].isna(), "y"] = np.nan
    lr2 = np.log(raw["close"].astype(float)).diff().set_axis(t) ** 2
    f["x24"] = np.log(lr2.rolling(BLOCK).sum() + M5.EPS).reindex(f.index)
    inside = hours[(hours.index >= t[0]) & (hours.index <= t[-1])]
    m = inside.groupby(t[t.searchsorted(inside.index)]).sum()             # same rows as wf22_minutes.har5_frame
    c = np.exp(M5.continuous(m)[["xc_h", "xc_w", "xc_m"]])
    f[X5] = c.reindex(f.index).values
    total = m["rv"].rolling(H).sum()
    for i, k in enumerate(TOD):                                         # the split adds up to c5_h
        f[k] = (m["rv"].where(m.index.hour // BUCKET_H == i, 0.0).rolling(H).sum() / total * c["xc_h"]).reindex(f.index)
    if not np.isfinite(f.drop(columns=["y", "done"]).values).all():
        raise RuntimeError("missing regressors")
    return f


# Best of the starts, with the state of the optimizer written down.
def best(name: str, fits: list, bounds: list) -> np.ndarray:
    r = min(fits, key=lambda k: k.fun)
    at = int(sum(lo is not None and min(v - lo, hi - v) < 1e-6 for v, (lo, hi) in zip(r.x, bounds)))
    FITS[name].append((bool(r.success), float(np.median([k.fun for k in fits]) - r.fun), at))
    return r.x


def design(x: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(x)), x])


# Rows of `days` days whose target is known at `at`, as a slice.
def window(f: pd.DataFrame, at: pd.Timestamp, days: int) -> slice:
    done = f["done"].fillna(pd.Timestamp.max).values
    first = at - pd.Timedelta(days=days) - pd.Timedelta(hours=F3.EMBARGO_H)
    return slice(f.index.searchsorted(first, "right"), int(np.searchsorted(done, np.datetime64(at.as_unit("ns")), "right")))


def groups(f: pd.DataFrame, idx: pd.DatetimeIndex, freq: str):
    key = idx.floor("D") if freq == "D" else idx.to_period(freq).start_time
    for at, g in pd.Series(f.index.get_indexer(idx), index=idx).groupby(key):
        yield at, g.values


# ---- daily linear refits ----------------------------------------------------------------------------

# E[RV] = exp(x'b + s2 / 2) if the log residual is normal; s2 = RSS / (n - 4) on the same window.
def log_ols(lx, y, w, g):
    b, *_ = np.linalg.lstsq(lx[w], y[w], rcond=None)
    e = y[w] - lx[w] @ b
    return lx[g] @ b + e @ e / (len(e) - lx.shape[1]) / 2


# fam3_judge.refit_har: levels, weights 1/f^2 from the log fit, floor at the smallest target of the window.
def wls(lx, vx, y, w, g):
    rv, k = np.exp(y[w]), np.exp(-(lx[w] @ np.linalg.lstsq(lx[w], y[w], rcond=None)[0]))
    b, *_ = np.linalg.lstsq(vx[w] * k[:, None], rv * k, rcond=None)
    return np.log(np.maximum(vx[g] @ b, rv.min()))


# The same WLS with one deviation per time-of-day bucket on the last 30 hours: coefficient beta + delta_i.
# Penalty lam * sum(delta^2), lam = 30 s2 / tau^2, tau = SHRINK * beta: the posterior mean under delta ~ N(0, tau^2)
# with n/30 independent targets. beta and s2 come from the unpenalized WLS of the same window. lam = inf is wls5.
def tod_wls(lx, vx, d, y, w, g, shrink=SHRINK):
    rv, k = np.exp(y[w]), np.exp(-(lx[w] @ np.linalg.lstsq(lx[w], y[w], rcond=None)[0]))
    a, r = vx[w] * k[:, None], rv * k
    b, *_ = np.linalg.lstsq(a, r, rcond=None)
    root = np.sqrt(H * np.mean((r - a @ b) ** 2)) / (shrink * max(b[1], BETA_MIN))
    p, m = vx.shape[1], d.shape[1]
    aug = np.vstack([np.column_stack([a, d[w] * k[:, None]]), np.column_stack([np.zeros((m, p)), root * np.eye(m)])])
    b, *_ = np.linalg.lstsq(aug, np.r_[r, np.zeros(m)], rcond=None)
    return np.log(np.maximum(vx[g] @ b[:p] + d[g] @ b[p:], rv.min()))


def linear(f: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.DataFrame:
    y, x = f["y"].values, f[F3.HAR_C_COLS].values
    lx, vx = design(x), design(np.exp(x))
    l5, v5, d = design(np.log(f[X5].values)), design(f[X5].values), f[TOD].values
    out = []
    for at, g in groups(f, idx, "D"):
        w = {k: window(f, at, k) for k in (YEARS2, YEARS3, YEARS4)}
        out.append(pd.DataFrame({"wls": wls(lx, vx, y, w[YEARS3], g), "hlog": log_ols(lx, y, w[YEARS3], g), "hw2": wls(lx, vx, y, w[YEARS2], g),
                                 "hw4": wls(lx, vx, y, w[YEARS4], g), "tod5": tod_wls(l5, v5, d, y, w[YEARS3], g)}, f.index[g]))
    return pd.concat(out)


# ---- ARFIMA -----------------------------------------------------------------------------------------

# z holds one block per row and one of the 24 phases per column, so a lag is a whole block. The AR(inf) filter is cut
# at the start of the sample. Returns (1-L)^d z and the innovations e of (1 - phi L)(1 - L)^d z = (1 + theta L) e.
@njit
def innovations(z, pi, phi, theta):
    n, m = z.shape
    u, e = np.zeros((n, m)), np.zeros((n, m))
    for i in range(n):
        for j in range(i + 1):
            for c in range(m):
                u[i, c] += pi[j] * z[i - j, c]
        for c in range(m):
            e[i, c] = u[i, c] - (phi * u[i - 1, c] + theta * e[i - 1, c] if i else 0.0)
    return u, e


# Forecasts of the next two blocks made at the end of each block from `first` on.
@njit
def ahead(z, u, e, pi, phi, theta, first):
    n, m = z.shape
    one, two = np.zeros((n, m)), np.zeros((n, m))
    for i in range(first, n):
        for j in range(i + 1):
            for c in range(m):
                one[i, c] -= pi[j + 1] * z[i - j, c]
                two[i, c] -= pi[j + 2] * z[i - j, c]
        for c in range(m):
            s = phi * u[i, c] + theta * e[i, c]
            one[i, c] += s
            two[i, c] += phi * s - pi[1] * one[i, c]
    return one, two


def frac(d: float, n: int) -> np.ndarray:
    j = np.arange(1, n)
    return np.r_[1.0, np.cumprod((j - 1 - d) / j)]


def blocks(x: np.ndarray) -> np.ndarray:                               # filled up with zeros after the last value
    return np.r_[x, np.zeros(-len(x) % BLOCK)].reshape(-1, BLOCK)


# Conditional sum of squares over all phases; the mean is concentrated out.
def arfima_fit(x: np.ndarray) -> tuple[np.ndarray, float]:
    z, n = blocks(x), len(x)
    one = np.ones((len(z), 1))

    def ssr(q, full=False):
        pi = frac(q[0], len(z) + 2)
        e, k = innovations(z, pi, q[1], q[2])[1].ravel()[BURN * BLOCK:n], np.repeat(innovations(one, pi, q[1], q[2])[1].ravel(), BLOCK)[BURN * BLOCK:n]
        mu = e @ k / (k @ k)
        return mu if full else float(np.mean((e - mu * k) ** 2))
    lim = [(0.0, 0.95), (-0.95, 0.95), (-0.95, 0.95)]
    q = best("arfima", [minimize(ssr, s, method="L-BFGS-B", bounds=lim) for s in ((0.4, 0.2, -0.3), (0.5, 0.0, 0.0))], lim)
    return q, ssr(q, True)


# E[RV30] = c (exp(x1) + 6/24 exp(x2)), x1 and x2 the forecasts of the next two block logs. c is the mean of
# RV30 / forecast over the known targets of the last 3 years: one constant for both the log bias and the level.
def arfima(f: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.Series:
    x, rv, out = f["x24"].values, np.exp(f["y"].values), []
    for at, g in groups(f, idx, "M"):
        q, mu = arfima_fit(x[:f.index.searchsorted(at - HOUR, "right")])
        n, w = g[-1] + 1, window(f, at, YEARS3)
        z = blocks(x[:n] - mu)
        pi = frac(q[0], len(z) + 2)
        first = max(BURN, w.start // BLOCK)
        one, two = ahead(z, *innovations(z, pi, q[1], q[2]), pi, q[1], q[2], first)
        v = (np.exp(one + mu) + (H - BLOCK) / BLOCK * np.exp(two + mu)).ravel()
        w = slice(max(w.start, first * BLOCK), w.stop)
        out.append(pd.Series(np.log(v[g] * np.mean(rv[w] / v[w])), f.index[g]))
    return pd.concat(out)


# ---- Markov-switching HAR ---------------------------------------------------------------------------

# Hamilton filter on 30 interleaved chains, one step = 30 bars, so consecutive observations of a chain do not overlap.
# prior[i] = P(regime 0 at row i | targets of rows i-30, i-60, ...). The target of row i-30 ends with bar i, which has
# just closed: nothing later is touched, and the only probability a forecast may use is this one. post[i] has seen
# the target of row i and is returned for the test that shows what using it would do.
@njit
def hamilton(y, x, q, step):
    n, p = x.shape
    a, b = 1 / (1 + np.exp(-q[2 * p + 2])), 1 / (1 + np.exp(-q[2 * p + 3]))
    prior, post, ll = np.empty(n), np.empty(n), 0.0
    for i in range(n):
        pr = (1 - b) / (2 - a - b) if i < step else post[i - step] * a + (1 - post[i - step]) * (1 - b)
        prior[i] = post[i] = pr
        if np.isnan(y[i]):
            continue
        m0 = m1 = 0.0
        for j in range(p):
            m0 += x[i, j] * q[j]
            m1 += x[i, j] * q[p + j]
        l0 = -q[2 * p] - 0.5 * ((y[i] - m0) * np.exp(-q[2 * p])) ** 2
        l1 = -q[2 * p + 1] - 0.5 * ((y[i] - m1) * np.exp(-q[2 * p + 1])) ** 2
        top = max(l0, l1)
        u0, u1 = pr * np.exp(l0 - top), (1 - pr) * np.exp(l1 - top)
        ll += top + np.log(u0 + u1)
        post[i] = u0 / (u0 + u1)
    return ll / n, prior, post


@njit
def score(y, x, q, step):
    g = np.empty(len(q))
    for j in range(len(q)):
        a, b = q.copy(), q.copy()
        a[j] += 1e-5
        b[j] -= 1e-5
        g[j] = (hamilton(y, x, a, step)[0] - hamilton(y, x, b, step)[0]) / 2e-5
    return g


# Maximum of the filtered likelihood (no smoother anywhere) from three fixed starts around the one-regime OLS.
# q = coefficients of regime 0, of regime 1, two log sds, two logits of staying.
def ms_fit(y: np.ndarray, x: np.ndarray, step: int = H) -> np.ndarray:
    b = np.linalg.lstsq(x, y, rcond=None)[0]
    s, p = np.std(y - x @ b), x.shape[1]
    up = np.eye(p)[0] * s
    starts = [np.r_[b, b, np.log(0.7 * s), np.log(1.4 * s), 2, 2], np.r_[b - up / 2, b + up / 2, np.log(s), np.log(s), 2, 2],
              np.r_[b - up / 2, b + up / 2, np.log(0.7 * s), np.log(1.4 * s), 3, 1]]
    lim = [(None, None)] * (2 * p) + [(np.log(0.2 * s), np.log(5 * s))] * 2 + [(-5, 7)] * 2
    fits = [minimize(lambda q: -hamilton(y, x, q, step)[0], q0, jac=lambda q: -score(y, x, q, step), method="L-BFGS-B", bounds=lim,
                     options={"maxiter": 300}) for q0 in starts]
    return best("mshar", fits, lim)


# Mean of the two-regime lognormal mixture, weights from the filtered probability.
def ms_mean(x: np.ndarray, q: np.ndarray, prob: np.ndarray) -> np.ndarray:
    p = x.shape[1]
    m = [np.exp(x @ q[i * p:(i + 1) * p] + np.exp(2 * q[2 * p + i]) / 2) for i in (0, 1)]
    return prob * m[0] + (1 - prob) * m[1]


# The level constant is that of arfima: mean of RV30 / forecast over the known targets of the window.
def mshar(f: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.Series:
    y, raw, out = f["y"].values, f[F3.HAR_C_COLS].values, []
    for at, g in groups(f, idx, "Q"):
        w = window(f, at, YEARS3)
        x = design((raw - raw[w].mean(axis=0)) / raw[w].std(axis=0))
        q, run = ms_fit(y[w], x[w]), slice(w.start, g[-1] + 1)
        v = ms_mean(x[run], q, hamilton(y[run], x[run], q, H)[1])
        k = np.mean(np.exp(y[w]) / v[:w.stop - w.start])
        out.append(pd.Series(np.log(v[g - w.start] * k), f.index[g]))
    return pd.concat(out)


# ---- stages -----------------------------------------------------------------------------------------

def forecasts(f: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.DataFrame:
    return linear(f, idx).assign(arfima=arfima(f, idx), mshar=mshar(f, idx))


def path(coin: str) -> Path:
    return W.HOME / f"fc_baselines_{coin}.parquet"


def sources(coin: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DatetimeIndex]:
    raw = W.candles(coin)[0]
    raw = raw[raw["open_time"] < W.P.RESERVED].reset_index(drop=True)
    t = W.load_base(coin).loc[W.SPAN[0]:].index
    return raw, M5.load_bars(f"{coin.upper()}USDT"), t


def build(coin: str) -> dict:
    raw, bars, t = sources(coin)
    fc = forecasts(frame(raw, M5.hourly(bars)), t.as_unit("ns")).set_axis(t)
    fc.index.name = "t"
    gap = float((fc["wls"] - W.load_base(coin).loc[t, "wls"]).abs().max())
    fc = fc[list(COLS)].astype(np.float64)
    if not np.isfinite(fc.values).all() or len(fc) != len(t):
        raise RuntimeError("missing forecasts")
    M5.save(fc, path(coin))
    opt = {k: {"refits": len(v), "converged": sum(a for a, _, _ in v), "max_spread_of_starts": max(b for _, b, _ in v), "refits_on_a_bound": sum(c > 0 for _, _, c in v)}
           for k, v in FITS.items()}
    return {"rows": len(fc), "from": str(t[0]), "to": str(t[-1]), "max_abs_log_gap_own_wls_vs_judge": gap,
            "optimizer": opt, "sha256": W.C1.sha(path(coin))}


# Real data cut at random instants: the last two days before each cut are forecast again from what was closed by then.
def check(coin: str) -> dict:
    raw, bars, t = sources(coin)
    fc, out = pd.read_parquet(path(coin)), []
    for i in np.random.default_rng(22).integers(24 * 5, len(t), 4):
        cut = t[i] + HOUR
        f = frame(raw[raw["open_time"].dt.tz_localize(None) + HOUR <= cut], M5.hourly(bars[bars.index + M5.STEP <= cut]))
        idx = t[max(0, i - 47):i + 1]
        g = forecasts(f, idx.as_unit("ns")).set_axis(idx)
        out.append({"cut": str(cut), "max_abs_log_gap": {c: float((g[c] - fc.loc[idx, c]).abs().max()) for c in COLS}})
    return {"verdict": "CAUSAL" if max(max(o["max_abs_log_gap"].values()) for o in out) < 1e-8 else "NOT_CAUSAL", "cuts": out}


def main() -> int:
    ap = argparse.ArgumentParser(description="WF22: causal econometric baselines, off gate")
    ap.add_argument("stage", choices=["build", "check"])
    stage = {"build": build, "check": check}[ap.parse_args().stage]
    os.environ["OMP_NUM_THREADS"] = "1"                                 # read by the children when they start
    with ProcessPoolExecutor(2) as ex:
        print(json.dumps(dict(zip(W.CANDLES, ex.map(stage, W.CANDLES))), indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
