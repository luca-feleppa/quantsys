# PHASE1: is an instrument ranging (accumulation / distribution) or trending? Causal measures and forward targets.
# Every measure at bar t uses bars <= t; every target uses bars t+1 .. t+H only. No parameter is fitted here.
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

WINDOWS = (24, 72, 168, 504)            # bars of one hour
HORIZONS = (24, 72, 168)
RESERVED = pd.Timestamp("2026-10-22", tz="UTC")
CRYPTO, ETF, M5 = Path("data/pan1"), Path("data/phase1/etf"), Path("data/phase1/m5")
GROUPS = {"equity": "SPY QQQ IWM DIA EEM EWG EWJ XLE TLT IEF HYG".split(),
          "commodity": "GLD SLV USO UNG DBC BNO CPER PPLT PALL CORN WEAT SOYB DBA".split(),
          "fx": "EURUSD USDJPY GBPUSD AUDUSD USDCAD USDCHF NZDUSD EURJPY EURGBP GBPJPY".split()}
ROUND = ("fx",)                          # quoted around the clock: hourly bars built from five-minute ones


def after_early_close(ts: pd.Series) -> np.ndarray:
    """New York bars after 13:00 on the short days: eves of 4 July and Christmas (Mon-Thu), day after Thanksgiving."""
    t = ts.dt.tz_convert("America/New_York")
    m, d, w = t.dt.month, t.dt.day, t.dt.dayofweek
    short = (((m == 7) & (d == 3)) | ((m == 12) & (d == 24))) & (w <= 3) | (m == 11) & (w == 4) & d.between(23, 29)
    return (short & (t.dt.hour * 60 + t.dt.minute >= 780)).values


def load(kind: str, name: str, end: str) -> pd.DataFrame:
    """Hourly bars closed before `end`. The caller states how far it may look: nothing is read by default."""
    cut = pd.Timestamp(end, tz="UTC")
    if cut > RESERVED:
        raise ValueError(f"{end} enters the reserved sample")
    if kind == "crypto":
        d = pd.read_parquet(CRYPTO / f"{name}_candles.parquet").rename(columns={"open_time": "ts"})
        d["imb"] = 2 * d["taker_buy_vol"] / d["volume"].replace(0, np.nan) - 1
    elif kind in ROUND:
        d = pd.read_parquet(M5 / f"{name}.parquet").reset_index()
        d["ts"] = pd.to_datetime(d["ts"], utc=True)
        d = d[d["ts"] + pd.Timedelta(minutes=5) <= cut].sort_values("ts")
        g = d.groupby(d["ts"].dt.floor("h"))                            # no volume in this source: minutes quoted stand in for it
        d = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("n_min", "sum")).reset_index()
        d["imb"] = np.nan
    else:
        d = pd.read_parquet(ETF / f"{name}.parquet")
        d = d[~after_early_close(pd.to_datetime(d["ts"], utc=True))]
        d["imb"] = np.nan
    d["ts"] = pd.to_datetime(d["ts"], utc=True)
    d = d[d["ts"] + pd.Timedelta(hours=1) <= cut].drop_duplicates("ts").sort_values("ts")
    return d.set_index("ts")[["open", "high", "low", "close", "volume", "imb"]].astype(float)


def funding(name: str, ts: pd.DatetimeIndex) -> np.ndarray:
    """Funding of the perpetual paid by a long between the previous bar and the open of each bar."""
    f = pd.read_parquet(CRYPTO / f"{name}_funding.parquet")
    at = pd.DatetimeIndex(pd.to_datetime(f["open_time"], utc=True)).round("h")
    s = pd.Series(f["funding_rate"].astype(float).values, index=at).groupby(level=0).last().sort_index()
    c = np.r_[0., s.cumsum().values][np.searchsorted(s.index, ts, side="right")]
    return np.diff(c, prepend=c[0])


@nb.njit(cache=True)
def _adx(h, l, c, n):
    out, a = np.full(len(c), np.nan), 1.0 / n
    tr = pdm = mdm = adx = 0.0
    for i in range(1, len(c)):
        up, dn = h[i] - h[i - 1], l[i - 1] - l[i]
        t = max(h[i], c[i - 1]) - min(l[i], c[i - 1])
        tr += a * (t - tr)
        pdm += a * ((up if up > dn and up > 0 else 0.0) - pdm)
        mdm += a * ((dn if dn > up and dn > 0 else 0.0) - mdm)
        s = pdm + mdm
        adx += a * ((abs(pdm - mdm) / s if s > 0 else 0.0) - adx)
        if i >= 3 * n:
            out[i] = adx
    return out


@nb.njit(cache=True)
def _age(hit):
    # Bars since the last True, capped by the caller.
    out, k = np.empty(len(hit)), 1e9
    for i in range(len(hit)):
        k = 0.0 if hit[i] else k + 1
        out[i] = k
    return out


