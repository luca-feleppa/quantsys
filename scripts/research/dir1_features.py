# DIR1 inputs (pre-reg 2026-12-22): one row per 15-minute decision tick, only bars closed by
# the tick. Entry one minute after the tick, target = raw log return over the next h minutes.
#   python scripts/research/dir1_features.py    -> data/dir1m/features.parquet, slots.parquet
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path("data/dir1m")
START, TICK, HORIZONS = "2020-07-01", 15, (15, 30, 60)
RET_K = (1, 2, 3, 5, 10, 15, 30, 60, 120, 240, 480, 1440)
COINS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT")
DAY, ANCHOR_SKIP, LAGS = 1440, 60, 60
HMM_DAYS, HMM_K, HMM_ITER, HMM_STEP = 180, 3, 15, 15
HAR_BACK = (15, 60, 240, 1440, 10080)
HAR_FIT_DAYS, SLOT = 730, 240
EPS = 1e-12


def load(end=None) -> dict:
    out = {}
    for c in COINS:
        d = pd.read_parquet(DATA / f"{c}.parquet")
        out[c] = d if end is None else d[d.index < pd.Timestamp(end)]
    idx = out["BTCUSDT"].index
    return {c: d if d.index.equals(idx) else d.reindex(idx) for c, d in out.items()}


def cs(x):
    return np.concatenate([[0.0], np.cumsum(x)])


# Sum over the k bars ending on bar i (inclusive).
def back(c, i, k):
    return c[i + 1] - c[np.maximum(i + 1 - k, 0)]


# VWAP deviation in units of the realized volatility accumulated from the same anchor.
def vwap_z(lp, cq, cv, cr2, i, first):
    v = np.log((cq[i + 1] - cq[first]) / np.maximum(cv[i + 1] - cv[first], EPS))
    return v, np.sqrt(np.maximum(cr2[i + 1] - cr2[first], EPS)), lp[i] - v


# Batched Baum-Welch for K-state diagonal Gaussian HMMs: X (batch, time, dim). Returns
# parameters and the filtered probability of the last step.
def hmm_fit(X, mu, var, A, iters=HMM_ITER):
    B, T, D = X.shape
    K = mu.shape[-2]
    mu, var, A = (np.broadcast_to(a, (B, *a.shape[-2:])).astype(np.float32).copy() for a in (mu, var, A))
    pi = np.full((B, K), 1 / K, np.float32)
    for it in range(iters + 1):
        lb = np.zeros((T, B, K), np.float32)
        for k in range(K):
            lb[:, :, k] = (-0.5 * ((X - mu[:, None, k]) ** 2 / var[:, None, k] + np.log(var[:, None, k])).sum(-1)).T
        b = np.exp(lb - lb.max(-1, keepdims=True)) + 1e-30
        a, c = np.empty_like(b), np.empty((T, B, 1), np.float32)
        p = pi
        for s in range(T):
            p = (p if s == 0 else (p[:, None] @ A)[:, 0]) * b[s]
            c[s] = p.sum(-1, keepdims=True)
            p = p / c[s]
            a[s] = p
        if it == iters:
            return mu, var, A, a[-1]
        g, xi, q = np.empty_like(b), np.zeros((B, K, K), np.float64), np.ones((B, K), np.float32)
        g[-1] = a[-1]
        for s in range(T - 2, -1, -1):
            w = b[s + 1] * q / c[s + 1]
            xi += a[s][:, :, None] * w[:, None]
            q = (A @ w[:, :, None])[:, :, 0]
            g[s] = a[s] * q
        A = (xi * A + 1e-3).astype(np.float32)
        A /= A.sum(-1, keepdims=True)
        pi, G, n = g[0], g.transpose(1, 2, 0), g.sum(0)[:, :, None] + 1e-6
        mu = (G @ X) / n
        var = np.maximum((G @ X ** 2) / n - mu ** 2, 1e-3)


