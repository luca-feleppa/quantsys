# 30h ATM IMPLIED VOL REBUILT FROM OPTION TRADES (input of ENC2 and STRAT1).
# Extends the 01c poller series (2026-06 onwards) back to 2024-11 using the archive
# downloaded by deribit_history_backfill.py. Estimator, frozen on proxy quality only
# (against the poller, 2026-07-20 -> 10-20, no realized outcome involved): trades of
# the last 3h, |log(K/index)| <= 0.01*sqrt(T/30h), at least 3 trades per expiry,
# median IV per expiry, linear interpolation in total variance at 30h.
# Measured there: coverage 98.9%, median |dlog| 0.028, bias +0.002, correlation 0.983.
# Only trades with timestamp <= tick are used. Output: data/iv_hist/iv30_trades.parquet
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / "data" / "deribit_trades_hist", ROOT / "data" / "iv_hist" / "iv30_trades.parquet"
TENOR, WINDOW_H, BAND, MIN_TRADES, MAX_T = 30.0, 3, 0.01, 3, 110


def load_day(path) -> pd.DataFrame:
    d = pd.read_parquet(path, columns=["timestamp", "instrument_name", "iv", "index_price"])
    s = d["instrument_name"].str.extract(r"^BTC-(\d{1,2}[A-Z]{3}\d{2})-(\d+)-[CP]$")
    exp = pd.to_datetime(s[0], format="%d%b%y", utc=True) + pd.Timedelta(hours=8)
    ts = pd.to_datetime(d["timestamp"], utc=True)
    out = pd.DataFrame({"ts": ts.astype("datetime64[ns, UTC]"), "exp": exp.astype("datetime64[ns, UTC]"),
                        "m": np.log(s[1].astype(float) / d["index_price"]).abs(), "iv": d["iv"]})
    h = (out["exp"] - out["ts"]).dt.total_seconds() / 3600
    return out[(h > 1) & (h < MAX_T) & (out["m"] < 0.03) & out["iv"].between(1, 400)]


# IV at the constant tenor from the per-expiry points; flat outside the listed range,
# refused when the nearest expiry is too far to stand for 30h.
def interp_iv(h: np.ndarray, iv: np.ndarray) -> float:
    if len(h) == 0:
        return np.nan
    if TENOR <= h[0]:
        return float(iv[0]) if h[0] <= 54 else np.nan
    if TENOR >= h[-1]:
        return float(iv[-1]) if h[-1] >= 18 else np.nan
    return float(np.sqrt(np.interp(TENOR, h, (iv / 100) ** 2 * h) / TENOR) * 100)


def build(d: pd.DataFrame, ticks: pd.DatetimeIndex) -> pd.DataFrame:
    d = d.sort_values("ts")
    ts, ex = (d[c].values.astype("datetime64[ns]").astype("int64") for c in ("ts", "exp"))
    m, iv = d["m"].values, d["iv"].values
    tk = ticks.tz_convert("UTC").tz_localize(None).values.astype("datetime64[ns]").astype("int64")
    hour = 3_600_000_000_000
    lo, hi = np.searchsorted(ts, tk - WINDOW_H * hour, "right"), np.searchsorted(ts, tk, "right")
    out = np.full(len(tk), np.nan)
    for j, (t, a, b) in enumerate(zip(tk, lo, hi)):
        hh = (ex[a:b] - t) / hour
        ok = (hh > 1) & (m[a:b] <= BAND * np.sqrt(np.maximum(hh, 0) / TENOR))
        hs, vs = hh[ok], iv[a:b][ok]
        pts = [(x, np.median(vs[hs == x])) for x in np.unique(hs) if (hs == x).sum() >= MIN_TRADES]
        if pts:
            p = np.array(pts)
            out[j] = interp_iv(p[:, 0], p[:, 1])
    return pd.DataFrame({"tick": ticks, "iv30": out})


def main() -> int:
    files = sorted(SRC.glob("option_trades_*.parquet"))
    with ProcessPoolExecutor(4) as pool:
        d = pd.concat(list(pool.map(load_day, files, chunksize=20)), ignore_index=True)
    ticks = pd.date_range(d["ts"].min().ceil("h") + pd.Timedelta(hours=WINDOW_H), d["ts"].max().floor("h"), freq="1h")
    r = build(d, ticks)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r.to_parquet(OUT, index=False)
    print(f"{len(files)} days, {len(d):,} trades, {len(r):,} ticks {ticks[0]} -> {ticks[-1]}, "
          f"coverage {r['iv30'].notna().mean():.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