def _slope_t(p: pd.Series, n: int) -> pd.Series:
    """t statistic of the straight line fitted to the last n log prices."""
    y, x = p.values, np.arange(len(p), dtype=float)
    r = lambda v: pd.Series(v).rolling(n)  # noqa: E731
    y = y - np.nanmean(y)
    sy, syy = r(y).sum().values, r(y * y).sum().values
    x0 = x - (n - 1)                                                    # local clock 0..n-1 inside each window
    sxy = r(x * y).sum().values - x0 * sy
    sxx, mx = n * (n * n - 1) / 12, (n - 1) / 2
    b = (sxy - mx * sy) / sxx
    sse = np.maximum(syy - sy * sy / n - b * b * sxx, 1e-18)
    return pd.Series(b / np.sqrt(sse / (n - 2) / sxx), index=p.index)


def features(d: pd.DataFrame, windows=WINDOWS) -> pd.DataFrame:
    p = np.log(d["close"])
    hi, lo, r = np.log(d["high"]), np.log(d["low"]), p.diff()
    f, absr, r2 = {}, r.abs(), r * r
    vol = {n: np.sqrt(r2.rolling(n).mean()) for n in windows}
    for n in windows:
        path, net = absr.rolling(n).sum(), p - p.shift(n)
        top, bot = hi.rolling(n).max(), lo.rolling(n).min()
        width = (top - bot).replace(0, np.nan)
        s = vol[n].replace(0, np.nan)
        f[f"ser_{n}"] = net / path.replace(0, np.nan)                   # signed efficiency ratio (Kaufman)
        f[f"er_{n}"] = f[f"ser_{n}"].abs()
        f[f"slope_t_{n}"] = _slope_t(p, n) / np.sqrt(n)
        f[f"chop_{n}"] = np.log(path.replace(0, np.nan) / width) / np.log(n)
        f[f"width_{n}"] = np.log(width / (s * np.sqrt(n)))              # below a random walk's = compressed range
        f[f"pos_{n}"] = (p - bot) / width - 0.5
        f[f"ac1_{n}"] = (r * r.shift(1)).rolling(n).mean() / (s * s)
        for q in (4, 12):
            if n >= 6 * q:
                f[f"vr{q}_{n}"] = np.log(((p - p.shift(q)) ** 2).rolling(n).mean().replace(0, np.nan) / (q * s * s))
        f[f"adx_{n}"] = _adx(hi.values, lo.values, p.values, n)
        dev = p - p.rolling(n).mean()
        f[f"z_{n}"] = dev / p.rolling(n).std().replace(0, np.nan)
        f[f"cross_{n}"] = (np.sign(dev) != np.sign(dev.shift(1))).rolling(n).mean() * np.sqrt(n)
        f[f"age_{n}"] = np.log1p(np.minimum(_age(((hi >= top) | (lo <= bot)).values), 4 * n))
        v = d["volume"].rolling(n)
        f[f"volcorr_{n}"] = (absr * d["volume"]).rolling(n).mean() / (absr.rolling(n).mean() * v.mean()).replace(0, np.nan)
        f[f"flow_{n}"] = (r * d["volume"]).rolling(n).sum() / (absr * d["volume"]).rolling(n).sum().replace(0, np.nan)
        f[f"imb_{n}"] = d["imb"].rolling(n, min_periods=n // 2).mean()
    a, b, z = windows[0], windows[1], windows[-1]
    f["lvol_fast"], f["lvol_slow"] = np.log(vol[a] / vol[z]), np.log(vol[b] / vol[z])
    f["volume_fast"] = np.log((d["volume"].rolling(a).mean() + 1e-12) / (d["volume"].rolling(z).mean() + 1e-12))
    x = pd.DataFrame(f, index=d.index).replace([np.inf, -np.inf], np.nan)
    how = (d.index.dayofweek * 24 + d.index.hour).values * 2 * np.pi / 168
    for k in (1, 7):
        x[f"sin{k}"], x[f"cos{k}"] = np.sin(k * how), np.cos(k * how)
    return x.astype(np.float32)


def targets(d: pd.DataFrame, horizons=HORIZONS, vol_window: int = 168) -> pd.DataFrame:
    """fwd_er: future efficiency; fwd_ret: future return in units of the volatility known at t."""
    p = np.log(d["close"])
    r, y = p.diff(), {}
    s = np.sqrt((r * r).rolling(vol_window).mean()).replace(0, np.nan)
    for h in horizons:
        net, path = p.shift(-h) - p, r.abs().rolling(h).sum().shift(-h)
        y[f"fwd_er_{h}"] = net.abs() / path.replace(0, np.nan)
        y[f"fwd_ret_{h}"] = net / (s * np.sqrt(h))
    return pd.DataFrame(y, index=d.index)