# Regime: refitted at every Rome midnight on the previous HMM_DAYS days, then only filtered
# during the day. Also the variance forecast for the 4 h slot starting at the tick.
def regimes(lp, vol, ts, rome_day, chunk=300):
    q = np.arange(HMM_STEP - 1, len(lp), HMM_STEP)                     # last minute of each 15m bar
    r1 = np.diff(lp, prepend=lp[0])
    rv, v = np.add.reduceat(r1 ** 2, q - HMM_STEP + 1), np.add.reduceat(vol, q - HMM_STEP + 1)
    r15 = np.abs(np.diff(lp[q], prepend=lp[0]))
    obs = np.stack([np.log(rv + 1e-9), np.log(r15 + 1e-4), np.log(v + 1.0)], 1).astype(np.float32)
    close = ts[q] + pd.Timedelta(minutes=1)
    slot = (close.hour * 4 + close.minute // 15).values + 96 * (close.dayofweek.values >= 5)
    bar_day = rome_day[q]
    n_win, days = HMM_DAYS * 96, np.unique(bar_day)
    first = np.searchsorted(bar_day, days)                             # bar_day is sorted
    days, first = days[first >= n_win], first[first >= n_win]
    P, EV = np.full((len(q), HMM_K), np.nan), np.full(len(q), np.nan)
    init = None
    for c0 in range(0, len(days), chunk):
        f = first[c0:c0 + chunk]
        W = f[:, None] - n_win + np.arange(n_win)
        X, sl = obs[W], slot[W]
        onehot = np.zeros((len(f), 192, 3), np.float32)
        cnt = np.zeros((len(f), 192, 1), np.float32)
        rows = np.repeat(np.arange(len(f)), n_win)
        for j in range(3):
            onehot[:, :, j] = np.bincount(rows * 192 + sl.ravel(), X[:, :, j].ravel(), len(f) * 192).reshape(len(f), 192)
        cnt[:, :, 0] = np.bincount(rows * 192 + sl.ravel(), minlength=len(f) * 192).reshape(len(f), 192)
        seas = onehot / np.maximum(cnt, 1)
        X = X - np.take_along_axis(seas, sl[:, :, None], 1)
        sd = X.std(1, keepdims=True) + 1e-6
        X = X / sd
        if init is None:                                               # same start for every day keeps the labels aligned
            init = (np.array([[-1, -.7, -.7], [0, 0, 0], [1.2, .8, .8]], np.float32), np.ones((3, 3), np.float32),
                    np.full((3, 3), .025, np.float32) + np.eye(3, dtype=np.float32) * .925)
        mu, var, A, last = hmm_fit(X, *init)
        o = np.argsort(mu[:, :, 0], 1)                                 # states ordered by variance level
        mu, var = np.take_along_axis(mu, o[:, :, None], 1), np.take_along_axis(var, o[:, :, None], 1)
        A = np.take_along_axis(np.take_along_axis(A, o[:, :, None], 1), o[:, None, :], 2)
        p = np.take_along_axis(last, o, 1)
        lev = np.exp(mu[:, :, 0] * sd[:, :, 0] + var[:, :, 0] * sd[:, :, 0] ** 2 / 2)
        end = np.append(first, len(q))[c0 + 1:c0 + len(f) + 1]
        for s in range(int((end - f).max())):
            on = s < end - f
            i = f[on] + s
            x = (obs[i] - seas[on, slot[i]]) / sd[on, 0]
            lb = -0.5 * ((x[:, None] - mu[on]) ** 2 / var[on] + np.log(var[on])).sum(-1)
            pr = (p[on][:, None] @ A[on])[:, 0] * np.exp(lb - lb.max(-1, keepdims=True)) + 1e-12
            p[on] = pr / pr.sum(-1, keepdims=True)
            P[i] = p[on]
            w, tot = p[on], np.zeros(on.sum())
            for step in range(1, SLOT // HMM_STEP + 1):
                w = (w[:, None] @ A[on])[:, 0]
                nxt = close[i] + pd.Timedelta(minutes=15 * step)
                ns = (nxt.hour * 4 + nxt.minute // 15).values + 96 * (nxt.dayofweek.values >= 5)
                tot += np.exp(seas[on, ns, 0]) * (w * lev[on]).sum(-1)
            EV[i] = tot
    return pd.DataFrame(np.column_stack([P, np.log(EV + EPS)]), columns=["hmm_low", "hmm_mid", "hmm_high", "hmm_slot_lrv"], index=close)


# Log forecast of the realized variance of the next h minutes, refitted at each month start.
def har_forecast(cr2, i, tick, h, n):
    X = [np.log(back(cr2, i, k) / k + EPS) for k in HAR_BACK]
    fut = np.where(i + 1 + h < n, cr2[np.minimum(i + 2 + h, n)] - cr2[np.minimum(i + 2, n)], np.nan)
    y = np.log(fut / h + EPS)
    seas = pd.Series(y).groupby(np.arange(len(i)) % 96).transform(lambda s: s.shift(1).rolling(30, min_periods=10).mean())
    X = np.column_stack([np.ones(len(i)), *X, seas.values, tick.dayofweek.values >= 5])
    out, month = np.full(len(i), np.nan), tick.to_period("M").asi8
    ok = np.isfinite(X).all(1) & np.isfinite(y)
    for m in np.unique(month):
        g = np.flatnonzero(month == m)
        w = np.arange(max(g[0] - HAR_FIT_DAYS * 96, 0), g[0] - h // TICK - 1)
        w = w[ok[w]] if len(w) else w
        if len(w) < 60 * 96:
            continue
        b, *_ = np.linalg.lstsq(X[w], y[w], rcond=None)
        out[g] = X[g] @ b + (y[w] - X[w] @ b).var() / 2
    return out + np.log(h), y + np.log(h)


def macro(tick) -> pd.DataFrame:
    m = pd.read_parquet(DATA / "macro3.parquet")                       # already indexed by availability date
    f = pd.DataFrame({"vix": m["vix"], "spx_5d": np.log(m["sp500"]).diff(5), "dxy_5d": np.log(m["dxy"]).diff(5)}).ffill()
    return f.reindex(f.index.union(tick.normalize().unique())).ffill().loc[tick.normalize()].reset_index(drop=True)


def build(data: dict, with_hmm: bool = True, start: str = START) -> pd.DataFrame:
    b = data["BTCUSDT"]
    ts, n = b.index, len(b)
    lp = np.log(b["close"].values)
    r = np.diff(lp, prepend=lp[0])
    vol, tb = b["volume"].values, b["taker_buy_vol"].values
    cr2, cv, cq, ct = cs(r ** 2), cs(vol), cs(b["quote_vol"].values), cs(tb)
    tick_all = pd.date_range(ts[0] + pd.Timedelta(days=1), ts[-1] + pd.Timedelta(minutes=1), freq=f"{TICK}min").as_unit("ns")
    i_all = ((tick_all - ts[0]) // pd.Timedelta(minutes=1)).values - 1  # last closed bar
    f = {}
    for h in (*HORIZONS, SLOT):
        f[f"lrv_{h}"], f[f"rvfut_{h}"] = har_forecast(cr2, i_all, tick_all, h, n)
    rv15 = np.log(back(cv, i_all, 15) + 1)
    f["relvol_15"] = rv15 - pd.Series(rv15).groupby(np.arange(len(i_all)) % 96).transform(lambda s: s.shift(1).rolling(14, min_periods=5).mean()).values
    keep = tick_all >= pd.Timestamp(start)
    f = {k: np.asarray(v)[keep] for k, v in f.items()}
    tick, i = tick_all[keep], i_all[keep]
    s1 = np.sqrt(back(cr2, i, DAY) / DAY + EPS)                        # 1m volatility of the last day
    for h in HORIZONS:
        e = i + 1 + h
        f[f"y_{h}"] = np.where(e < n, lp[np.minimum(e, n - 1)] - lp[np.minimum(i + 1, n - 1)], np.nan)
    # G0: raw returns, signs, flow
    for k in RET_K:
        f[f"ret_{k}"] = (lp[i] - lp[i - k]) / (s1 * np.sqrt(k))
    for j in range(12):
        f[f"sign_{j}"] = np.sign(lp[i - 15 * j] - lp[i - 15 * (j + 1)])
    for k in (1, 5, 15, 60, 240):
        f[f"flow_{k}"] = 2 * back(ct, i, k) / np.maximum(back(cv, i, k), EPS) - 1
    f["flow_open"] = 2 * tb[i - 14] / np.maximum(vol[i - 14], EPS) - 1
    f["rev_flow"] = f["sign_0"] * np.abs(f["flow_15"])
    f["relvol_60_1440"] = np.log((back(cv, i, 60) / 60 + EPS) / (back(cv, i, DAY) / DAY + EPS))
    # G1: VWAP anchored at Rome midnight, and rolling 24 h
    loc = ts.tz_localize("UTC").tz_convert("Europe/Rome")
    rome_day = (loc.tz_localize(None).normalize().as_unit("ns").asi8 // 86_400_000_000_000)
    start_of_day = np.searchsorted(rome_day, rome_day)                 # first bar of the bar's own day
    for name, first in (("rome", start_of_day[i]), ("roll", i + 1 - DAY)):
        v, sd, dev = vwap_z(lp, cq, cv, cr2, i, first)
        i0 = np.maximum(i - 30, first)
        v0 = vwap_z(lp, cq, cv, cr2, i0, first)[0]
        ok = (i - first + 1 >= ANCHOR_SKIP).astype(float)
        z = dev / sd * ok
        f[f"vwap_{name}_z"], f[f"vwap_{name}_slope"] = z, (v - v0) / sd * ok
        for k in (1, 2):
            f[f"vwap_{name}_up{k}"], f[f"vwap_{name}_dn{k}"] = (z > k).astype(float), (z < -k).astype(float)
    f["rome_elapsed"] = (i - start_of_day[i] + 1) / DAY
    # G2: first PCA factor of four coins over the last day, and causal Haar details
    R = np.nan_to_num(np.stack([np.diff(np.log(data[c]["close"].ffill().values), prepend=np.nan) for c in COINS], 1))
    C = [[cs(R[:, a] * R[:, c]) for c in range(4)] for a in range(4)]
    cov = np.array([[back(C[a][c], i, DAY) / DAY for c in range(4)] for a in range(4)]).transpose(2, 0, 1)
    sd = np.sqrt(np.maximum(cov[:, range(4), range(4)], EPS))
    w, V = np.linalg.eigh(cov / sd[:, :, None] / sd[:, None, :])
    v1 = V[:, :, -1] * np.sign(V[:, :, -1].sum(1, keepdims=True))
    f["pca_share"] = w[:, -1] / 4
    cR = np.concatenate([np.zeros((1, 4)), np.cumsum(R, 0)])
    for k in (5, 15, 60):
        x = (cR[i + 1] - cR[i + 1 - k]) / (sd * np.sqrt(k))
        fac = (x * v1).sum(1)
        f[f"pca_f_{k}"], f[f"pca_e_{k}"] = fac, x[:, 0] - v1[:, 0] * fac
    s = lp
    for j in range(1, 7):
        lag = 2 ** (j - 1)
        nxt = 0.5 * (s + np.concatenate([np.full(lag, s[0]), s[:-lag]]))
        f[f"haar_{j}"] = (s - nxt)[i] / (s1 * np.sqrt(2 ** j))
        s = nxt
    # G5: clock and the three market series
    ny = tick.tz_localize("UTC").tz_convert("America/New_York")
    mins, wk = ny.hour * 60 + ny.minute, ny.dayofweek < 5
    ang = 2 * np.pi * (tick.hour + tick.minute / 60) / 24
    f["us_session"] = ((mins >= 570) & (mins < 960) & wk).astype(float)
    f["hour_sin"], f["hour_cos"], f["weekend"] = np.sin(ang), np.cos(ang), (tick.dayofweek >= 5).astype(float)
    out = pd.DataFrame(f, index=tick)
    out[["vix", "spx_5d", "dxy_5d"]] = macro(tick).values
    out["i"], out["s1"] = i, s1
    if with_hmm:
        out = out.join(regimes(lp, vol, ts, rome_day))
    return out


META = [f"y_{h}" for h in HORIZONS] + [f"rvfut_{h}" for h in (*HORIZONS, SLOT)] + ["i", "s1", f"lrv_{SLOT}"]


def fetch_macro3():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from quantsys.macro import fetch_yfinance                          # noqa: PLC0415
    m = fetch_yfinance({"^VIX": "vix", "^GSPC": "sp500", "DX-Y.NYB": "dxy"}, start="2019-12-01")
    m[m.index < "2026-10-22"].to_parquet(DATA / "macro3.parquet")


def main() -> int:
    t0 = time.time()
    if not (DATA / "macro3.parquet").exists():
        fetch_macro3()
    df = build(load())
    df.astype(np.float64).to_parquet(DATA / "features.parquet")
    x = df.drop(columns=META)
    print(f"{len(df):,} ticks, {x.shape[1]} inputs, {df.index[0]} -> {df.index[-1]}, {time.time() - t0:.0f} s")
    print("rows with a missing input:", int(x.isna().any(axis=1).sum()))
    return 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
